"""Matched, human-approved commercial study and observed outcome accounting."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
import json
from math import isfinite

from .cross_channel_dedupe import REQUIRED_HISTORY_KEYS
from .purchase_motivation import timestamp
from .purchase_motivation_feedback import encoded, utc_now
from .radar_sources import VERTICALS

TARGET_PAIRS = 20
MIN_COPY_QA = 80
MATCH_FIELDS = ("vertical", "channel", "offer_version", "quote_amount", "quote_currency",
                "copy_rubric_version", "copy_quality_band", "window_days")
OPPORTUNITY = {"SOLUTION_REQUESTED", "PRICE_REQUESTED", "NEGOTIATION", "QUOTE_SENT", "PAID"}
METRICS = {"meaningful_reply": "MEANINGFUL_REPLY", "solution_requested": "SOLUTION_REQUESTED",
           "quoted": "QUOTE_SENT", "paid": "PAID"}


def _eligible(row, clearance):
    return (row["identity_status"] == "VERIFIED" and row["history_status"] == "HISTORY_CLEAR"
            and all(row["history_coverage"].get(source) is True for source in REQUIRED_HISTORY_KEYS)
            and row["vertical"] in VERTICALS and clearance.get("vertical") == row["vertical"]
            and row["canonical_domain"] == clearance.get("canonical_domain")
            and row["channel"] == clearance.get("channel") and row["channel"] in {"WA", "TG", "FB"}
            and clearance.get("stage") == "SEND_READY" and clearance.get("gate_evidence_ref")
            and clearance.get("copy_review_ref") and clearance.get("copy_rubric_version")
            and clearance.get("precontact_snapshot_ref")
            and clearance.get("offer_version") and clearance.get("channel_permission_ref")
            and clearance.get("copy_qa_score", 0) >= MIN_COPY_QA
            and isinstance(clearance.get("quote_amount"), (int, float))
            and not isinstance(clearance["quote_amount"], bool)
            and 0 < clearance["quote_amount"] < float("inf")
            and clearance.get("quote_currency")
            and isinstance(clearance.get("window_days"), int) and 7 <= clearance["window_days"] <= 90
            and row["status"] != "EXCLUDED")


def prepare_study(research, approvals):
    """Pair preapproved research candidates without sending or filling shortfalls."""
    clearances = {}
    for review in approvals.get("clearances", []):
        pid = review["original_prospect_id"]
        if pid in clearances:
            raise ValueError("clearance IDs must be unique")
        clearances[pid] = review
    high, traditional = defaultdict(list), defaultdict(list)
    blocked = Counter()
    used_ids, used_domains = set(), set()
    for row in research["rows"]:
        pid, domain = row["original_prospect_id"], row["canonical_domain"]
        if not domain or not pid or pid in used_ids or domain in used_domains:
            blocked["duplicate_or_unresolved_identity"] += 1
            continue
        used_ids.add(pid)
        used_domains.add(domain)
        high_motivation = (row["status"] == "SCORED" and row["grade"] in {"S", "A"}
                           and bool(row["strong_signal_kinds"])
                           and row["geo_relevance"] in {"EXPLICIT", "RELATED"})
        if row["history_status"] != "HISTORY_CLEAR":
            blocked[row["history_status"]] += 1
        if "signal_first" in row["lanes"] and not high_motivation:
            blocked["signal_candidates_below_high_motivation_threshold"] += 1
        clearance = clearances.get(pid, {})
        if not _eligible(row, clearance):
            blocked["missing_matched_identity_or_formal_clearance"] += 1
            continue
        clearance = {**clearance, "copy_quality_band": (clearance["copy_qa_score"] // 5) * 5}
        attrs = tuple(clearance[field] for field in MATCH_FIELDS)
        participant = {**row, "clearance": clearance}
        if clearance.get("research_cost_ref") and isinstance(clearance.get("research_money"), dict):
            participant["research_money"] = clearance["research_money"]
        if high_motivation and "signal_first" in row["lanes"]:
            high[attrs].append(participant)
        elif row["lanes"] == ["company_first"] and clearance.get("traditional_baseline_ref"):
            traditional[attrs].append(participant)

    pairs = []
    for key in sorted(high.keys() & traditional.keys()):
        # Baseline candidates enter in their existing order. Selection of the
        # challenger uses the frozen purchase score within each matched stratum.
        for a, b in zip(sorted(high[key], key=lambda r: (-r["score"], r["original_prospect_id"])), traditional[key]):
            if len(pairs) == TARGET_PAIRS:
                break
            pair_id = sha256((a["original_prospect_id"] + "|" + b["original_prospect_id"]).encode()).hexdigest()[:16]
            pair = {"pair_id": pair_id, "stratum": dict(zip(MATCH_FIELDS, key)), "signal": a, "traditional": b}
            pairs.append({**pair, "pair_sha256": sha256(encoded(pair).encode()).hexdigest()})
    return {"schema": "purchase-radar-matched-study-v1", "status": (
        "PENDING_USER_SEND_APPROVAL" if len(pairs) == TARGET_PAIRS else "INSUFFICIENT_ELIGIBLE_MATCHES"
    ), "pairs": pairs, "target_per_arm": TARGET_PAIRS, "shortfall_per_arm": TARGET_PAIRS - len(pairs),
        "eligible_signal": sum(map(len, high.values())), "eligible_traditional": sum(map(len, traditional.values())),
        "reviewed_candidates": len(research["rows"]), "blocking_counts_overlap": dict(blocked),
        "send_approvals": [], "generated_at": utc_now().isoformat()}


def _outcome_counts(arm):
    observed = len(arm)
    stats = {metric: sum(event_type in kinds for kinds, _ in arm) for metric, event_type in METRICS.items()}
    opportunities = sum(bool(kinds & OPPORTUNITY) for kinds, _ in arm)
    totals = [row.get("research_seconds") for _, row in arm]
    elapsed = sum(totals) if all(isinstance(t, (int, float)) and not isinstance(t, bool)
                                 and isfinite(t) and t >= 0 for t in totals) else None
    costs = [row.get("research_money") for _, row in arm]
    currencies = {c.get("currency") for c in costs if isinstance(c, dict)}
    amount = None
    if len(currencies) == 1 and None not in currencies and all(isinstance(c, dict) and isinstance(c.get("amount"), (int, float))
                                    and not isinstance(c["amount"], bool)
                                    and isfinite(c["amount"]) and c["amount"] >= 0 for c in costs):
        amount = sum(c["amount"] for c in costs)
    return {
        "observed_sent": observed, "events_by_prospect": stats, "commercial_opportunities": opportunities,
        "rates": {key: count / observed if observed else None for key, count in stats.items()},
        "research_seconds": elapsed,
        "research_seconds_per_opportunity": elapsed / opportunities if elapsed is not None and opportunities else None,
        "research_cost_per_opportunity": {"amount": amount / opportunities, "currency": next(iter(currencies))}
        if amount is not None and opportunities else None,
    }


def study_results(conn, plan, *, complete_through):
    if not plan.get("generated_at") or complete_through > utc_now():
        raise ValueError("invalid study coverage cutoff")
    if plan.get("schema") != "purchase-radar-matched-study-v1":
        raise ValueError("unrecognized experiment plan")
    raw_approvals = plan.get("send_approvals", [])
    approvals = {row["pair_id"]: row for row in raw_approvals}
    if len(approvals) != len(raw_approvals):
        raise ValueError("duplicate pair send approval")
    missing = Counter()
    arms = {"signal": [], "traditional": []}
    for pair in plan["pairs"]:
        approval = approvals.get(pair["pair_id"], {})
        if not approval.get("approved_by") or not approval.get("approval_ref"):
            missing["approval_missing"] += 1
            continue
        actual_digest = sha256(encoded({key: value for key, value in pair.items() if key != "pair_sha256"}).encode()).hexdigest()
        if actual_digest != pair["pair_sha256"] or actual_digest != approval.get("pair_sha256"):
            missing["pair_differs_from_approval"] += 1
            continue
        approved_at = timestamp(approval["approved_at"])
        if approved_at < timestamp(plan["generated_at"]):
            missing["approval_before_plan"] += 1
            continue
        outcomes = {}
        sent_at = {}
        if len(plan["pairs"]) != TARGET_PAIRS and approval.get("pilot_approved") is not True:
            missing["partial_pilot_not_approved"] += 1
            continue
        for arm in arms:
            row = pair[arm]
            pid = row["original_prospect_id"]
            if pid != approval.get(arm + "_prospect_id"):
                break
            events = [(kind, timestamp(when), json.loads(payload)) for kind, when, payload in conn.execute(
                """SELECT kind, occurred_at, payload FROM motivation_sales_events
                   WHERE prospect_id=? AND occurred_at<=? ORDER BY occurred_at,event_id""",
                (pid, complete_through.isoformat()),
            )]
            delivery = next(((when, payload) for kind, when, payload in events if kind == "FIRST_CONTACT"), None)
            if delivery is None:
                break
            sent, record = delivery
            if (sent <= approved_at or any(when < sent for _, when, _ in events)
                    or record.get("study_pair_sha256") != actual_digest
                    or record.get("study_copy_review_ref") != row["clearance"]["copy_review_ref"]
                    or record.get("study_offer_version") != pair["stratum"]["offer_version"]):
                break
            horizon = sent + timedelta(days=pair["stratum"]["window_days"])
            if horizon > complete_through:
                break
            terms = (pair["stratum"]["quote_amount"], pair["stratum"]["quote_currency"])
            if any((actual.get("quote_amount"), actual.get("quote_currency")) != terms
                   for kind, when, actual in events if kind == "QUOTE_SENT" and sent <= when <= horizon):
                missing["quote_terms_missing_or_changed"] += 1
                break
            sent_at[arm] = sent
            outcomes[arm] = ({kind for kind, when, _ in events if sent <= when <= horizon}, row)
        if len(outcomes) != 2:
            missing["unverified_immature_or_preexisting_contact"] += 1
            continue
        if abs(sent_at["signal"] - sent_at["traditional"]) > timedelta(days=1):
            missing["send_timing_outside_pair_window"] += 1
            continue
        for arm in arms:
            arms[arm].append(outcomes[arm])
    return {"status": "OBSERVED_DESCRIPTIVE" if arms["signal"] else "NO_OBSERVED_MATCHED_OUTCOMES",
            "planned_pairs": len(plan["pairs"]), "observed_pairs": len(arms["signal"]),
            "coverage_complete_through": complete_through.isoformat(), "withheld_pairs": dict(missing),
            **{arm: _outcome_counts(rows) for arm, rows in arms.items()}}
