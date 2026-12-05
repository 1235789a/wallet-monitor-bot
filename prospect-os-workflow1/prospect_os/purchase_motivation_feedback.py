"""Private SQLite storage and outcome attribution for shadow predictions."""

from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from .purchase_motivation import VERSION, timestamp

SALES_EVENTS = {
    "FIRST_CONTACT", "MEANINGFUL_REPLY", "FREE_ASSESSMENT_ACCEPTED", "SOLUTION_REQUESTED",
    "PRICE_REQUESTED", "SALES_CONVERSATION", "NEGOTIATION", "QUOTE_SENT", "PAID", "REFUSED",
    "LOST", "DO_NOT_CONTACT",
}
CONVERSATION_EVENTS = {"MEANINGFUL_REPLY", "SOLUTION_REQUESTED", "PRICE_REQUESTED",
                       "SALES_CONVERSATION", "NEGOTIATION"}
MIN_REPORT_SAMPLE = 20

SCHEMA = """
CREATE TABLE IF NOT EXISTS motivation_snapshots (
    snapshot_id TEXT PRIMARY KEY,
    prospect_id TEXT NOT NULL,
    captured_at TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS motivation_snapshots_by_prospect
    ON motivation_snapshots(prospect_id, captured_at);
CREATE TRIGGER IF NOT EXISTS motivation_snapshots_no_update
    BEFORE UPDATE ON motivation_snapshots BEGIN SELECT RAISE(ABORT, 'immutable prediction'); END;
CREATE TRIGGER IF NOT EXISTS motivation_snapshots_no_delete
    BEFORE DELETE ON motivation_snapshots BEGIN SELECT RAISE(ABORT, 'immutable prediction'); END;
CREATE TABLE IF NOT EXISTS motivation_sales_events (
    event_id TEXT PRIMARY KEY,
    prospect_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    payment_ref TEXT UNIQUE,
    invoice_id TEXT UNIQUE,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS motivation_sales_events_by_prospect
    ON motivation_sales_events(prospect_id, occurred_at);
"""


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def encoded(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False)


@contextmanager
def open_store(path: Path):
    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        with conn:
            yield conn
    finally:
        conn.close()


def save_snapshots(conn: sqlite3.Connection, rows: list[dict], *, captured_at: datetime) -> list[dict]:
    """Append immutable predictions and reuse the original capture for exact retries."""
    saved = []
    for row in rows:
        payload = encoded(row)
        assessment = {key: value for key, value in row.items() if key != "evidence_cutoff"}
        snapshot_id = hashlib.sha256(encoded(assessment).encode()).hexdigest()
        conn.execute(
            "INSERT INTO motivation_snapshots VALUES (?, ?, ?, ?) ON CONFLICT(snapshot_id) DO NOTHING",
            (snapshot_id, row["original_prospect_id"], captured_at.isoformat(), payload),
        )
        capture, original = conn.execute(
            "SELECT captured_at, payload FROM motivation_snapshots WHERE snapshot_id = ?", (snapshot_id,),
        ).fetchone()
        saved.append({**json.loads(original), "snapshot_id": snapshot_id, "captured_at": capture})
    return saved


def contact_stop(conn: sqlite3.Connection, prospect_id: str, *, cutoff: datetime) -> str | None:
    row = conn.execute(
        """SELECT kind FROM motivation_sales_events
           WHERE prospect_id = ? AND kind IN ('REFUSED', 'DO_NOT_CONTACT') AND occurred_at <= ?
           AND recorded_at <= ? ORDER BY occurred_at LIMIT 1""",
        (prospect_id, cutoff.isoformat(), cutoff.isoformat()),
    ).fetchone()
    return row[0].lower() if row else None


def record_sales_events(conn: sqlite3.Connection, events: list[dict]) -> None:
    """Log observed events from auditable references; never infer contact, acceptance or payment."""
    now = utc_now()
    for event in events:
        kind = event.get("kind")
        for key in ("event_id", "original_prospect_id", "evidence_ref"):
            if not isinstance(event.get(key), str) or not event[key].strip():
                raise ValueError(f"sales event requires {key}")
        if kind not in SALES_EVENTS or event.get("verified") is not True:
            raise ValueError("requires a supported, verified sales event")
        occurred = timestamp(event["occurred_at"])
        if occurred > now:
            raise ValueError("sales event cannot occur in the future")
        if kind in {"REFUSED", "LOST"} and not str(event.get("reason") or "").strip():
            raise ValueError("refusal and loss require a reason")
        payment_ref = invoice_id = None
        if kind == "PAID":
            payment_ref = event.get("payment_ref")
            invoice_id = event.get("invoice_id")
            amount = event.get("amount")
            if (event.get("payment_verified") is not True
                    or not isinstance(payment_ref, str) or not payment_ref.strip()
                    or not isinstance(invoice_id, str) or not invoice_id.strip()
                    or isinstance(amount, bool) or not isinstance(amount, (int, float))
                    or not 0 < amount < float("inf")
                    or not re.fullmatch(r"[A-Z][A-Z0-9]{2,9}", str(event.get("currency", "")))):
                raise ValueError("PAID requires an attributed verified payment, invoice, amount and currency")
            payment_ref = payment_ref.strip()
            invoice_id = invoice_id.strip()
        payload = encoded({**event, "occurred_at": occurred.isoformat()})
        conn.execute(
            """INSERT INTO motivation_sales_events VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(event_id) DO NOTHING""",
            (event["event_id"], event["original_prospect_id"], kind, occurred.isoformat(),
             now.isoformat(), payment_ref, invoice_id, payload),
        )
        prior, = conn.execute("SELECT payload FROM motivation_sales_events WHERE event_id = ?",
                              (event["event_id"],)).fetchone()
        if prior != payload:
            raise ValueError("event_id already refers to different evidence")


