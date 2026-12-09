# Message rules

Follow prospect-os-workflow1/system/outreach-message-policy.md; these details guide drafting and the semantic review.

## Evidence contract

Use only facts present in the prospect record. Every prospect-specific factual sentence must include a matching factual_claims item with claim_type, evidence_ids, source URL, checked timestamp, and evidence status. Do not turn inferred or unknown into observed. Use a transparent service-role intro without a sender-name placeholder by default; retain [Your Name] only when the user requests it.


## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

## Modes (outbound selection; private value production follows dual-lane rules above)

### PRELOCK_REVIEW

First assess the selected route. Customer-service, after-sales, order/booking and demo-bot routes must not produce a recommended outreach message. Unknown or sales-only WhatsApp routes use message_intent=recipient_check: ask only whether this is the right number to reach the owner/person responsible for marketing or new customers. Do not also pitch a search check. Once business-recipient and human-reachability evidence exist, message_intent=buyer_search earns permission for one real buyer-search check. It may state one verified company fact and connect it to a relevant purchase/search scenario. buyer_query_used is null and visibility_evidence_used is false. It must not mention a discovered competitor gap, claim that a search was checked, imply lost leads, or imply an existing GEO problem.

### EVIDENCE_PASS

Use only if prelock_status is PRELOCK_PASS, the buyer query is marked tested, and the record has sourced competitor/visibility evidence. State one precise observation that the evidence actually supports; offer to send the exact query or comparison. Never exaggerate or imply causation.

## Draft construction

1. Short greeting/transparent intro.
2. One specific verified business fact.
3. A plain-language bridge to the buyer's buying scenario.
4. One low-friction question. REVIEW asks permission to run one check; PASS asks whether to send the observed query/comparison.

Adapt for the reader:

- Track A: services and high-intent provider searches; avoid declaring SEO is bad.
- Track B: nearby purchase, delivery, product/category queries; plain everyday language.
- WhatsApp: direct and conversational.
- Telegram: concise and technically literate when appropriate; no forced slang.
- Brazil/Portugal: native Portuguese phrasing; Spanish markets: natural Spanish; international Web3/SaaS: English unless record evidence points elsewhere.

## Reviewer scorecard (0–100) — legacy recipient-check / permission-only intents

For value-type first touch use the commercial scorecard in `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` instead. Do not combine or average the two scorecards.

Score grounding (25), specificity (15), naturalness (15), compression (10), single CTA (10), low friction (10), low salesiness (5), plain language/no jargon (5), and claim safety (5). The score is advisory only: any hard violation fails regardless of score.

Hard fail: unsupported claim; unverified/fabricated competitor or query; REVIEW claims a gap; >1 CTA; missing transparent sender role; pretending to be a customer; pretending a search was tested; unusable/service-only route; search pitch before the business recipient is identified. Generic company-name-only personalization is a rewrite.

Default to one short question, 20–60 words (Portuguese/Spanish up to 65), no more than 2–3 short paragraphs. Avoid generic “I am analyzing/researching…” language, “organic discovery”, “visibility optimization opportunity”, GEO/SEO exposition, ungrounded praise, fear, meeting asks, PDFs, and price pitches.

Try at most two rewrites after the initial draft. If hard failures remain or score is below 80, return MESSAGE_REVIEW_REQUIRED; never label the draft ready.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.
