import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from prospect_os.cross_channel_dedupe import CrossChannelDedupeEngine
from prospect_os.daily27_models import CandidateRecord
from prospect_os.daily27_pipeline import Daily27Pipeline
from prospect_os.purchase_motivation import VERSION, assess_purchase_motivation
from prospect_os.purchase_motivation_feedback import (
    contact_stop, feedback_report, open_store, record_sales_events, save_snapshots,
)
from prospect_os.purchase_motivation_shadow import PurchaseMotivationShadow
from prospect_os.purchase_signal_dictionary import signal_hints


NOW = datetime(2026, 12, 5, 12, tzinfo=timezone.utc)


def proof(kind, day=1, *, key=None, source_type="official", **fields):
    return {
        "kind": kind, "event_key": key or kind, "reviewed": True,
        "source_url": f"https://candidate.example/evidence/{kind}",
        "excerpt": f"Verbatim test reference for {kind}",
        "occurred_at": (NOW - timedelta(days=day)).date().isoformat(),
        "verified_at": (NOW - timedelta(minutes=5)).isoformat(),
        "source_type": source_type, "evidence_grade": "A", "confidence": 1,
        **fields,
    }


def review(*signals, **fields):
    return {
        "coverage": "complete", "reviewer": "tester",
        "reviewed_at": (NOW - timedelta(minutes=5)).isoformat(),
        "sources_checked": ["https://candidate.example/updates"],
        "signals": list(signals), **fields,
    }


def assess(*signals, **fields):
    return assess_purchase_motivation(review(*signals, **fields), cutoff=NOW)


class ScoringTests(unittest.TestCase):
    def test_icp_reply_geo_and_payment_support_do_not_add_purchase_points(self):
        context = {"icp_match": "HIGH", "reply_willingness": "HIGH",
                   "geo_opportunity": "HIGH", "payment_feasibility": "USDT"}
        score = assess(context=context)
        self.assertEqual((score["score"], score["grade"]), (0, "C"))
        self.assertEqual(score["context"], context)

    def test_activity_and_crypto_support_are_context_only(self):
        score = assess(proof("general_activity"), proof("crypto_payment_support"))
        self.assertEqual(score["score"], 0)
        self.assertEqual(score["counted_signal_kinds"], [])

    def test_verified_paid_ad_does_not_supply_budget(self):
        ad = proof("observed_paid_ad", source_type="ad_library")
        mislabeled = proof("documented_marketing_budget", source_type="ad_library")
        score = assess(ad, mislabeled)
        self.assertEqual(score["dimensions"]["marketing_investment"], 15)
        self.assertFalse(score["strong_signal_kinds"])
        self.assertEqual(score["evidence"][1]["disposition"], "invalid")
        self.assertNotIn("marketing_amount", score["evidence"][0])

    def test_explicit_procurement_and_independent_support_can_reach_100(self):
        score = assess(
            proof("active_procurement", source_type="procurement_portal", service_relevance="direct"),
            proof("documented_marketing_budget", day=2, marketing_amount={"amount": 3000, "currency": "USD"},
                  service_relevance="direct"),
            proof("market_expansion", day=3),
            proof("documented_customer_value", day=4),
            proof("external_marketing_purchase", day=5),
        )
        self.assertEqual((score["score"], score["grade"]), (100, "S"))
        self.assertIn("active_procurement", score["strong_signal_kinds"])

    def test_weak_signals_cannot_stack_into_strong(self):
        signals = [
            proof("acquisition_hiring", source_type="employer_job_post"),
            proof("documented_marketing_spend", day=2, marketing_amount={"amount": 2000, "currency": "USD"}),
            proof("market_expansion", day=3), proof("documented_customer_value", day=4),
            proof("commercial_partnership_request", day=5),
        ]
        score = assess(*signals)
        self.assertEqual(sum(score["dimensions"].values()), 79)
        self.assertEqual((score["score"], score["grade"]), (59, "B"))
        self.assertEqual(score["strong_signal_kinds"], [])
        self.assertEqual(assess(*signals, proof("incumbent_provider", day=6))["score"], 41)

    def test_expiry_and_future_evidence(self):
        score = assess(proof("active_procurement", day=65, service_relevance="direct"),
                       proof("observed_paid_ad", expires_at=NOW.date().isoformat()),
                       proof("acquisition_hiring", verified_at=(NOW + timedelta(minutes=1)).isoformat()))
        self.assertIsNone(score["score"])
        self.assertEqual(score["evidence_freshness"], "EXPIRED_ONLY")
        self.assertEqual([item["disposition"] for item in score["evidence"]], ["expired", "expired", "invalid"])

    def test_syndication_and_same_event_across_dimensions(self):
        direct = proof("active_procurement", key="rfp-2026-19", service_relevance="direct")
        copy = proof("active_procurement", key="alternate-rfp-title", source_type="trade_press",
                     source_url="https://third-party.example/news/19", evidence_grade="B")
        other_dimension = proof("external_marketing_purchase", key="rfp-2026-19", day=2)
        score = assess(direct, copy, other_dimension)
        self.assertEqual(score["score"], 30)
        self.assertEqual([item["disposition"] for item in score["evidence"]],
                         ["counted", "duplicate_event", "duplicate_event"])

    def test_incumbent_penalty_and_permanent_refusal_override(self):
        signals = [proof("active_procurement", service_relevance="direct"),
                   proof("incumbent_provider", day=2)]
        self.assertEqual(assess(*signals)["score"], 12)
        refused = assess(*signals, proof("explicit_refusal", day=600, expires_at="2025-01-02"),
                         coverage="partial")
        self.assertEqual((refused["status"], refused["score"]), ("EXCLUDED", None))
        self.assertEqual(refused["contact_stops"], ["explicit_refusal"])

    def test_insufficient_or_unverifiable_evidence_stays_unknown(self):
        for result in (assess(coverage="partial"), assess(sources_checked=[]),
                       assess(proof("active_procurement", source_url="https://google.com/search?q=test")),
                       assess_purchase_motivation(None, cutoff=NOW)):
            self.assertEqual((result["score"], result["grade"]), (None, "UNKNOWN"))

    def test_multilingual_vertical_hints_have_no_scoring_effect(self):
        self.assertIn("acquisition_hiring", signal_hints("New Founding Growth role", "en", "ai_software_b2b_agency"))
        self.assertEqual(signal_hints("Команда объявила запуск мейннета.", "ru-RU", "web3_blockchain"),
                         ["product_launch"])
        self.assertEqual(assess()["score"], 0)


