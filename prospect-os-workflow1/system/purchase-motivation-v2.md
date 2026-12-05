# Purchase Motivation V2.0

## Daily27 shadow mode

`workflow1_daily27.py` delegates to `scripts/run_daily27_pipeline.py`, which loads
independent-source RAW records, the private history index and the activity
manifests. `Daily27Pipeline` runs history, ICP, independent source/site, channel
and activity checks. The observer uses the full qualified pools and the exact
existing Daily27 order per channel. It runs before image rendering and
first-contact QA. The official seat selection, backfill, reports, evidence
checks and contact approvals still use the existing inputs.

`workflow1_daily.py --mode buyer-intent` invokes the separate Buyer-Intent Sprint.
Its `buyer_rating.py` pre-lock rating, Sample Lock and `buyer_intent.py`
assessment and sales history retain their existing contracts. `intent_signals.py`
continues to handle behavioral and external events in its existing lane.
Purchase Motivation consumes a separate reviewed, pre-contact evidence manifest.

The operating sequence is independent source discovery → official identity,
history and ICP checks → bounded purchase-signal review → shadow priority →
lightweight genuine AI test → deeper research on valuable candidates →
first-contact review → verified sales feedback. During shadow operation, the
established production order drives the test and evidence queues. Researchers
can inspect the comparison output independently. The observer performs zero
web, ad, AI-model or messaging calls. The existing delivery process controls
evidence capture, test access, contact permission, human approval and compliance.

```sh
python prospect-os-workflow1/workflow1_daily27.py \
  --downloads-dir /private/raw \
  --history-index /private/current-history-index.json \
  --output-dir /private/daily27-output \
  --purchase-motivation-shadow-dir /private/motivation \
  --purchase-motivation-manifest /private/reviewed-signals.json
```

The observer is opt-in via `--purchase-motivation-shadow-dir`. A run without a
manifest can track coverage with `UNKNOWN` rows. Reviews match the exact stable
`original_prospect_id` and canonical domain. A held or excluded formal record
has no shadow priority. A channel/activity hold can retain a shadow score once
history, ICP and independent source/site have cleared. Verified refusal/DNC
takes precedence in shadow, even on a held record. Record newly observed contact stops through the existing
authoritative history workflow as well as the private feedback ledger.

Keep the SQLite store and dated JSON rankings in private storage. The JSON
includes actual legacy channel rank, calculated shadow rank, evidence and
local scoring/SQLite time. Only scored eligible records have shadow ranks.
Ties keep legacy order. Unavailable/malformed shadow I/O is reported to stderr
or the application log, and Daily27 continues. The normal output report does
not embed the private shadow artifact.

## Rules and evidence review

| Dimension | Maximum | Evidence examples |
|---|---:|---|
| Explicit acquisition need | 30 | Current procurement 30, explicit founder acquisition problem 24, acquisition hiring 16 |
| Marketing investment and budget | 25 | Documented budget 25, documented spend 22, verified ad placement 15, growth hiring investment 12 |
| Recent commercial trigger | 20 | New market opening 20, product launch 15 |
| Commercial value after purchase | 15 | Documented customer/deal value 15, documented paid commercial model 8 |
| Willingness to buy external services | 10 | External marketing purchase 10, relevant commercial partnership request 6 |

For each dimension use its highest eligible weighted item. Grade A is direct
primary evidence and carries 100% of the rule's points. Grade B is attributed
evidence, 80%. Grade C is limited attributable evidence, 50%. Multiply by the
reviewed confidence, 0.5–1.0, and use Python integer rounding. Use a shared
`event_key` for all sources and classifications of one underlying event.
The observer also collapses shared source/occurrence, identical dated excerpts,
and same-kind same-day reports conservatively. Each grouped event fills at most
one evidence slot. Include coverage and the exact reason if a date or attribution
could not be verified.

Strong evidence requires a counted, directly relevant, grade-A item with
confidence ≥0.8. Eligible kinds are active procurement, a direct founder or
first-party statement of an actual acquisition problem, an explicitly
documented marketing budget, or verified external marketing purchase.
Source types are constrained for each kind. Require scope and commercial
relevance to the target. An open requisition for an employee, a launch, press
pickup count, ad activity, payment rail or public engagement can never make
itself strong.

Cap positive points at 59 when no eligible strong signal is counted. Then
deduct verified incumbent supplier (up to 18), lack of acquisition budget
(up to 25) and in-house only (up to 15), once per kind. The score is floored at
0. S is 80–100, A is 60–79, B is 40–59 and C is 0–39. A documented bounded review
can return C/0. Missing, stale, partial or entirely invalid research is
`UNKNOWN` without a score. Verified refusal/DNC is `EXCLUDED` without a score.

Record direct ad placement, a paid campaign with observable delivery, or
ad-library evidence under `observed_paid_ad`. Document an exact amount and
currency from a primary source for `documented_marketing_budget` or
`documented_marketing_spend`. Procurement estimates and hiring salary can
remain source annotations. Generic activity and crypto payment support can
be included as zero-point evidence. ICP, reply willingness, GEO opportunity
and payment feasibility are separate context fields with `UNKNOWN` defaults.
Reply behavior and sales events belong in the private feedback ledger, outside
the pre-contact scoring dimensions.

Research at bounded cost. Start with an advertiser platform or primary
announcement, employer posting, founder statement, exact procurement notice,
and relevant pricing or verified customer evidence. Record direct-source
excerpts and timestamps. Use announcement dates, job posting metadata and
tender deadlines where present. For a directly observable current state such
as a live pricing page or an active ad-library placement, use its actual
observation time and label the date basis. A case-study publication date
cannot date the underlying campaign. The default lifetimes are 45 days for an
ad, 60 for procurement/hiring/launch, 90 for expansion/marketing spend/budget
and 180 for commercial economics. Respect an earlier confirmed expiry.
Refusal/DNC has no automatic expiration. Review coverage has a 30-day maximum
age. The dictionary provides English/Russian research hints for B2B AI/software,
Web3 and independent retail. Its phrase matches have no direct scoring effect.