def _metrics(cohort: list[tuple[dict, list[dict]]]) -> dict:
    per_prospect = [{event["kind"] for event in events} for _, events in cohort]
    reached = sum("FIRST_CONTACT" in kinds for kinds in per_prospect)
    counts = {
        "qualified": len(cohort),
        "first_contacted": reached,
        "meaningful_reply": sum("MEANINGFUL_REPLY" in kinds for kinds in per_prospect),
        "commercial_conversation": sum(bool(kinds & CONVERSATION_EVENTS) for kinds in per_prospect),
    }
    for kind in sorted(SALES_EVENTS - {"FIRST_CONTACT", "MEANINGFUL_REPLY"}):
        counts[kind.lower()] = sum(kind in kinds for kinds in per_prospect)
    losses = Counter((event["kind"], event["reason"]) for _, events in cohort for event in events
                     if event["kind"] in {"REFUSED", "LOST"})
    metrics = ("meaningful_reply", "commercial_conversation", "quote_sent", "paid")
    return {
        "counts": counts,
        "reason_event_counts": [{"kind": kind, "reason": reason, "count": count}
                                for (kind, reason), count in sorted(losses.items())],
        "per_100_qualified": {key: round(100 * counts[key] / len(cohort), 2)
                              if len(cohort) >= MIN_REPORT_SAMPLE else None for key in metrics},
        "rate_among_contacted": {key: round(counts[key] / reached, 4)
                                 if reached >= MIN_REPORT_SAMPLE else None for key in metrics},
        "rate_status": "descriptive" if len(cohort) >= MIN_REPORT_SAMPLE else "insufficient_sample",
    }


def feedback_report(conn: sqlite3.Connection, *, cohort_since: datetime,
                    complete_through: datetime, window_days: int = 30) -> dict:
    """Report closed, equally observed cohorts from the first eligible prediction per company."""
    if not 1 <= window_days <= 365 or not cohort_since < complete_through <= utc_now():
        raise ValueError("invalid observation window or coverage dates")
    histories = defaultdict(list)
    for prospect, kind, occurred, payload in conn.execute(
        """SELECT prospect_id, kind, occurred_at, payload FROM motivation_sales_events
           WHERE occurred_at <= ? ORDER BY occurred_at, event_id""", (complete_through.isoformat(),),
    ):
        histories[prospect].append((kind, timestamp(occurred), json.loads(payload)))

    cohort = []
    by_signal = defaultdict(list)
    counted = set()
    withheld = Counter()
    for prospect, captured, payload in conn.execute(
        """SELECT prospect_id, captured_at, payload FROM motivation_snapshots
           WHERE captured_at >= ? AND captured_at <= ? ORDER BY captured_at, snapshot_id""",
        (cohort_since.isoformat(), complete_through.isoformat()),
    ):
        if prospect in counted:
            continue
        row = json.loads(payload)
        if (row.get("mode") != "shadow" or row.get("version") != VERSION
                or row.get("prospective_run") is not True
                or row.get("qualified_for_shadow_ranking") is not True):
            continue
        counted.add(prospect)
        captured_at = timestamp(captured)
        horizon = captured_at + timedelta(days=window_days)
        history = histories[prospect]
        first_contact = next((occurred for kind, occurred, _ in history if kind == "FIRST_CONTACT"), None)
        if any(occurred <= captured_at for _, occurred, _ in history):
            withheld["already_in_sales_history"] += 1
            continue
        if horizon > complete_through:
            withheld["incomplete_followup_window"] += 1
            continue
        if any(kind not in {"FIRST_CONTACT", "DO_NOT_CONTACT"} and occurred <= horizon
               and (first_contact is None or occurred < first_contact) for kind, occurred, _ in history):
            withheld["missing_first_contact_evidence"] += 1
            continue
        outcomes = [event for kind, occurred, event in history if occurred <= horizon and (
            (first_contact is not None and occurred >= first_contact)
            or kind == "DO_NOT_CONTACT"
        )]
        entry = (row, outcomes)
        cohort.append(entry)
        signal_kinds = row["counted_signal_kinds"] if row["status"] == "SCORED" else []
        for kind in signal_kinds or [row["status"].lower() if row["status"] != "SCORED" else "no_counted_signals"]:
            by_signal[kind].append(entry)
    return {
        "version": VERSION, "cohort_since": cohort_since.isoformat(),
        "events_complete_through": complete_through.isoformat(), "window_days_from_capture": window_days,
        "minimum_denominator_for_rates": MIN_REPORT_SAMPLE, "withheld": dict(withheld),
        "overall": _metrics(cohort), "by_signal": {key: _metrics(rows) for key, rows in sorted(by_signal.items())},
    }
