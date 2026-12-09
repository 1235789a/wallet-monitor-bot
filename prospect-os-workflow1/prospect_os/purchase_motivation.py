"""Pre-contact purchase motivation for an independently reviewed company."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import re
from urllib.parse import urlsplit, urlunsplit

from .daily27_url_helpers import is_search_engine

VERSION = "purchase-motivation-2.0"
WEIGHTS = {
    "acquisition_need": 30,
    "marketing_investment": 25,
    "growth_trigger": 20,
    "commercial_value": 15,
    "outsourcing_willingness": 10,
}
CONTEXT_AXES = ("icp_match", "reply_willingness", "geo_opportunity", "payment_feasibility")
CONTACT_STOPS = {"explicit_refusal", "do_not_contact"}
GRADE_FACTORS = {"A": 1.0, "B": 0.8, "C": 0.5}
DIRECT_SOURCE_TYPES = {"official", "founder_statement", "procurement_portal", "employer_job_post",
                       "ad_library", "first_party_record"}
SOURCE_TYPES = DIRECT_SOURCE_TYPES | {"launch_directory", "trade_press", "directory"}
MAX_REVIEW_AGE = timedelta(days=30)


@dataclass(frozen=True)
class SignalRule:
    dimension: str | None
    points: int
    days: int
    strong_sources: frozenset[str] = frozenset()


RULES = {
    "active_procurement": SignalRule("acquisition_need", 30, 60,
                                     frozenset({"official", "procurement_portal", "first_party_record"})),
    "founder_acquisition_problem": SignalRule("acquisition_need", 24, 60,
                                             frozenset({"founder_statement", "first_party_record"})),
    "acquisition_hiring": SignalRule("acquisition_need", 16, 60),
    "documented_marketing_budget": SignalRule("marketing_investment", 25, 90,
                                              frozenset({"official", "procurement_portal", "first_party_record"})),
    "observed_paid_ad": SignalRule("marketing_investment", 15, 45),
    "documented_marketing_spend": SignalRule("marketing_investment", 22, 90),
    "growth_hiring_investment": SignalRule("marketing_investment", 12, 60),
    "market_expansion": SignalRule("growth_trigger", 20, 90),
    "product_launch": SignalRule("growth_trigger", 15, 60),
    "documented_customer_value": SignalRule("commercial_value", 15, 180),
    "documented_commercial_model": SignalRule("commercial_value", 8, 180),
    "external_marketing_purchase": SignalRule("outsourcing_willingness", 10, 90,
                                              frozenset({"official", "procurement_portal", "first_party_record"})),
    "commercial_partnership_request": SignalRule("outsourcing_willingness", 6, 60),
    "incumbent_provider": SignalRule(None, -18, 120),
    "no_acquisition_budget": SignalRule(None, -25, 90),
    "insourcing_only": SignalRule(None, -15, 120),
    "explicit_refusal": SignalRule(None, 0, 0),
    "do_not_contact": SignalRule(None, 0, 0),
    "general_activity": SignalRule(None, 0, 30),
    "crypto_payment_support": SignalRule(None, 0, 90),
}


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp requires a UTC offset")
    return parsed.astimezone(timezone.utc)


def event_time(value: str) -> datetime:
    if len(value) == 10:
        return datetime.combine(date.fromisoformat(value), datetime.min.time(), timezone.utc)
    return timestamp(value)


def evidence_url(value: str) -> str:
    """Validate an HTTP(S) evidence address and remove its fragment for deduplication."""
    if not isinstance(value, str):
        raise ValueError("expected a string source URL")
    parsed = urlsplit(value.strip())
    if (parsed.scheme not in {"https", "http"} or not parsed.hostname or "." not in parsed.hostname
            or parsed.username or parsed.password or is_search_engine(value)):
        raise ValueError("expected a direct source URL")
    return urlunsplit((parsed.scheme, parsed.netloc.lower(), parsed.path.rstrip("/"), parsed.query, ""))


def _read_signal(raw: dict, cutoff: datetime) -> dict:
    item = dict(raw)
    kind = item.get("kind")
    if kind not in RULES:
        raise ValueError("unknown signal kind")
    rule = RULES[kind]
    if item.get("reviewed") is not True:
        raise ValueError("requires explicit evidence review")
    if not isinstance(item.get("event_key"), str) or not item["event_key"].strip():
        raise ValueError("requires a canonical event key")
    if not isinstance(item.get("excerpt"), str) or not item["excerpt"].strip():
        raise ValueError("requires a verbatim excerpt")
    grade = item.get("evidence_grade")
    source_type = item.get("source_type")
    confidence = item.get("confidence")
    if (grade not in GRADE_FACTORS or source_type not in SOURCE_TYPES
            or isinstance(confidence, bool) or not isinstance(confidence, (int, float))
            or not 0.5 <= confidence <= 1):
        raise ValueError("invalid source type, evidence grade or confidence")
    if grade == "A" and source_type not in DIRECT_SOURCE_TYPES:
        raise ValueError("grade A requires a direct source")
    direct_url = evidence_url(item["source_url"])
    origin = evidence_url(item.get("original_source_url", item["source_url"]))
    occurred, verified = event_time(item["occurred_at"]), timestamp(item["verified_at"])
    if not occurred <= verified <= cutoff:
        raise ValueError("event and verification must precede the snapshot cutoff")

    deadline = None
    if kind in CONTACT_STOPS:
        if grade != "A" or confidence < 0.8:
            raise ValueError("contact stop requires verified direct evidence")
    else:
        deadline = occurred + timedelta(days=rule.days)
        if item.get("expires_at"):
            supplied = event_time(item["expires_at"])
            if supplied <= occurred:
                raise ValueError("expiry must follow occurrence")
            deadline = min(deadline, supplied)

    strong = (grade == "A" and source_type in rule.strong_sources and confidence >= 0.8
              and item.get("service_relevance") == "direct")
    if kind in {"documented_marketing_budget", "documented_marketing_spend"}:
        # An ad, recruiting salary, or inferred spend cannot be entered as a budget/spend amount.
        permitted_sources = {"official", "procurement_portal", "first_party_record"}
        if kind == "documented_marketing_spend":
            permitted_sources.add("ad_library")
        if source_type not in permitted_sources or grade != "A":
            raise ValueError("documented marketing amount requires a direct primary source")
        money = item.get("marketing_amount")
        if (not isinstance(money, dict) or isinstance(money.get("amount"), bool)
                or not isinstance(money.get("amount"), (int, float))
                or not 0 < money["amount"] < float("inf")
                or not re.fullmatch(r"[A-Z]{3}", str(money.get("currency", "")))):
            raise ValueError("documented marketing amount and currency required")
    elif item.get("marketing_amount") is not None:
        raise ValueError("marketing amount belongs to a separate documented budget or spend signal")
    points = round(rule.points * GRADE_FACTORS[grade] * confidence)
    relevance = item.get("service_relevance")
    explicitly_unrelated = points > 0 and relevance in ("unrelated", "unknown")
    item.update(kind=kind, event_key=item["event_key"].strip().casefold(),
                original_source_url=item.get("original_source_url", item["source_url"]),
                expires_at=deadline.isoformat() if deadline else None,
                dimension=rule.dimension, points=points, strong=strong,
                disposition="expired" if deadline and cutoff >= deadline else
                "unrelated" if explicitly_unrelated else "eligible")
    item["_dedupe"] = {
        ("id", item["event_key"]),
        ("kind_day", kind, occurred.date().isoformat()),
        ("quote", occurred.date().isoformat(), " ".join(item["excerpt"].casefold().split())),
        ("source", direct_url, occurred.date().isoformat()),
        ("origin", origin, occurred.date().isoformat()),
    }
    return item


def _one_per_event(items: list[dict]) -> list[dict]:
    """Group overlapping event identities, including linked copies across websites."""
    groups: list[tuple[set, list[dict]]] = []
    for item in items:
        keys = item["_dedupe"]
        matches = [(keyset, group) for keyset, group in groups if keys & keyset]
        if not matches:
            groups.append((set(keys), [item]))
            continue
        merged_keys, merged_items = set(keys), [item]
        for keyset, group in matches:
            groups.remove((keyset, group))
            merged_keys.update(keyset)
            merged_items.extend(group)
        groups.append((merged_keys, merged_items))

    winners = []
    for _, group in groups:
        winner = max(group, key=lambda item: (
            item["kind"] in CONTACT_STOPS, item["points"] < 0, item["strong"],
            abs(item["points"]), item["confidence"], item["source_url"],
        ))
        winners.append(winner)
        for item in group:
            if item is not winner:
                item["disposition"] = "duplicate_event"
    return winners


def assess_purchase_motivation(review: dict | None, *, cutoff: datetime,
                               contact_stop: str | None = None) -> dict:
    """Score a reviewed manifest at a fixed cutoff without access to sales outcomes."""
    review = review or {}
    dimensions = dict.fromkeys(WEIGHTS, 0)
    evidence = []
    for raw in review.get("signals", []):
        try:
            evidence.append(_read_signal(raw, cutoff))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            supplied = dict(raw) if isinstance(raw, dict) else {"raw_input": raw}
            evidence.append({**supplied, "disposition": "invalid", "reason": str(exc)})

    winners = _one_per_event([item for item in evidence if item["disposition"] == "eligible"])
    for item in evidence:
        item.pop("_dedupe", None)
    stops = sorted({item["kind"] for item in winners if item["kind"] in CONTACT_STOPS})
    if contact_stop:
        stops.append(contact_stop)

    try:
        reviewed_at = timestamp(review["reviewed_at"])
        sources = [evidence_url(url) for url in review["sources_checked"]]
        complete = (review.get("coverage") == "complete" and bool(review.get("reviewer", "").strip())
                    and bool(sources) and timedelta(0) <= cutoff - reviewed_at <= MAX_REVIEW_AGE
                    and (not evidence or any(item["disposition"] != "invalid" for item in evidence)))
        if review.get("coverage_policy") == "purchase-radar-2.1":
            identity = review.get("identity_evidence") or {}
            complete = (
                complete and evidence_url(identity["source_url"]) in sources
                and bool(re.fullmatch(r"[0-9a-f]{64}", identity.get("capture_sha256", "")))
                and reviewed_at - MAX_REVIEW_AGE <= timestamp(identity["verified_at"]) <= reviewed_at
                and any(item["points"] > 0 and item.get("service_relevance") in ("direct", "adjacent")
                        and item["kind"] not in {"documented_commercial_model", "documented_customer_value"}
                        and evidence_url(item["source_url"]) in sources
                        and re.fullmatch(r"[0-9a-f]{64}", item.get("capture_sha256", "")) for item in winners)
            )
    except (AttributeError, KeyError, TypeError, ValueError):
        complete = False
    expired_only = (any(item["disposition"] == "expired" for item in evidence)
                    and not any(item["points"] != 0 for item in winners))
    if expired_only:
        complete = False

    penalties: dict[str, int] = {}
    counted = []
    for item in winners:
        if item["points"] < 0:
            penalties[item["kind"]] = min(penalties.get(item["kind"], 0), item["points"])
            counted.append(item)
    for dimension, limit in WEIGHTS.items():
        choices = [item for item in winners if item["dimension"] == dimension and item["points"] > 0
                   and (review.get("coverage_policy") != "purchase-radar-2.1"
                        or (item.get("service_relevance") in ("direct", "adjacent")
                            and re.fullmatch(r"[0-9a-f]{64}", str(item.get("capture_sha256") or ""))))]
        if choices:
            best = max(choices, key=lambda item: (item["points"], item["strong"], item["event_key"]))
            dimensions[dimension] = min(best["points"], limit)
            counted.append(best)
    for item in winners:
        item["disposition"] = "counted" if item in counted else "context_only"
    strong = sorted({item["kind"] for item in counted if item["strong"]})
    status = "EXCLUDED" if stops else "SCORED" if complete else "UNKNOWN"
    if status == "SCORED":
        capped_positive = min(sum(dimensions.values()), 100 if strong else 59)
        score = max(0, capped_positive + sum(penalties.values()))
        grade = "S" if score >= 80 else "A" if score >= 60 else "B" if score >= 40 else "C"
    else:
        score = grade = None
    contexts = review.get("context", {})
    return {
        "version": VERSION, "status": status, "score": score,
        "grade": grade if grade else "UNKNOWN" if status == "UNKNOWN" else None,
        "dimensions": dimensions if status == "SCORED" else dict.fromkeys(WEIGHTS),
        "penalties": penalties, "strong_signal_kinds": strong, "contact_stops": sorted(set(stops)),
        "counted_signal_kinds": sorted({item["kind"] for item in counted}),
        "evidence_freshness": ("CURRENT" if any(item["points"] != 0 for item in winners)
                               else "EXPIRED_ONLY" if expired_only
                               else "UNKNOWN"),
        "evidence": evidence,
        "research": {key: review.get(key) for key in ("coverage", "reviewer", "reviewed_at", "sources_checked")},
        "context": {axis: contexts.get(axis) or "UNKNOWN" for axis in CONTEXT_AXES},
    }