### Review manifest

```json
{
  "schema": "purchase-motivation-2.0",
  "reviews": [
    {
      "original_prospect_id": "DAILY-EXAMPLE-001",
      "canonical_domain": "company.example",
      "coverage": "complete",
      "reviewer": "operator reference",
      "reviewed_at": "2026-12-05T00:00:00Z",
      "sources_checked": ["https://company.example/procurement/17"],
      "context": {
        "icp_match": "UNKNOWN",
        "reply_willingness": "UNKNOWN",
        "geo_opportunity": "UNKNOWN",
        "payment_feasibility": "UNKNOWN"
      },
      "signals": [
        {
          "kind": "active_procurement",
          "event_key": "company-rfp-17",
          "reviewed": true,
          "source_url": "https://company.example/procurement/17",
          "original_source_url": "https://company.example/procurement/17",
          "excerpt": "Seeking proposals for a customer acquisition agency.",
          "occurred_at": "2026-12-01",
          "verified_at": "2026-12-05T00:00:00Z",
          "expires_at": "2026-12-22T12:00:00Z",
          "source_type": "official",
          "evidence_grade": "A",
          "confidence": 1.0,
          "service_relevance": "direct"
        }
      ]
    }
  ]
}
```

This is a synthetic input-format example. A date-only occurrence is interpreted
at UTC midnight. Use a timezone-bearing deadline whenever its exact time is
available. The stored evidence carries its effective lifetime and counted,
duplicate, expired, invalid or context-only disposition.

## Outcome feedback and attribution

Use `purchase_motivation_cli.py` to ingest an array of verified events with
`event_id`, `original_prospect_id`, `kind`, timezone-bearing `occurred_at`,
`evidence_ref`, and `verified: true`. Import only audited sales records already
confirmed by the channel, operator, CRM, billing system or wallet settlement
record. Use an evidence reference granting the operator appropriate access.

- `FIRST_CONTACT` records confirmed sending. `MEANINGFUL_REPLY`,
  `FREE_ASSESSMENT_ACCEPTED`, `SOLUTION_REQUESTED`, `PRICE_REQUESTED`,
  `SALES_CONVERSATION`, `NEGOTIATION` and `QUOTE_SENT` are distinct events.
- `PAID` requires `payment_verified: true`, an attributed `invoice_id`, a unique
  actual `payment_ref`, positive `amount` and `currency`. A free assessment,
  an invoice, a payment link or a supported currency does not establish payment.
- `REFUSED` and `LOST` require `reason`. `DO_NOT_CONTACT` records a verified stop
  independent of the sales stage.

```sh
python prospect-os-workflow1/purchase_motivation_cli.py \
  --db /private/motivation/purchase-motivation.sqlite3 \
  record-events --input /private/verified-sales-events.json
python prospect-os-workflow1/purchase_motivation_cli.py \
  --db /private/motivation/purchase-motivation.sqlite3 \
  report --cohort-since 2026-12-05T00:00:00Z \
  --events-complete-through 2027-01-15T00:00:00Z --window-days 30
```

Predictions and sales events are stored in separate tables. Snapshots are
append-only and preserve the actual first capture for exact retries. The
denominator is one first eligible prediction per ID in the specified cohort.
Historical replays, predictions captured at or after any earlier actual sales
event, immature observation windows, and outcomes with missing first-contact
proof are withheld. An operator must verify full event coverage through the
report cutoff. The default horizon is 30 days after prediction capture. Report
business conversations, meaningful replies, quotes and verified payments per
100 qualified candidates, including uncontacted candidates, and separately
among verified first contacts. Signal groups can overlap. Descriptive rates
require at least 20 in the corresponding denominator. This version produces
no purchase probabilities or inferred conversion.

## Implementation verification

The evidence review was a read-only pilot using public launch archives,
employer listings, official product sites and public procurement. The private
artifact holds row-level sources and old/new scoring output. The pilot is
outside both Daily27 and the formal Buyer-Intent Sample Lock. The old numeric
baseline uses the existing `buyer_intent.qualify()` with only supported public
inputs, because the Daily27 comparator needs validated contact/channel data.
The observer records operational Daily27 comparisons when channel evidence
and authoritative history coverage are available.

The December 5, 2026 run reviewed 24 candidate identities and four controls.
Twenty-one candidates and three controls received a score. Four rows remained
`UNKNOWN`. Four of the 21 comparable candidates changed rank, including ties.
An open procurement control moved from 20 to 30 points, while a closed one
went from 20 to 0. The paid-ad coverage control documented real historical
campaigns and a supplier, with insufficient dates for an active score.
The review pinned 58 URLs. A local pass through both scorers for all 28 rows
took about 2 ms (single-run measurement, exclusive of source review and
formatting). No paid API or live-model tests were run.

Local verification passed 171 Workflow 1 tests and 53 script tests. The
shadow tests cover scoring, duplicate events, expiry, refusal, missing evidence,
payment vs. free assessment, temporal attribution and Daily27 output parity.

The pilot did not have current complete authoritative history and recipient
verification or observed sales outcomes. Conversion impact, strong-signal
prevalence in representative Daily27 cohorts, reviewer agreement, and
calibration across markets and verticals remain open. A later controlled
rollout can evaluate these against mature cohorts without changing this
shadow-only implementation.
