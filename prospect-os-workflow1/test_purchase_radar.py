from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from prospect_os.cross_channel_dedupe import CrossChannelDedupeEngine, REQUIRED_HISTORY_KEYS
from prospect_os.purchase_motivation import VERSION, assess_purchase_motivation
from prospect_os.purchase_motivation_feedback import open_store, record_sales_events, save_snapshots
from prospect_os.purchase_motivation_shadow import PurchaseMotivationShadow
from prospect_os.purchase_radar import run_radar
from prospect_os.radar_experiment import prepare_study, study_results
from prospect_os.radar_history import CENTRAL_LEDGER, prepare_append, proposals, reconcile_readback
from prospect_os.radar_sources import BoundFetcher, Page, official_article, pinned_event, procurement

NOW = datetime.now(timezone.utc).replace(microsecond=0)
STAMP = (NOW - timedelta(minutes=5)).isoformat()
JOB = "https://www.ycombinator.com/companies/sample/jobs/sample"
PROFILE = "https://www.ycombinator.com/companies/sample"
FEED = "https://www.ycombinator.com/jobs/role/marketing"
DOMAIN = "sample.com"
DIGEST = "a" * 64


def page(url, html):
    return Page(url, html, sha256(html.encode()).hexdigest(), STAMP, "captures/test.html")


def proof(kind="acquisition_hiring", *, days=1, **fields):
    return {
        "kind": kind, "service_relevance": "adjacent", "source_url": JOB, "excerpt": "Customer acquisition",
        "occurred_at": (NOW - timedelta(days=days)).isoformat(), "verified_at": STAMP,
        "source_type": "employer_job_post", "evidence_grade": "A", "confidence": 0.9,
        "event_key": "request-33", "reviewed": True, "capture_sha256": DIGEST,
        "capture_path": "captures/fixture.html", **fields,
    }


def manifest(*signals):
    return {"original_prospect_id": "S-1", "canonical_domain": DOMAIN, "coverage": "complete",
            "coverage_policy": "purchase-radar-2.1", "reviewer": "test", "reviewed_at": STAMP,
            "identity_evidence": {"source_url": PROFILE, "verified_at": STAMP, "capture_sha256": DIGEST,
                                  "capture_path": "captures/fixture.html"},
            "sources_checked": [JOB, PROFILE], "signals": list(signals)}


class SourceTests(unittest.TestCase):
    def test_news_and_procurement_timestamps_from_original(self):
        post = {
            "@type": "BlogPosting", "publisher": {"name": "Sample", "url": "https://sample.com"},
            "datePublished": "2026-11-30",
        }
        article = page("https://sample.com/news/launch", '<script type="application/ld+json">'
                       + json.dumps(post) + "</script><p>Today we are launching the Sample service in Dubai.</p>")
        self.assertEqual(official_article(article)["kind"], "product_launch")

        tender = page("https://www.sell2wales.gov.wales/search/show/search_view.aspx?ID=TEST", """<div>
          <p>First published:</p><p>28 November 2026</p><p>Published by:</p><p>Sample</p>
          <p>Sample is seeking a marketing agency to deliver lead generation.</p>
          <p>Tender submission deadline</p><p>22 December 2026, 12:00PM</p>
          <p><a href="mailto:procurement@sample.com">Team</a></p></div>""")
        result = procurement(tender)
        self.assertEqual((result["occurred"], result["expires"]), ("2026-11-28", "2026-12-22T12:00:00+00:00"))

    def test_budget_check_and_pinning_rejects_non_source_quotes_and_ad_without_library(self):
        with TemporaryDirectory() as root:
            fetcher = BoundFetcher({"sample.com"}, Path(root), max_requests=1, max_seconds=1)
            self.assertEqual(fetcher.validate("https://sample.com/news/"), "https://sample.com/news/")
            for invalid in ("http://sample.com", "https://sample.com.bad.com", "https://sample.com:80",
                            "https://127.0.0.1", "https://sample.com@other.com"):
                with self.assertRaises(ValueError):
                    fetcher.validate(invalid)
        text = page("https://sample.com/news", "<p>Sample</p><p>28 November 2026</p><p>Our paid ads ran.</p>")
        pin = {"kind": "observed_paid_ad", "name": "Sample", "company_url": "https://sample.com",
               "excerpt": "Our paid ads ran.", "occurred": "2026-11-28", "date_anchor": "28 November 2026",
               "delivery_anchor": "ads ran"}
        self.assertIsNone(pinned_event(text, pin))
        pin.update(kind="market_expansion", excerpt="We are expanding into Canada")
        self.assertIsNone(pinned_event(text, pin))

    def test_two_lanes_share_stable_identity_and_history(self):
        data = {"@type": "JobPosting", "title": "Founding Growth Marketer", "datePosted": STAMP,
                "hiringOrganization": {"name": "Sample", "sameAs": "https://sample.com"},
                "description": "<p>Customer acquisition</p>"}
        original = page(JOB, '<script type="application/ld+json">' + json.dumps(data) + "</script>"
                        "<h1>Founding Growth Marketer</h1><p>Customer acquisition</p>")
        identity = page(PROFILE, '<h1>Sample</h1><a href="https://sample.com">Official website</a><p>SaaS</p>')
        feed = page(FEED, f'<a href="{JOB}">Growth Job</a>')
        config = {
            "hosts": ["ycombinator.com"], "feeds": [{"url": FEED, "limit": 2,
                                                      "path_pattern": r"/companies/[^/]+/jobs/[^/]+$"}],
            "companies": [{"original_prospect_id": "S-1", "company_name": "Sample", "canonical_domain": DOMAIN,
                           "official_url": "https://sample.com", "identity_url": PROFILE}],
        }
        with TemporaryDirectory() as root, patch.object(BoundFetcher, "get", side_effect={FEED: feed, JOB: original,
                                                                                            PROFILE: identity}.get):
            report = run_radar(config, Path(root), CrossChannelDedupeEngine())
            row, = report["rows"]
            self.assertEqual(row["original_prospect_id"], "S-1")
            self.assertEqual(row["lanes"], ["company_first", "signal_first"])
            self.assertEqual((row["status"], row["marketing_need"], row["geo_relevance"]),
                             ("SCORED", "OBSERVED", "UNKNOWN"))
            self.assertEqual(row["history_status"], "HOLD_HISTORY_INCOMPLETE")
            self.assertEqual(json.loads((Path(root) / "skill-handoff.json").read_text())["rows"], [])
            self.assertEqual(json.loads((Path(root) / "reviewed-signals.json").read_text())["schema"], VERSION)


