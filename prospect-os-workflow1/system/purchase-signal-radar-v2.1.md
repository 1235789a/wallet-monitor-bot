# Purchase Signal Radar V2.1

Radar takes event links from public collections and Company-first identities from
the existing research pool. Exact normalized domains converge on one record. Both
lanes require named identity evidence and use Daily27's `CrossChannelDedupeEngine`,
including the current private portable index. Site mismatch, ambiguity, partial
history and duplicate identities keep their hold states. A newly discovered
identity carries a stable research ID until reconciled with the existing entity.
The Radar CLI is independent of production and the Buyer-Intent Sprint Sample Lock.

## Run the researcher

```sh
python prospect-os-workflow1/radar_cli.py research \
  --config /private/radar-input.json \
  --history-index /private/current-history-index.json \
  --output-dir /private/radar
```

A minimal config uses the default bounded feed list and approves its exact hosts.

```json
{
  "hosts": ["www.ycombinator.com", "www.find-tender.service.gov.uk"],
  "max_requests": 45,
  "max_seconds": 90,
  "companies": [],
  "event_pins": []
}
```

`feeds` can replace the defaults. Each entry has a collection `url`, a
`path_pattern` matching full relative paths, and a maximum `limit`. A research
run attempts each permitted URL once, captures up to 2 MB per page, and limits
elapsed time and the number of requests. Configured source hosts are an explicit
operator allowlist. Redirects stay on the same host. Dynamic portals, documents
in unsupported formats, captcha pages, dead links, withheld data and unknown
publication dates stay unverified. Keep source captures and reports in private
storage. The CLI never logs in, contacts a candidate, or records outreach state.

