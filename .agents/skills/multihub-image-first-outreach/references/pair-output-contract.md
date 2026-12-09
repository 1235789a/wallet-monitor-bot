# Required one-to-one pairing contract

All rows are joined by **original_prospect_id**, never row number, company nickname, or index. Export `pairs.json` (array) and `pairs.md` (human copy).


## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

## Required fields
- `original_prospect_id`: immutable canonical history/CRM identifier.
- `company`, `website`, `channel`, `route_url`, `route_verified`, `recipient_role_verified`.
- `image_file_name`, `image_drive_url`, `image_sha256`, `image_evidence_type` (`ORIGINAL_CAPTURE` or `TEXT_EVIDENCE_CARD`), `raw_screenshot_url` (nullable), `raw_screenshot_sha256` (nullable).
- `source_urls` nonempty array, `checked_at`, `observation`, `inference` (nullable), `buyer_question`, `message`, `cta`.
- `history_dedupe_status`, `contact_qa_status`, `image_qa_status`, `send_ready` boolean, `sent_at` nullable, `reply_at` nullable.

For new dual-lane full-production pairs additionally record `workflow_revision`, `value_first_draft`, `recipient_check_draft` (nullable), `recommended_first_message` (nullable), `value_draft_status`, `message_quality`, `message_intent`, `attachment_state`, and `internal_review_only`. `message` equals the private value draft; `send_ready` cannot be true for an internal-only record. Existing historical manifests retain their original meaning. A missing or held value draft cannot count as a complete value pair. 

## Invariants
1. Exactly one output row for each scoped, non-excluded original ID.
2. All `image_drive_url` values point to matching, distinct finished PNGs. No markdown-only 'image' and no shared image file across companies.
3. Image-specific factual claim, the linked sourced observation, and message must align without unsupported inference.
4. `image_sha256` must equal actual generated image bytes. Full SHA-256, not truncated. Never claim raw screen capture when none exists.
5. For honest attached-image language, message and photo are packaged **together** for manual sending. If the sender will not actually attach the image, substitute a no-attachment variant; do not falsely imply it is attached.
6. `send_ready` true requires: dedupe clear; current verified business recipient and valid channel; source and raw-evidence gate passed; image matches; allowed industry/channel; manual review. `TEXT_EVIDENCE_CARD` cannot meet the raw original-capture requirement from v3 alone.
7. `sent_at` remains null until actual externally confirmed send. `reply_at` remains null until received and proven.
8. Sources and dates are captured at research time; do not manufacture 'today checked' based on file write time.
9. WhatsApp phone may have separate correct number; save clickable actual `wa.me` only when verified. A TG `t.me` address may be a bot/channel; validate exact entity.
10. Every user-facing result groups Company, Image link, Message and QA state in the same block. Image and message must never require index matching.

## Minimal local deterministic QA
- Parse manifest; verify all IDs unique.
- Confirm all linked assets have appropriate company identity and SHA-256.
- Reject null/invalid Drive image URLs, message-free items, stock placeholders, mismatched source and image.
- Review unsupported claims and policy manually; code alone cannot prove sourcing, recipient identity or permission.

## Historical record
Each deliverable marks `presented_at` once per canonical ID. Presented is not contacted, replied, opted out, or sold. Old delivered batches cannot be passed off as newly discovered.

## Chat delivery manifest extension (2026-11-05)

Keep the existing `pairs.json` contract. Separately emit `chat_delivery.json` as an array, one row per original ID, with:
`original_prospect_id`, `company`, `channel`, `route_url`, `image_drive_url`, `inline_image_ref`, `inline_image_render_verified` (boolean), `route_click_verified` (boolean), `message`, `chat_block_emitted` (boolean), `chat_delivery_status` (`CHAT_DELIVERED` or `CHAT_DELIVERY_UNVERIFIED`), `hold_reasons` (array), `send_ready` (boolean).
The `inline_image_ref` is the actual image source used in the chat, not a local filename or a ZIP/PDF viewer. Set verification booleans true ONLY after an actual applicable check; absent capability => false. Delivery status is not an outreach permission status.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.

For new value-copy review pairs, record `copy_qa_version` and `commercial_copy_qa` (candidate review or stable archived reference, selected candidate and score); do not count a held or unreviewed value draft as a complete pair. All existing contact/release constraints remain.