class CoverageTests(unittest.TestCase):
    def test_missing_coverage_relevance_and_expired_are_independent(self):
        checked = assess_purchase_motivation(manifest(proof()), cutoff=NOW)
        self.assertEqual(checked["status"], "SCORED")
        stale = assess_purchase_motivation(manifest(proof(days=91)), cutoff=NOW)
        self.assertEqual((stale["status"], stale["evidence_freshness"]), ("UNKNOWN", "EXPIRED_ONLY"))
        irrelevant = assess_purchase_motivation(manifest(proof(service_relevance="unrelated")), cutoff=NOW)
        self.assertEqual((irrelevant["status"], irrelevant["evidence"][0]["disposition"]), ("UNKNOWN", "unrelated"))
        irrelevant = assess_purchase_motivation(manifest(proof(service_relevance=None)), cutoff=NOW)
        self.assertEqual(irrelevant["status"], "UNKNOWN")
        missing = manifest(proof())
        missing["identity_evidence"] = None
        self.assertEqual(assess_purchase_motivation(missing, cutoff=NOW)["status"], "UNKNOWN")

    def test_shadow_manifest_readback_requires_real_capture(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            path = root / "reviewed-signals.json"
            path.write_text(json.dumps({"schema": VERSION, "reviews": [manifest(proof())]}))
            shadow = PurchaseMotivationShadow(root, path)
            self.assertEqual(shadow.reviews["S-1"]["coverage"], "partial")
            self.assertFalse(shadow.reviews["S-1"]["signals"][0]["reviewed"])


def participant(pid, lane, **fields):
    return {"original_prospect_id": pid, "canonical_domain": pid + ".com", "identity_status": "VERIFIED",
            "history_status": "HISTORY_CLEAR", "history_coverage": dict.fromkeys(REQUIRED_HISTORY_KEYS, True),
            "geo_relevance": "RELATED",
            "vertical": "saas", "channel": "TG", "status": "SCORED", "score": 75, "grade": "A",
            "strong_signal_kinds": ["active_procurement"], "lanes": [lane], "research_seconds": 120,
            "research_money": {"amount": 5, "currency": "USD"}, **fields}


def clearance(row):
    return {key: row[key] for key in ("original_prospect_id", "canonical_domain", "vertical", "channel")} | {
        "stage": "SEND_READY", "gate_evidence_ref": "test:qa", "copy_review_ref": "test:copy", "copy_qa_score": 87,
        "copy_rubric_version": "v1", "offer_version": "v1", "channel_permission_ref": "test:permission",
        "quote_amount": 500, "quote_currency": "USD", "window_days": 10, "traditional_baseline_ref": "test:baseline",
        "precontact_snapshot_ref": "test:snapshot",
    }


class ExperimentTests(unittest.TestCase):
    def test_target_is_twenty_exact_pairs_with_matching_quality_and_prices(self):
        candidates = [participant(f"high{i}", "signal_first") for i in range(22)] + [
            participant(f"control{i}", "company_first") for i in range(22)
        ]
        reviews = [clearance(c) for c in candidates]
        reviews[0]["copy_qa_score"] = 99
        result = prepare_study({"rows": candidates}, {"clearances": reviews})
        self.assertEqual((len(result["pairs"]), result["shortfall_per_arm"]), (20, 0))
        self.assertNotIn("high0", {p["signal"]["original_prospect_id"] for p in result["pairs"]})
        self.assertEqual(len({p["pair_sha256"] for p in result["pairs"]}), 20)
        self.assertEqual(result["send_approvals"], [])

    def test_requires_matching_controls_and_approval_with_mature_actual_feedback(self):
        a, b = participant("high", "signal_first"), participant("baseline", "company_first")
        cards = {"rows": [a, b]}
        reviews = {"clearances": [clearance(a), {**clearance(b), "quote_amount": 700}]}
        self.assertEqual(prepare_study(cards, reviews)["pairs"], [])
        old = NOW - timedelta(days=15)
        with patch("prospect_os.radar_experiment.utc_now", return_value=old):
            plan = prepare_study(cards, {"clearances": [clearance(a), clearance(b)]})
        self.assertEqual(plan["shortfall_per_arm"], 19)
        pair, = plan["pairs"]
        plan["send_approvals"] = [{"pair_id": pair["pair_id"], "pair_sha256": pair["pair_sha256"],
                                  "approved_by": "test", "approval_ref": "ref",
                                  "signal_prospect_id": "high", "traditional_prospect_id": "baseline",
                                  "pilot_approved": True, "approved_at": (old + timedelta(hours=1)).isoformat()}]

        def event(pid, kind, offset, **extra):
            return {"event_id": f"{pid}:{kind}", "original_prospect_id": pid, "kind": kind,
                    "verified": True, "evidence_ref": "test", "occurred_at": (old + timedelta(days=offset)).isoformat(),
                    **extra}
        with TemporaryDirectory() as root, open_store(Path(root) / "test.sqlite") as db:
            record_sales_events(db, [
                event("high", "FIRST_CONTACT", 1, study_pair_sha256=pair["pair_sha256"],
                      study_copy_review_ref="test:copy", study_offer_version="v1"),
                event("baseline", "FIRST_CONTACT", 1, study_pair_sha256=pair["pair_sha256"],
                      study_copy_review_ref="test:copy", study_offer_version="v1"),
                event("high", "FREE_ASSESSMENT_ACCEPTED", 2), event("baseline", "SOLUTION_REQUESTED", 3),
                event("baseline", "PAID", 4, payment_verified=True, payment_ref="tx", invoice_id="inv",
                      amount=500, currency="USD"),
            ])
            outcome = study_results(db, plan, complete_through=NOW)
        self.assertEqual(outcome["observed_pairs"], 1)
        self.assertEqual(outcome["signal"]["events_by_prospect"]["paid"], 0)
        self.assertEqual(outcome["traditional"]["research_cost_per_opportunity"], {"amount": 5, "currency": "USD"})


class HistoryTests(unittest.TestCase):
    def test_no_sync_until_digest_approved_and_authoritative_readback_matches(self):
        row = {"original_prospect_id": "S-1", "canonical_domain": DOMAIN, "status": "EXCLUDED",
               "review_identity_status": "matched"}
        with TemporaryDirectory() as root, open_store(Path(root) / "test.sqlite") as conn:
            clock = datetime.now(timezone.utc)
            record_sales_events(conn, [{"event_id": "stop", "original_prospect_id": "S-1",
                                       "kind": "DO_NOT_CONTACT", "verified": True, "evidence_ref": "test:stop",
                                       "occurred_at": (clock - timedelta(days=1)).isoformat()}])
            good, = save_snapshots(conn, [row], captured_at=clock + timedelta(seconds=1))
            packet = proposals(conn, {"mode": "shadow", "rows": [good, {**good, "snapshot_id": "bogus"}]})
        proposal, = packet["proposals"]
        approval = {"approved_at": NOW.isoformat(), "approved_by": "reviewer", "approval_ref": "test:approval"}
        with self.assertRaises(ValueError):
            prepare_append(packet, {**approval, "row_sha256": ["wrong"]})
        out = prepare_append(packet, {**approval, "row_sha256": [proposal["row_sha256"]]})
        read = {"ledger": CENTRAL_LEDGER, "tab": "History", "read_ref": "test:actual-tab-export"}
        self.assertEqual(reconcile_readback(out, {**read, "rows": []})["status"], "SYNC_PENDING_OR_CONFLICT")
        self.assertEqual(reconcile_readback(out, {**read, "rows": out["rows"]})["status"], "SYNC_CONFIRMED")
        self.assertEqual(reconcile_readback(out, {**read, "rows": out["rows"] * 2})["status"],
                         "SYNC_PENDING_OR_CONFLICT")
