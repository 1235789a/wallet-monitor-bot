"""Signal-first and Company-first research joined before the existing history gate."""
from __future__ import annotations

from dataclasses import fields
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from time import monotonic
from urllib.parse import urljoin, urlsplit, urlunsplit

from .cross_channel_dedupe import CrossChannelDedupeEngine, normalize_company_name, normalize_domain_key
from .daily27_models import CandidateRecord
from .purchase_motivation import RULES, VERSION, assess_purchase_motivation
from .radar_sources import (
    BoundFetcher, DEFAULT_FEEDS, VERTICALS, clean, job, official_article, pinned_event, procurement, source_hints, vertical_of,
)

DEMAND_KINDS = {"active_procurement", "founder_acquisition_problem", "acquisition_hiring",
                "external_marketing_purchase", "observed_paid_ad"}


def write_private_json(path: Path, payload: dict) -> None:
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(payload, handle, indent=2, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def identity_matches(page, name, domain) -> bool:
    if page is None:
        return False
    markup = page.markup
    if not re.search(r"(?<!\w)" + re.escape(clean(name)) + r"(?!\w)", markup.text, re.I):
        return False
    if normalize_domain_key(page.url) == domain:
        return True
    # A vetted directory profile can map a named entity to its official site.
    if normalize_domain_key(page.url) == "ycombinator.com" and re.fullmatch(r"/companies/[^/]+", urlsplit(page.url).path):
        return any(normalize_domain_key(urljoin(page.url, link)) == domain for link in markup.links)
    return False


def _capture_ref(page):
    return {"source_url": page.url, "verified_at": page.checked_at, "capture_sha256": page.sha256,
            "capture_path": page.capture}


def _discovered(fetcher, feeds, pins):
    entries = {}
    for pin in pins:
        entries.setdefault(fetcher.validate(pin["url"]), ([], []))[1].append(pin)
    for feed in feeds:
        source_url = fetcher.validate(feed["url"])
        try:
            page = fetcher.get(source_url)
        except ValueError:
            break
        if page is None:
            continue
        urls = {}
        for link in page.markup.links:
            target = urlsplit(urljoin(page.url, link))
            if normalize_domain_key(target.hostname or "") != normalize_domain_key(page.url):
                continue
            if re.fullmatch(feed["path_pattern"], target.path):
                # Keep path identity on these supported feeds. UTM/reference parameters are not event IDs.
                urls[urlunsplit(target._replace(query="", fragment=""))] = None
        for url in list(urls)[:feed["limit"]]:
            entries.setdefault(fetcher.validate(url), ([], []))[0].append(page.url)
    return entries


def _signal(event, source):
    kind = event["kind"]
    relevant = "unrelated" if kind == "general_activity" else "direct" if (
        event["geo"] == "EXPLICIT" or kind in {"active_procurement", "founder_acquisition_problem",
                                               "external_marketing_purchase"}
    ) else "adjacent"
    # Strong source grading does not create a GEO observation. Procurement can
    # be direct to marketing/acquisition and still have unknown GEO relevance.
    return {"kind": kind, "event_key": event.get("event_key") or f"{source.url}|{kind}", "reviewed": True,
            "original_source_url": source.url, "excerpt": event["excerpt"], "occurred_at": event["occurred"],
            "expires_at": event.get("expires"), "source_type": event["media_type"],
            "evidence_grade": "B" if event["media_type"] == "trade_press" else "A",
            "confidence": 0.9, "service_relevance": relevant, **_capture_ref(source)}


def _explain(signals, status, vertical, identity, geo, payment):
    best = max((e for e in signals if e["disposition"] == "counted"),
               key=lambda e: (e["strong"], e["points"]), default=None)
    context = {"why_need": {"status": "UNKNOWN"}, "why_pay": payment,
               "why_now": {"status": "UNKNOWN"}, "why_geo": {"status": geo}}
    if best and status == "SCORED":
        context["why_now"] = {"status": "DATED_EVENT", "occurred_at": best["occurred_at"],
                              "expires_at": best["expires_at"], "source_url": best["source_url"]}
        demand = next((e for e in signals if e["disposition"] == "counted" and e["kind"] in DEMAND_KINDS), None)
        if demand:
            context["why_need"] = {"status": "OBSERVED_ACQUISITION_ACTIVITY", "kind": demand["kind"],
                                   "source_url": demand["source_url"]}
        if best["kind"] == "active_procurement" and payment["status"] == "UNKNOWN":
            context["why_pay"] = {"status": "OBSERVED_PROCUREMENT_PROCESS", "source_url": best["source_url"]}
    if identity and vertical in VERTICALS:
        context["why_geo"].update(buyer_queries=list(VERTICALS[vertical][1]),
                                  query_status="UNTESTED_HYPOTHESIS")
    return context, best


def run_radar(config: dict, output: Path, history: CrossChannelDedupeEngine) -> dict:
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    feeds = config.get("feeds", DEFAULT_FEEDS)
    request_limit, time_limit = config.get("max_requests", 60), config.get("max_seconds", 90)
    if not isinstance(request_limit, int) or not 1 <= request_limit <= 200 or not 1 <= time_limit <= 300:
        raise ValueError("bounded limits require 1–200 requests and 1–300 seconds")
    for feed in feeds:
        if not isinstance(feed["limit"], int) or not 1 <= feed["limit"] <= 60:
            raise ValueError("each feed has a cap of 1–60 event links")
    fetcher = BoundFetcher(config.get("hosts", []), output, max_requests=request_limit, max_seconds=time_limit)
    company_input = config.get("companies", [])
    groups, orphan, unresolved = {}, [], []
    ids = set()
    for company in company_input:
        domain = normalize_domain_key(company["canonical_domain"])
        pid = company["original_prospect_id"]
        if not pid or not domain or pid in ids or domain in groups:
            raise ValueError("Company-first input requires unique stable ID and domain")
        ids.add(pid)
        groups[domain] = {"company": company, "lanes": {"company_first"}, "signals": [], "events": [],
                          "sources": set(), "failed": False, "seconds": 0.0}

    for url, (discoveries, pins) in _discovered(fetcher, feeds, config.get("event_pins", [])).items():
        started = monotonic()
        try:
            page = fetcher.get(url)
        except ValueError:
            page = None
        if page is None:
            unresolved.append({"source_url": url, "status": "UNKNOWN", "reason": "access unavailable or budget exhausted",
                               "discovered_from": discoveries})
        findings = []
        if page is not None:
            try:
                automatic = job(page) or procurement(page) or official_article(page)
                if automatic:
                    findings.append(automatic)
                for pin in pins:
                    result = pinned_event(page, pin)
                    if result:
                        findings.append(result)
            except (ValueError, TypeError, KeyError, AttributeError):
                # Schema drift or unparseable source data stays unverified.
                findings.clear()
            if not findings:
                unresolved.append({"source_url": url, "status": "UNKNOWN", "reason": "no verified attributable event",
                                   "discovered_from": discoveries})
        for pin in pins:
            domain = normalize_domain_key(pin["company_url"])
            group = groups.setdefault(domain, {"company": None, "lanes": set(), "signals": [], "events": [],
                                              "sources": set(), "failed": False, "seconds": 0.0})
            if not any(normalize_domain_key(r["company_url"]) == domain and r["kind"] == pin["kind"] for r in findings):
                group["failed"] = True
                group["company"] = group["company"] or {
                    "canonical_domain": domain, "company_name": pin["name"], "official_url": pin["company_url"],
                    "identity_url": pin.get("identity_url", pin["company_url"]), "original_prospect_id": "",
                }
                group["lanes"].add("signal_first")
        for event in findings:
            domain = normalize_domain_key(event["company_url"])
            if not domain:
                orphan.append({"source_url": url, "status": "UNKNOWN", "reason": "unresolved company domain"})
                continue
            group = groups.setdefault(domain, {"company": None, "lanes": set(), "signals": [], "events": [],
                                              "sources": set(), "failed": False, "seconds": 0.0})
            group["lanes"].add("signal_first")
            group["sources"].update(discoveries or [url])
            group["signals"].append(_signal(event, page))
            group["events"].append(event)
            group["seconds"] += monotonic() - started

    rows, reviews, handoff = [], [], []
    batch = set()
    accepted_fields = {field.name for field in fields(CandidateRecord)}
    for domain, group in groups.items():
        started = monotonic()
        event = next(iter(group["events"]), {})
        company = group["company"] or {}
        name = company.get("company_name") or event.get("name")
        if not name:
            continue
        identities = {normalize_company_name(e["name"]) for e in group["events"]} | {normalize_company_name(name)}
        slug = "RADAR-" + sha256(domain.encode()).hexdigest()[:16]
        # AUTO- lets the existing entity history restore a known ID. Unmatched Radar IDs
        # are stable research IDs and all contact-related fields stay with Company-first.
        pid = company.get("original_prospect_id") or "AUTO-" + slug
        official = company.get("official_url") or event.get("company_url")
        identity_url = company.get("identity_url") or event.get("identity_url") or official
        try:
            identity_page = fetcher.get(identity_url) if identity_url else None
        except ValueError:
            identity_page = None
        verified = len(identities) == 1 and identity_matches(identity_page, name, domain)
        identity_ref = _capture_ref(identity_page) if verified else None
        org_profile = identity_page.markup.text if verified else ""
        vertical = vertical_of(" ".join([org_profile[:2800], event.get("profile_text", "")]))
        # Use original declared vertical only when confirmed by scoped identity evidence.
        declared = company.get("vertical")
        if declared in VERTICALS and re.search(VERTICALS[declared][0], org_profile[:2800], re.I):
            vertical = declared
        candidate = CandidateRecord(**{**{k: v for k, v in company.items() if k in accepted_fields},
                                     "original_prospect_id": pid, "company_name": name,
                                     "canonical_domain": domain, "official_url": official or "",
                                     "discovery_source_url": company.get("discovery_source_url")
                                     or next(iter(sorted(group["sources"])), "")})
        history.check_candidate(candidate, batch)
        if candidate.original_prospect_id == pid and pid.startswith("AUTO-RADAR-"):
            candidate.original_prospect_id = slug
        checks = candidate.exclusion_checks
        buying = [s for s in group["signals"] if RULES[s["kind"]].points > 0]
        geo = next((g for g in ("EXPLICIT", "RELATED") if any(e["geo"] == g for e in group["events"])), "UNKNOWN")
        payment = {"status": "UNKNOWN"}
        price_text = clean(company.get("commercial_model_excerpt") or "")
        if (verified and normalize_domain_key(identity_page.url) == domain and price_text
                and price_text.casefold() in org_profile.casefold()
                and re.search(r"(?:USD|AED|GBP|EUR|\$|£|€)\s*\d", price_text, re.I)):
            payment = {"status": "OBSERVED_COMMERCIAL_MODEL", "excerpt": price_text, **identity_ref}
            group["signals"].append({
                **identity_ref, "kind": "documented_commercial_model",
                "event_key": f"{domain}-commercial-model", "reviewed": True, "excerpt": price_text,
                "occurred_at": identity_page.checked_at, "source_type": "official",
                "evidence_grade": "A", "confidence": 0.9, "service_relevance": "adjacent",
                "date_basis": "current_state_observation",
            })
        now = datetime.now(timezone.utc)
        signal_urls = {s["source_url"] for s in group["signals"]}
        sources = signal_urls | ({identity_page.url} if verified else set())
        complete = verified and bool(buying) and not group["failed"]
        review = {
            "original_prospect_id": candidate.original_prospect_id, "canonical_domain": domain,
            "coverage": "complete" if complete else "partial", "reviewer": "purchase-radar-verifier-2.1",
            "coverage_policy": "purchase-radar-2.1", "reviewed_at": now.isoformat(),
            "sources_checked": sorted(sources), "signals": group["signals"],
            "identity_evidence": identity_ref,
            "context": {"geo_opportunity": geo, "payment_feasibility": "UNKNOWN"},
        }
        state = assess_purchase_motivation(review, cutoff=now)
        if state["status"] == "UNKNOWN":
            review["coverage"] = "partial"
        rationale, best = _explain(state["evidence"], state["status"], vertical, verified, geo, payment)
        statuses = {e["disposition"] for e in state["evidence"] if e["kind"] in DEMAND_KINDS}
        marketing = ("OBSERVED" if state["status"] == "SCORED" and "counted" in statuses
                     else "EXPIRED" if "expired" in statuses and "counted" not in statuses else "UNKNOWN")
        urgency = "UNKNOWN"
        if best and state["status"] == "SCORED":
            urgency = "PUBLISHED_DEADLINE" if any(
                e.get("expires") and e["excerpt"] == best["excerpt"] for e in group["events"]
            ) else "CURRENT_EVENT"
        row = {
            "original_prospect_id": candidate.original_prospect_id, "company_name": name, "canonical_domain": domain,
            "official_url": official, "discovery_source_url": candidate.discovery_source_url,
            "identity_evidence": identity_ref,
            "vertical": vertical, "lanes": sorted(group["lanes"]), "identity_status": "VERIFIED" if verified else "UNKNOWN",
            "channel": candidate.channel, "history_status": candidate.history_status,
            "history_coverage": checks, "marketing_need": marketing, "geo_relevance": geo, "urgency": urgency,
            "rationale": rationale, "status": state["status"], "score": state["score"], "grade": state["grade"],
            "strong_signal_kinds": state["strong_signal_kinds"], "evidence_freshness": state["evidence_freshness"],
            "research_seconds": round(group["seconds"] + monotonic() - started, 4),
            "research_money": None, "outreach_status": "RESEARCH_ONLY",
            "sources": sorted(group["sources"]), "hints": source_hints(org_profile[:2800], vertical),
        }
        rows.append(row)
        reviews.append(review)
        # Content production stays a separate approval step.
        if best and verified and candidate.history_status == "HISTORY_CLEAR":
            handoff.append({
                "original_prospect_id": candidate.original_prospect_id, "status": "RESEARCH_ONLY",
                "verified_public_fact": {key: best[key] for key in ("kind", "excerpt", "source_url", "occurred_at",
                                                                   "verified_at", "capture_sha256", "capture_path")},
                "buyer_query_hypotheses": rationale["why_geo"].get("buyer_queries", []),
                "ai_evidence_status": "UNTESTED", "copy_requires_review": True,
            })
    manifest = {"schema": VERSION, "generator": "purchase-radar-2.1", "reviews": reviews}
    result = {
        "schema": "purchase-radar-2.1", "rows": rows, "unresolved_events": unresolved + orphan,
        "research": {"seconds": round(monotonic() - fetcher.start, 3), "request_count": len(fetcher.attempts),
                     "bytes_read": fetcher.bytes_read, "requests": fetcher.attempts, "paid_api_calls": 0},
    }
    write_private_json(output / "reviewed-signals.json", manifest)
    write_private_json(output / "research-report.json", result)
    write_private_json(output / "skill-handoff.json", {"schema": result["schema"], "rows": handoff})
    return result
