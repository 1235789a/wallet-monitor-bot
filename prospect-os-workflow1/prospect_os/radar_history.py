"""Approval-bound handoff for authoritative central history DNC appends."""
from __future__ import annotations

from datetime import timedelta
from hashlib import sha256
import json

from .cross_channel_dedupe import normalize_domain_key
from .purchase_motivation import CONTACT_STOPS, evidence_url, timestamp
from .purchase_motivation_feedback import encoded, utc_now

# Repository policy names the authoritative central spreadsheet and tab.
CENTRAL_LEDGER = "https://docs.google.com/spreadsheets/d/1gMiJr8TODAvJxweoXb7Y6hoJPTvP7NVX0BUo-knnwmk/edit"
TAB = "History"


def digest(row):
    return sha256(encoded(row).encode()).hexdigest()


def proposals(conn, shadow):
    if shadow.get("mode") != "shadow":
        raise ValueError("expected a persisted shadow artifact")
    rows = {}
    for rec in shadow.get("rows", []):
        if rec.get("status") != "EXCLUDED" or rec.get("review_identity_status") == "mismatch":
            continue
        pid = rec["original_prospect_id"]
        domain = normalize_domain_key(rec["canonical_domain"])
        if not (pid and domain):
            continue
        snap = conn.execute(
            "SELECT payload,captured_at FROM motivation_snapshots WHERE snapshot_id=? AND prospect_id=?",
            (rec.get("snapshot_id"), pid),
        ).fetchone()
        if snap is None:
            continue
        raw = json.loads(snap[0])
        if raw.get("canonical_domain") != domain or raw.get("status") != "EXCLUDED":
            continue
        known_at = timestamp(snap[1]).isoformat()
        events = [json.loads(payload) for (payload,) in conn.execute(
            """SELECT payload FROM motivation_sales_events WHERE prospect_id=?
               AND kind IN ('REFUSED','DO_NOT_CONTACT') AND occurred_at<=? AND recorded_at<=?
               ORDER BY occurred_at, event_id""",
            (pid, known_at, known_at),
        )]
        for item in raw.get("evidence", []):
            if not (raw.get("review_identity_status") == "matched"
                    and item.get("kind") in CONTACT_STOPS and item.get("disposition") == "context_only"
                    and item.get("source_type") == "first_party_record" and item.get("evidence_grade") == "A"):
                continue
            try:
                events.append({"evidence_ref": evidence_url(item["source_url"]),
                               "event_id": "shadow:" + digest(item), "occurred_at": item["occurred_at"]})
            except (KeyError, TypeError, ValueError):
                continue
        for event in events:
            # A conflicting domain in the original verified event needs manual reconciliation.
            if event.get("canonical_domain") and normalize_domain_key(event["canonical_domain"]) != domain:
                continue
            row = {
                "source_tag": "CENTRAL_HISTORY", "original_prospect_id": pid, "canonical_domain": domain,
                "record_kind": "DO_NOT_CONTACT", "status": "DO_NOT_CONTACT",
                "evidence_ref": event["evidence_ref"], "verified_event_id": event["event_id"],
                "occurred_at": event["occurred_at"],
            }
            rows.setdefault(digest({"id": pid, "domain": domain, "kind": "DO_NOT_CONTACT"}), row)
    return {"status": "AWAITING_AUTHORITY_APPROVAL", "ledger": CENTRAL_LEDGER, "tab": TAB,
            "proposals": [{"key": key, "row_sha256": digest(row), "row": row} for key, row in sorted(rows.items())]}


def prepare_append(packet, approval):
    if (packet.get("ledger"), packet.get("tab")) != (CENTRAL_LEDGER, TAB):
        raise ValueError("unrecognized authoritative ledger destination")
    approved = timestamp(approval["approved_at"])
    if not (approval.get("approved_by") and approval.get("approval_ref") and
            timedelta(0) <= utc_now() - approved <= timedelta(days=7)):
        raise ValueError("current explicit operator approval required")
    chosen = set(approval["row_sha256"])
    rows = [p for p in packet["proposals"] if p["row_sha256"] in chosen and digest(p["row"]) == p["row_sha256"]]
    if not chosen or {p["row_sha256"] for p in rows} != chosen:
        raise ValueError("approval does not match exact proposal rows")
    return {"status": "APPEND_PENDING", "ledger": CENTRAL_LEDGER, "tab": TAB,
            "approval_ref": approval["approval_ref"],
            "rows": [{**p["row"], "radar_dnc_key": p["key"]} for p in rows]}


def reconcile_readback(packet, readback):
    if ((packet.get("ledger"), packet.get("tab")) != (CENTRAL_LEDGER, TAB)
            or (readback.get("ledger"), readback.get("tab")) != (CENTRAL_LEDGER, TAB)
            or not readback.get("read_ref")):
        raise ValueError("require authoritative History tab and actual readback reference")
    checks = []
    for row in packet["rows"]:
        matches = [candidate for candidate in readback["rows"] if candidate.get("radar_dnc_key") == row["radar_dnc_key"]]
        matches_exactly = len(matches) == 1 and all(matches[0].get(k) == v for k, v in row.items())
        checks.append({"radar_dnc_key": row["radar_dnc_key"], "confirmed": matches_exactly})
    return {"status": "SYNC_CONFIRMED" if checks and all(x["confirmed"] for x in checks) else "SYNC_PENDING_OR_CONFLICT",
            "checks": checks, "read_ref": readback["read_ref"]}