def actual(prospect, kind, days_after=3, **fields):
    return {
        "event_id": f"{prospect}-{kind}", "original_prospect_id": prospect, "kind": kind,
        "evidence_ref": "private:verified-test-record", "verified": True,
        "occurred_at": (NOW + timedelta(days=days_after)).isoformat(), **fields,
    }


class FeedbackTests(unittest.TestCase):
    def test_temporal_attribution_distinguishes_free_assessment_payment_and_late_predictions(self):
        later = NOW + timedelta(days=60)
        fields = {"mode": "shadow", "version": VERSION, "qualified_for_shadow_ranking": True,
                  "prospective_run": True, "status": "SCORED", "counted_signal_kinds": ["active_procurement"]}
        with TemporaryDirectory() as root, open_store(Path(root) / "test.db") as conn:
            rows = [{**fields, "original_prospect_id": name, "score": 65}
                    for name in ("free", "paid", "uncontacted")]
            first = save_snapshots(conn, rows, captured_at=NOW)
            self.assertEqual(first, save_snapshots(conn, rows, captured_at=NOW + timedelta(hours=1)))
            save_snapshots(conn, [{**fields, "original_prospect_id": "late", "score": 95}],
                           captured_at=NOW + timedelta(days=6))
            save_snapshots(conn, [{**fields, "original_prospect_id": "paid", "score": 92}],
                           captured_at=NOW + timedelta(days=8))
            with patch("prospect_os.purchase_motivation_feedback.utc_now", return_value=later):
                record_sales_events(conn, [
                    actual("free", "FIRST_CONTACT", 1),
                    actual("free", "FREE_ASSESSMENT_ACCEPTED"),
                    actual("paid", "FIRST_CONTACT", 1),
                    actual("paid", "MEANINGFUL_REPLY", 2),
                    actual("paid", "QUOTE_SENT", 3),
                    actual("paid", "PAID", 4, amount=700, currency="USDT",
                           invoice_id="invoice-1", payment_ref="tx-1", payment_verified=True),
                    actual("late", "FIRST_CONTACT", 1),
                ])
                result = feedback_report(conn, cohort_since=NOW - timedelta(days=1), complete_through=later)
            counts = result["overall"]["counts"]
            self.assertEqual((counts["qualified"], counts["first_contacted"], counts["paid"]), (3, 2, 1))
            self.assertEqual((counts["free_assessment_accepted"], counts["commercial_conversation"]), (1, 1))
            self.assertEqual(result["withheld"], {"already_in_sales_history": 1})
            self.assertIsNone(result["overall"]["per_100_qualified"]["paid"])
            self.assertEqual(first[1]["score"], 65)
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("UPDATE motivation_snapshots SET payload = '{}'")
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("DELETE FROM motivation_snapshots")

    def test_contact_stop_is_observed_and_persists(self):
        later = NOW + timedelta(days=60)
        with TemporaryDirectory() as root, open_store(Path(root) / "test.db") as conn:
            with patch("prospect_os.purchase_motivation_feedback.utc_now", return_value=later):
                event = actual("a", "REFUSED", reason="asked us to stop")
                record_sales_events(conn, [event, event])
                with self.assertRaisesRegex(ValueError, "different evidence"):
                    record_sales_events(conn, [{**event, "reason": "conflicting"}])
            self.assertIsNone(contact_stop(conn, "a", cutoff=NOW))
            self.assertEqual(contact_stop(conn, "a", cutoff=later), "refused")

    def test_payment_must_be_attributed_and_unique(self):
        with TemporaryDirectory() as root, open_store(Path(root) / "test.db") as conn:
            with patch("prospect_os.purchase_motivation_feedback.utc_now", return_value=NOW + timedelta(days=10)):
                payment = actual("a", "PAID", payment_verified=True, amount=100,
                                 currency="USD", payment_ref="bank-1", invoice_id="invoice-1")
                with self.assertRaisesRegex(ValueError, "attributed"):
                    record_sales_events(conn, [{**payment, "payment_ref": ""}])
                record_sales_events(conn, [payment, payment])
                with self.assertRaises(sqlite3.IntegrityError):
                    record_sales_events(conn, [{**payment, "event_id": "new-event", "original_prospect_id": "b"}])

    def test_closed_cohort_rates_have_distinct_denominators(self):
        later = NOW + timedelta(days=60)
        with TemporaryDirectory() as root, open_store(Path(root) / "test.db") as conn:
            names = [f"candidate-{i}" for i in range(20)]
            rows = [{"mode": "shadow", "version": VERSION, "qualified_for_shadow_ranking": True,
                     "original_prospect_id": name, "prospective_run": True, "status": "SCORED",
                     "counted_signal_kinds": ["active_procurement"]} for name in names]
            save_snapshots(conn, rows, captured_at=NOW)
            with patch("prospect_os.purchase_motivation_feedback.utc_now", return_value=later):
                record_sales_events(conn, [actual(name, "FIRST_CONTACT") for name in names] + [
                    actual(names[0], "MEANINGFUL_REPLY", 4),
                    actual(names[0], "QUOTE_SENT", 5),
                    actual(names[1], "FREE_ASSESSMENT_ACCEPTED", 4),
                    actual(names[2], "PAID", 31, payment_verified=True, amount=100,
                           currency="USD", payment_ref="outside-window", invoice_id="invoice-later"),
                ])
                early = feedback_report(conn, cohort_since=NOW - timedelta(days=1),
                                        complete_through=NOW + timedelta(days=15))
                self.assertEqual(early["withheld"], {"incomplete_followup_window": 20})
                result = feedback_report(conn, cohort_since=NOW - timedelta(days=1), complete_through=later)
            signal = result["by_signal"]["active_procurement"]
            self.assertEqual(signal["per_100_qualified"]["meaningful_reply"], 5.0)
            self.assertEqual(signal["rate_among_contacted"]["quote_sent"], 0.05)
            self.assertEqual(signal["counts"]["paid"], 0)