| Public source | Supported evidence |
|---|---|
| [YC public marketing jobs](https://www.ycombinator.com/jobs/role/marketing) | Follow listing links, corroborate rendered title/description against employer JobPosting, check original posting date and employer's company profile. |
| [Find a Tender](https://www.find-tender.service.gov.uk/) and [Sell2Wales](https://www.sell2wales.gov.wales/) | Follow exact procurement notices. The automated reader requires named authority, acquisition-related scope, original publication date and precise submission deadline. Confirm the company domain independently. |
| Official news, changelog or founder blog | A configured collection can lead to structured Article pages. Use organization publisher, attributable excerpts and original publication dates for expansion, launch, founder acquisition difficulties and acquisition-vendor announcements. |
| Employer-controlled job board or [Wellfound](https://wellfound.com/) exact job | Structured owner, title, date and rendered responsibilities can substantiate current acquisition hiring. Salary stays outside marketing spend. |
| [Google Ads Transparency Center](https://adstransparency.google.com/) and [Meta Ad Library](https://www.facebook.com/ads/library/) | An exact public ad pin needs verified advertiser identity, dated delivery and verbatim evidence. JavaScript, login or inaccessible ad details fall back to UNKNOWN. Ads and case stories supply no budget estimate. |

Use scopes including Dubai company formation and free zones, Web3 smart-contract
audit providers, custom AI software services, SaaS and marketing agencies.
`VERTICAL_HINTS` carries targeted terms with English, Russian or Arabic phrases
where suitable. The existing multilingual intent dictionary is reused. Examples
include business-setup lead generation, auditor growth, AI consulting pipeline,
founding growth and agency new business. Keep an unidentified vertical UNKNOWN.
A provider's services alone indicate what it sells. They supply no purchase
evidence and never override the existing agency/partner or ICP gates.

A Company-first row takes `original_prospect_id`, `company_name`,
`canonical_domain`, `official_url`, `discovery_source_url` and optionally
`identity_url`, `vertical`, `channel` and existing Daily27 candidate facts.
Use real stable IDs. An optional `commercial_model_excerpt` is accepted only
when it appears on the checked official identity page with visible pricing.
An event pin has `url`, `name`, `company_url`, optionally `identity_url`,
`kind`, `excerpt`, `occurred`, and the exact visible `date_anchor`.
Procurement requires `expires` and a matching `deadline_anchor`. Ad pins also
require a visible `delivery_anchor` on the exact transparency platform page.
Reuse `event_key` across reports of the same event. The verifier opens and checks
the originals. These fields are search inputs and can be rejected.

`reviewed-signals.json` uses the V2.0 manifest schema. Pass it to the existing
opt-in Daily27 observer with `--purchase-motivation-manifest` and
`--purchase-motivation-shadow-dir`. Keep the sibling `captures/` folder in the
same location. Radar coverage now requires traceable identity proof and a
current relevant acquisition or growth event. Shadow ingestion rechecks capture
location and SHA-256. Unrelated evidence earns no purchase points. An expired-only
assessment is UNKNOWN with `EXPIRED_ONLY`, including on old-input re-evaluation.
The scoring weights and first-contact gates still use their existing definitions.

`research-report.json` includes separate marketing need, GEO relevance and
urgency, the reasons for need, ability to pay, timing and GEO fit, measured
research duration, bytes and request count. A GEO buyer query is an untested
hypothesis until there is a real retained model session. `skill-handoff.json`
supplies a single vetted public fact and its raw capture to the first-contact
and precision evidence skills after history clearance. Follow existing source
capture, Humanizer, contact permission, copy and human-review requirements.

## Controlled 20 + 20 commercial study

```sh
python prospect-os-workflow1/radar_cli.py prepare-study \
  --research /private/radar/research-report.json --reviews /private/clearances.json \
  --output /private/experiment-plan.json
```

The study puts qualified A/S Radar candidates with strong signals and explicit
or related GEO evidence against Company-first controls selected by the existing
baseline. Both need an actual prior formal gate clearance and pre-contact
snapshot reference. The private clearance export contains a `clearances` array
with original ID, canonical domain, vertical, channel, stage, gate evidence,
channel permission, copy review and rubric references, copy-QA score,
offer version, quote amount and currency, and observation window in days.
Supply the baseline evidence reference for controls. Pair by exact vertical,
channel, offer, price/currency, rubric, five-point copy quality band, and
window. Twenty comparable pairs are the target. Shortfalls stay visible.

Every pair has a digest covering both dossiers and the matched conditions.
Append explicit operator approvals to the plan's `send_approvals` with
`pair_id`, `pair_sha256`, `approved_by`, `approval_ref`, `approved_at`,
`signal_prospect_id` and `traditional_prospect_id`. Any intentionally smaller
pilot needs `pilot_approved: true`. Record actual operator-authorized delivery
through the existing channel and manual workflow. In feedback, add
`study_pair_sha256`, `study_copy_review_ref` and `study_offer_version` to the
real verified FIRST_CONTACT event. Record the actual `quote_amount` and
`quote_currency` on every verified QUOTE_SENT. A missing or changed quote
term withholds that pair. Add `research_cost_ref` and `research_money`
(`amount`, `currency`) to a clearance when the operator can substantiate cost.

```sh
python prospect-os-workflow1/radar_cli.py results --plan /private/experiment-plan.json \
  --db /private/motivation/purchase-motivation.sqlite3 \
  --events-complete-through 2027-01-15T00:00:00Z --output /private/results.json
```

Only matured pairs with attributable manual sends in both arms within 24 hours
contribute to rates. Count meaningful reply, solution request, verified quote
sent and actual paid separately. Cost per effective opportunity uses explicit
solution/price requests, negotiation, quotes or payments as its denominator,
with measured research seconds and same-currency costs from the private
research record. Missing cost inputs and empty denominators stay unknown.
These are observed descriptive outcomes, with no purchase probability.

## Refusal and DNC

Generate `dnc-proposals` from an immutable shadow report and its private sales
database. It verifies snapshot identity and requires a verified refusal/DNC
event or a scored direct first-party stop tied to that ID. Proposals use a
stable idempotency key and exact row digest. They never create a presented or
sent record.

`prepare-dnc-append` requires a current explicit approval file with
`approved_by`, `approved_at`, `approval_ref`, and the exact `row_sha256` list
from the proposal file. It creates an append packet for the existing private
central `History` tab. The authorized ledger operator checks the stable key
and existing IDs before appending with the sanctioned history process. Retain
the file outside Git and exclude personal-message excerpts from the ledger row.
The verified status must be included in the next normal portable history
export. The existing deduper treats the central history row as an exclusion.

`verify-dnc-readback` confirms an observed exact single row per key from the
named authoritative tab. Supply the ledger URL, tab, readback reference and
actual rows. Missing, duplicate or inconsistent rows stay pending. The CLI
does not write to Drive. The live trial contains no eligible DNC sync, so the
workflow has been exercised with local fixtures.
