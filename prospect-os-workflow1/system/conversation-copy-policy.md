# MultiHub conversation copy — Humanizer v4.0

Mandatory for new and previously prepared case captions, WA/TG/FB and X first
touches, public comments, replies, followups and quote conversations. This
extends existing evidence, route, deduplication and no-send gates; it does
not replace them.

Read the complete vendored `.codex/skills/humanizer/SKILL.md` before drafting.
Upstream: https://github.com/blader/humanizer, v4.0 pinned at
a48c60c2a3f7a0f6ecc8f9b8d2b1ef71c7927155 (MIT license included).


## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

## How to write

- Start from the customer's actual post, service, or last message. One concrete
  reason to care, in their vocabulary. No fake friendliness, generic praise,
  report introductions, GEO jargon, or repeating the same pitch to everyone.
- First touch: identify MultiHub honestly; one easy next step. For permitted outbound selection, unknown recipient:
  ask who owns new-customer enquiries, without pitching a search check.
- Permission received (e.g. "Please share"): deliver the promised case or
  verified piece of evidence. Do not greet from scratch, repeat the pitch, or
  ask to send it again. If the image or live test is not ready, say that plainly.
- Sample delivered: explain one relevant verified finding, connect it to an
  actual buyer decision, then stop or ask one specific question if useful.
- No reply: only follow up if there is new relevant information. Respect opt-outs.
- X comments: reply to the actual post; no generic compliments or DM bait.
- Quote requested: use the approved product, pricing and scope; no invented
  terms, outcomes or urgency. Do not jump to price before the customer is ready.

## Quality gates

Use Humanizer's read/rewrite pass, then check sources and actual stage again.
Use the runtime `outreach_humanizer.py` functions to lint drafts and stage-specific
claims. A clear lint is not a semantic Humanizer pass. Human review is still
required before sending. Rework at most twice before holding a draft for review.
Zero questions is often right in a warm reply; first touch keeps one CTA.
Do not call onsite facts a live AI test, invent rankings or imply a screenshot
was sent. Never expose private chats or case records in public output.
Return only the best prospect-facing draft, with a separate idiomatic Chinese
translation for the operator (never append it to the outbound text).
No auto-sending, posting, or changes to the current acquisition quota.

## 2026-12-05 — second-touch value delivery and first-order conversion

Second touch must answer the customer's actual last message and show an immediately useful outcome. If the customer says yes or asks to share, send the promised material (only after manual approval); never pitch again or ask permission again. The customer's existing wording and level of understanding drive the response. If they reply "?", apologize briefly if needed and explain in one plain sentence: help potential customers discover their specific business when asking AI for a provider; no GEO jargon, no technical checklist, no lengthy explanation.

Customer-facing case package: one readable mobile evidence image or concise 1–2 page PDF, as appropriate, with one actual buyer question, authentic scoped AI result (or clearly labeled source-only observation), one concrete implication, and one usable modification for an exact page/service (e.g., copy-ready FAQ or service paragraph based on verified facts). Explain why it helps a real buyer make a decision; distinguish proposed benefit from measured outcome. No HTML attachments, generic audits, unsupported lost-customer claims, fabricated competitors, guaranteed rankings, invented test data or hiding useful findings behind a payment demand. Preserve raw sources, full answers, dates and evidence privately; do not disclose sensitive third-party data.

Message: two or three short natural sentences, normally 20–45 words in the customer's language, one useful takeaway and at most one next step. A sample (only after real evidence and matching draft exist): "I found a question people could ask when looking for [service]. Your page doesn't clearly answer [verified question], so I drafted a short answer you can use. I've attached it here." Never send placeholders. If the person asks how it works, explain the actual implementation and fixed-query retest in plain language. If they ask price or clearly want implementation, offer an approved bounded pilot with explicit deliverables, timeline, price, lawful payment method, and acceptance criteria. Do not pressure an uninterested recipient; respect refusals/DNC and follow-up permission.

Before approval, reviewer checks: understandable within 5 seconds, directly relevant to current business need, one real customer-usable artifact, evidence is genuine, no unverified payment promises, and message matches last reply. Track delivery, meaningful reply, commercial discussion, quote, verified payment separately; never count a free audit as paid. Existing warm followups preserve original IDs. No automatic messaging.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.
