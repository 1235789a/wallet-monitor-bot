#!/usr/bin/env python3
"""Private, read-only public research and controlled-study utilities."""
import argparse
import json
from pathlib import Path

from prospect_os.cross_channel_dedupe import CrossChannelDedupeEngine
from prospect_os.purchase_motivation import timestamp
from prospect_os.purchase_motivation_feedback import open_store
from prospect_os.purchase_radar import run_radar, write_private_json
from prospect_os.radar_experiment import prepare_study, study_results
from prospect_os.radar_history import proposals, prepare_append, reconcile_readback


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    radar = sub.add_parser("research")
    radar.add_argument("--config", type=Path, required=True)
    radar.add_argument("--history-index", type=Path)
    radar.add_argument("--output-dir", type=Path, required=True)
    plan = sub.add_parser("prepare-study")
    plan.add_argument("--research", type=Path, required=True)
    plan.add_argument("--reviews", type=Path, required=True)
    results = sub.add_parser("results")
    results.add_argument("--plan", type=Path, required=True)
    results.add_argument("--db", type=Path, required=True)
    results.add_argument("--events-complete-through", required=True)
    dnc = sub.add_parser("dnc-proposals")
    dnc.add_argument("--shadow-report", type=Path, required=True)
    dnc.add_argument("--db", type=Path, required=True)
    append = sub.add_parser("prepare-dnc-append")
    append.add_argument("--proposals", type=Path, required=True)
    append.add_argument("--approval", type=Path, required=True)
    receipt = sub.add_parser("verify-dnc-readback")
    receipt.add_argument("--append", type=Path, required=True)
    receipt.add_argument("--readback", type=Path, required=True)
    for command in (plan, results, dnc, append, receipt):
        command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if args.command == "research":
        history = CrossChannelDedupeEngine()
        if args.history_index:
            history.load_verified_history_index(args.history_index)
        result = run_radar(read(args.config), args.output_dir, history)
        print(json.dumps({**result["research"], "requests": len(result["research"]["requests"]),
                          "candidates": len(result["rows"]), "unresolved": len(result["unresolved_events"])}))
        return
    if args.command == "prepare-study":
        payload = prepare_study(read(args.research), read(args.reviews))
    elif args.command == "prepare-dnc-append":
        payload = prepare_append(read(args.proposals), read(args.approval))
    elif args.command == "verify-dnc-readback":
        payload = reconcile_readback(read(args.append), read(args.readback))
    else:
        if not args.db.is_file():
            parser.error("expected existing private feedback DB")
        with open_store(args.db) as conn:
            if args.command == "results":
                payload = study_results(conn, read(args.plan), complete_through=timestamp(args.events_complete_through))
            else:
                payload = proposals(conn, read(args.shadow_report))
    write_private_json(args.output, payload)


if __name__ == "__main__":
    main()
