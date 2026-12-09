---
name: geo-outreach-copy
description: Generate and review short evidence-grounded first-contact WhatsApp and Telegram messages for GEO / buyer-search visibility prospects.
---

## Mandatory V4.2 entry (2026-12-08)
When invoked as the copy stage of 整理首联 Skill, or for a standalone first-contact draft, read `.agents/skills/multihub-organize-first-touch/SKILL.md` at the current revision (do not recursively invoke the entire workflow) and use its commercial-value and paired-message rules with Humanizer. The upstream research stage must supply verified business facts and mapped test evidence; this copy stage must not invent them. Existing recipient_check/PRELOCK, source, contact, history, human review and no-send rules remain stricter gates. Record policy_version and rule_commit in per-prospect QA; QA_HOLD on missing required checks.



## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

# geo-outreach-copy

For the user's 精做 workflow and automatic delivered-list deduplication, read
`references/precision-evidence.md`. This is the explicit user extension recorded
2026-10-24: produce real evidence images and their matching captions, research
the industry's actual buying criteria in depth, and persist every delivery as
provided history even if the next user message changes topic. Refinements keep
the original company IDs and never inflate new-client counts.

Use for first-contact WhatsApp/Telegram drafts only. Prospect OS stays at research → draft → human review; never send messages.

1. Read prospect-os-workflow1/system/outreach-message-policy.md, references/message-rules.md, .codex/skills/humanizer/SKILL.md, and prospect-os-workflow1/system/conversation-copy-policy.md. Apply Humanizer to both variants before a separate semantic review under COMMERCIAL_QA_20261209 for value-type copy; output the chosen message with an idiomatic Chinese translation separately.
2. Read only the supplied prospect record and cited evidence. Do not perform new research or add facts.
3. Determine channel, market language, Track A/B, and PRELOCK state. Apply the stricter PRELOCK_REVIEW gate whenever buyer-query and visibility proof are incomplete.
4. For outbound selection, check the selected route's recipient assessment first. For full-production private value copy, follow the dual-lane rules above; do not force recipient_check as the private copy intent. Customer-service/bot routes receive no recommended outreach draft. Unverified WhatsApp routes use recipient_check only, asking for the person responsible for marketing or new customers without a search-check pitch.
5. Draft two internal candidates appropriate to the permitted intent. For buyer_search, use observation-first and buyer-query-first. Keep the exact tested query in metadata only when evidence supports it. Use a transparent sender role without a name placeholder by default.
6. Review both against grounding, specificity, naturalness, compression, one CTA, friction, salesiness, jargon, and claim safety. Rewrite at most twice.
7. Output one best private value draft (full-production mode), separate permitted recommended outbound message or null, both internal candidates for debugging, and message_quality. Do not expose the two candidates as competing operator deliverables. For value-type copy, only score >=90 with all required hard gates PASS counts as COPY_QA_PASS. After at most two rewrites, unresolved lower scores or hard checks yield MESSAGE_REVIEW_REQUIRED. Other intents retain existing applicable review rules.

Do not conflate message_quality with buyer_priority_score. Never send.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.
