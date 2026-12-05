"""Daily27 observer. Its output is private and never enters formal allocation or QA."""

from __future__ import annotations

from datetime import date, datetime, time, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

from .cross_channel_dedupe import normalize_domain_key
from .daily27_models import CandidateRecord
from .purchase_motivation import VERSION, assess_purchase_motivation
from .purchase_motivation_feedback import contact_stop, open_store, save_snapshots, utc_now


def reject_nonfinite(value: str) -> None:
    raise ValueError(f"non-finite JSON constant: {value}")


def _capture_matches(root: Path, proof: dict) -> bool:
    try:
        capture = (root / proof["capture_path"]).resolve()
        return (capture.is_relative_to(root / "captures") and capture.is_file()
                and capture.stat().st_size <= 2_000_000
                and sha256(capture.read_bytes()).hexdigest() == proof["capture_sha256"])
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        return False


class PurchaseMotivationShadow:
    def __init__(self, directory: Path, manifest: Path | None = None) -> None:
        self.directory = directory
        self.reviews = {}
        if manifest is None:
            return
        with manifest.open(encoding="utf-8") as handle:
            data = json.load(handle, parse_constant=reject_nonfinite)
        if not isinstance(data, dict) or data.get("schema") != VERSION or not isinstance(data.get("reviews"), list):
            raise ValueError(f"expected a {VERSION} manifest with a reviews array")
        for review in data["reviews"]:
            if not isinstance(review, dict):
                raise ValueError("review must be an object")
            key = review.get("original_prospect_id")
            if not isinstance(key, str) or not key.strip() or key in self.reviews:
                raise ValueError("review requires a unique original_prospect_id")
            domain = review.get("canonical_domain")
            if not isinstance(domain, str) or not normalize_domain_key(domain):
                raise ValueError(f"review {key} requires canonical_domain")
            for field in ("signals", "sources_checked"):
                if not isinstance(review.get(field, []), list):
                    raise ValueError(f"review {key} field {field} must be an array")
            if not isinstance(review.get("context", {}), dict):
                raise ValueError(f"review {key} context must be an object")
            if review.get("coverage_policy") == "purchase-radar-2.1":
                base = manifest.resolve().parent
                if not _capture_matches(base, review.get("identity_evidence") or {}):
                    review["coverage"] = "partial"
                for signal in review.get("signals", []):
                    if isinstance(signal, dict) and not _capture_matches(base, signal):
                        signal["reviewed"] = False
            self.reviews[key] = review

    def record(self, run_date: date, qualified: dict[str, list[CandidateRecord]],
               processed: list[CandidateRecord], research_identities: set[tuple[str, str]]) -> None:
        started = perf_counter()
        captured = utc_now()
        cutoff = min(captured, datetime.combine(run_date, time.max, timezone.utc))
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        rows = []
        used = set()
        with open_store(self.directory / "purchase-motivation.sqlite3") as conn:
            for channel, candidates in qualified.items():
                sidecar_rows = []
                for old_rank, rec in enumerate(candidates, start=1):
                    row = self._row(rec, cutoff, run_date, old_rank,
                                    contact_stop(conn, rec.original_prospect_id, cutoff=cutoff),
                                    research_allowed=True)
                    sidecar_rows.append(row)
                    used.add((rec.original_prospect_id, normalize_domain_key(rec.canonical_domain)))
                ordered = sorted(
                    (row for row in sidecar_rows if row["status"] == "SCORED"),
                    key=lambda row: (-row["score"], row["daily27_rank"]),
                )
                for rank, row in enumerate(ordered, start=1):
                    row["shadow_rank"] = rank
                rows.extend(sidecar_rows)
            for rec in processed:
                key = (rec.original_prospect_id, normalize_domain_key(rec.canonical_domain))
                if not key[0] or key in used:
                    continue
                used.add(key)
                rows.append(self._row(rec, cutoff, run_date, None,
                                      contact_stop(conn, rec.original_prospect_id, cutoff=cutoff),
                                      research_allowed=(rec.history_status == "HISTORY_CLEAR"
                                                        and key in research_identities)))
            for row in rows:
                row["prospective_run"] = run_date == captured.date()
                row["evidence_cutoff"] = cutoff.isoformat()
            rows = save_snapshots(conn, rows, captured_at=captured)
        payload = {"version": VERSION, "mode": "shadow", "run_date": run_date.isoformat(),
                   "generated_at": captured.isoformat(), "evidence_cutoff": cutoff.isoformat(),
                   "local_scoring_and_storage_ms": round((perf_counter() - started) * 1000, 2),
                   "rows": rows}
        path = self.directory / f"purchase-motivation-{run_date}.json"
        with NamedTemporaryFile("w", dir=self.directory, encoding="utf-8", delete=False) as out:
            temp_path = Path(out.name)
            try:
                json.dump(payload, out, ensure_ascii=False, indent=2, allow_nan=False)
                out.write("\n")
                out.close()
                temp_path.replace(path)
            finally:
                temp_path.unlink(missing_ok=True)

    def _row(self, rec: CandidateRecord, cutoff: datetime, run_date: date, old_rank: int | None,
             stop: str | None, *, research_allowed: bool) -> dict:
        review = self.reviews.get(rec.original_prospect_id)
        domain = normalize_domain_key(rec.canonical_domain)
        matched = review is not None and domain == normalize_domain_key(review["canonical_domain"])
        if rec.history_status == "HISTORY_REFUSAL_EXCLUDE":
            stop = rec.history_status
        # DNC evidence remains actionable in shadow even for a candidate already held by Daily27.
        if matched and not research_allowed:
            review = {"signals": [item for item in review.get("signals", []) if isinstance(item, dict)
                                  and item.get("kind") in {"explicit_refusal", "do_not_contact"}]}
        assessment = assess_purchase_motivation(review if matched else None, cutoff=cutoff, contact_stop=stop)
        if old_rank is not None:
            assessment["context"]["icp_match"] = "DAILY27_ICP_PASS"
        elif research_allowed:
            assessment["context"]["icp_match"] = "DAILY27_ICP_AND_SOURCE_PASS"
        return {
            "mode": "shadow", "run_date": run_date.isoformat(),
            "original_prospect_id": rec.original_prospect_id, "canonical_domain": domain,
            "channel": rec.channel, "history_status": rec.history_status, "daily27_stage": rec.stage,
            "qualified_for_shadow_ranking": old_rank is not None and assessment["status"] != "EXCLUDED",
            "daily27_rank": old_rank, "shadow_rank": None,
            "review_identity_status": "matched" if matched else "mismatch" if review else "missing",
            **assessment,
        }