class Daily27ShadowTests(unittest.TestCase):
    @staticmethod
    def candidate(name, size="2-10", **fields):
        return CandidateRecord(
            original_prospect_id=name, company_name=f"{name} Software",
            discovery_source_url=f"https://directory.example/companies/{name}",
            official_url=f"https://{name}.example", canonical_domain=f"{name}.example",
            channel="TG", contact_url=f"https://t.me/{name}_founder",
            recipient_verified=True, contact_qualified=True, claimed_size_range=size,
            primary_service="Cloud software", observed_site_fact="Offers ERP integration.", **fields,
        )

    def test_shadow_reorders_only_sidecar_and_leaves_historical_and_send_gates_intact(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            manifest = root / "review.json"
            manifest.write_text(json.dumps({"schema": VERSION, "reviews": [
                review(original_prospect_id="first", canonical_domain="first.example"),
                review(proof("active_procurement", service_relevance="direct"),
                       proof("documented_marketing_budget", day=2,
                             marketing_amount={"amount": 5000, "currency": "USD"}),
                       proof("market_expansion", day=3),
                       original_prospect_id="second", canonical_domain="second.example"),
                review(proof("do_not_contact"), original_prospect_id="third", canonical_domain="third.example"),
                review(proof("active_procurement", service_relevance="direct"),
                       original_prospect_id="fourth", canonical_domain="lookalike.example"),
                review(proof("active_procurement", service_relevance="direct"),
                       original_prospect_id="fifth", canonical_domain="fifth.example"),
            ]}), encoding="utf-8")

            records = [self.candidate("first"), self.candidate("second", "21-40"),
                       self.candidate("third", "21-40"), self.candidate("fourth", "21-40")]
            held_route = self.candidate("fifth")
            held_route.contact_url = "https://t.me/fifth_bot"
            records.append(held_route)
            reports = []
            with patch("prospect_os.purchase_motivation_shadow.utc_now", return_value=NOW):
                for index, observer in enumerate([None, PurchaseMotivationShadow(root / "private", manifest)]):
                    dedupe = CrossChannelDedupeEngine()
                    dedupe.mark_all_required_sources_loaded()
                    pipeline = Daily27Pipeline(root / str(index), dedupe, max_image_budget=0,
                                               purchase_motivation_shadow=observer)
                    reports.append(pipeline.run(copy.deepcopy(records), run_date=NOW.date().isoformat()))
            for report in reports:
                report.pop("generated_at_utc")
                for row in report["primary_slot_records"]:
                    row.pop("last_updated_utc")
            self.assertEqual(*reports)
            self.assertEqual([r["original_prospect_id"] for r in reports[1]["primary_slot_records"]],
                             ["first", "second"])
            self.assertTrue(all(not row["send_ready"] for row in reports[1]["primary_slot_records"]))
            payload = json.loads((root / "private" / f"purchase-motivation-{NOW.date()}.json").read_text())
            rows = {r["original_prospect_id"]: r for r in payload["rows"]}
            self.assertEqual((rows["second"]["daily27_rank"], rows["second"]["shadow_rank"]), (2, 1))
            self.assertEqual(rows["second"]["grade"], "A")
            self.assertEqual(rows["third"]["status"], "EXCLUDED")
            self.assertIsNone(rows["third"]["shadow_rank"])
            self.assertEqual(rows["fourth"]["review_identity_status"], "mismatch")
            self.assertEqual(rows["fourth"]["grade"], "UNKNOWN")
            self.assertEqual(rows["fifth"]["score"], 30)
            self.assertEqual(rows["fifth"]["daily27_stage"], "HOLD_INVALID_OR_MISSING_CHANNEL")
            self.assertIsNone(rows["fifth"]["shadow_rank"])

            partial = Daily27Pipeline(root / "partial", max_image_budget=0,
                                      purchase_motivation_shadow=PurchaseMotivationShadow(root / "held", manifest))
            with patch("prospect_os.purchase_motivation_shadow.utc_now", return_value=NOW):
                hold = partial.run(copy.deepcopy(records), run_date=NOW.date().isoformat())
            self.assertEqual(hold["primary_slot_records"], [])
            data = json.loads((root / "held" / f"purchase-motivation-{NOW.date()}.json").read_text())
            held = {row["original_prospect_id"]: row for row in data["rows"]}
            self.assertEqual(held["second"]["daily27_stage"], "HOLD_HISTORY")
            self.assertEqual(held["second"]["status"], "UNKNOWN")
            self.assertEqual(held["third"]["status"], "EXCLUDED")

    def test_observer_failure_does_not_interrupt_formal_run(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "occupied"
            path.write_text("not a directory")
            pipeline = Daily27Pipeline(Path(root) / "formal",
                                       purchase_motivation_shadow=PurchaseMotivationShadow(path))
            with self.assertLogs("prospect_os.daily27_pipeline", level="WARNING"):
                result = pipeline.run([])
            self.assertEqual(result["primary_slot_records"], [])


if __name__ == "__main__":
    unittest.main()
