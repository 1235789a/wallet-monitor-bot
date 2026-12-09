# Precision first-contact evidence packs

These explicit user instructions, recorded 2026-10-24, extend normal drafting.

## Automatic allocation memory

After delivering any list, persist its normalized company/domain/parent/chat
identities as provided. A next-batch request or topic change must not reissue
the previous list. Reconcile the live tracker before another allocation.
Provided, contacted, replied and opted-out are separate facts. Refinement uses
the original ID and does not increase unique-company totals.

Check the WA/TG tracker, Facebook presented registry and central History links
in `.agents/memory/prospecting-preferences.md`. Preserve source-specific status
conflicts; imported bulk `REPLIED` labels are not verified response events.
Report the exact sources and ranges checked, not an unsupported global dedupe.

## 精做 trigger

When the user requests 精做, create the evidence images and matching first copy
without requesting another confirmation to research or make the images. Freeze
the user-requested refinement cohort separately from the formal 30-company
Sample Lock. Do not silently replace a weak finding with an invented one.

For every company, understand and record:

- actual product/service and ideal paying buyer;
- purchase journey, decision-maker role, comparison criteria and commercial
  terms (including integration, logistics, scope or procurement as relevant);
- at least two primary-source product/commercial/proof signals;
- a concrete buyer question and one verified issue in the inspected material;
- the likely business consequence, explicitly an inference, and a specific
  improvement that the sender can honestly offer;
- current route ownership/purpose evidence and actual outreach status.

Do not reduce the research to a logo, sector, location or generic need for leads.
Share sector context where useful, but each company's finding must be its own.

## Evidence-image contract

Deliver a mobile-legible PNG with an honest headline, the real captured page or
clearly labelled source excerpt, a short factual annotation, the buyer question,
one scoped implication/proposal, source URL and capture date. Preserve the raw
screenshot/HTML, text, SHA-256 and capture conditions. Cosmetic callouts must not
alter page content. Do not use generative images to simulate factual evidence.

The image is meant to expose a verifiable issue quickly and earn a relevant
conversation. It must not manufacture fear, missing features, losses or urgency.
If the page is already clear, do not invent a problem merely to fill the quota.

Use explicit evidence kinds:

- `onsite_observation`: a fact about the inspected page/viewport; no inference
  about the whole site, backend or search visibility.
- `search_sample`: an actually executed query; record platform, time, language,
  location when available, result count and limited scope. Absence from a
  bounded sample is not an overall ranking or visibility diagnosis.
- `ai_answer_test`: an actual platform session with prompt and answer evidence.
  Search snippets or ordinary web results are not an AI-answer test.

Keep observed facts, interpretation and proposal visually distinct. A proposal
is not evidence that a feature is absent. No unsupported competitor comparison,
traffic/revenue estimate or claim that the company loses customers.


## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

## Image and message together

The first-contact pack must include the finished image and a matching concise
caption, the attachment filename, the exact public business route, company
research card and source manifest. Use the recipient's working language and no
sender-name placeholder. One real detail, one clear point, one low-friction CTA.
Do not ask whether to prepare evidence that the user already requested.

For an unconfirmed marketing recipient, the permitted outbound caption (not the private value-first draft) may reference a scoped,
already observed onsite fact and ask whether this is the appropriate business
recipient. It may not claim a tested buyer-search/AI gap, jump to a meeting or
promise an outcome. Support-only, bot-only, order and booking-only routes remain
ineligible. Full search/competitive claims retain their original evidence gates.

`PRECISION_EVIDENCE` is an attachment-preparation workflow, not a handwritten
PRELOCK_PASS or a replacement for the formal quotas. Preserve actual gate
outcomes, untested human replies and permission boundaries.

## Delivery and sending

Save finished PNGs, raw evidence, the source-backed report and first-copy table
to Google Drive. Link refinements to original IDs. Keep received contact status
unchanged. A drafting skill prepares attachments and captions; an explicit user
request with a connected sender is required for the separate sending workflow.
Record sent only after success; unavailable sender connections must be stated.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.
