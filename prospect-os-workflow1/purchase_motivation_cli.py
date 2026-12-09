#!/usr/bin/env python3
"""Import verified sales records and report shadow cohort outcomes."""

import argparse
import json
from pathlib import Path
import sqlite3

from prospect_os.purchase_motivation import timestamp
from prospect_os.purchase_motivation_feedback import feedback_report, open_store, record_sales_events


def main() -> int:
    parser = argparse.ArgumentParser(description="Purchase Motivation V2.0 private feedback and reporting")
    parser.add_argument("--db", type=Path, required=True, help="Private purchase-motivation.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)
    ingest = sub.add_parser("record-events", help="Import an array of verified sales events atomically")
    ingest.add_argument("--input", type=Path, required=True)
    report = sub.add_parser("report", help="Report mature cohorts under verified event coverage")
    report.add_argument("--cohort-since", required=True, help="ISO timestamp with UTC offset")
    report.add_argument("--events-complete-through", required=True,
                        help="ISO timestamp through which the operator has verified complete event coverage")
    report.add_argument("--window-days", type=int, default=30)
    args = parser.parse_args()

    if not args.db.is_file():
        parser.error("--db must point to an existing private shadow store")

    try:
        with open_store(args.db) as conn:
            if args.command == "record-events":
                events = json.loads(args.input.read_text(encoding="utf-8"))
                if not isinstance(events, list) or not all(isinstance(event, dict) for event in events):
                    raise ValueError("input must be an array of sales-event objects")
                record_sales_events(conn, events)
                result = {"events_validated": len(events)}
            else:
                result = feedback_report(conn, cohort_since=timestamp(args.cohort_since),
                                         complete_through=timestamp(args.events_complete_through),
                                         window_days=args.window_days)
    except (OSError, TypeError, ValueError, KeyError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
