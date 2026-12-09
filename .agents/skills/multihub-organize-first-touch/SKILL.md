---
name: multihub-organize-first-touch
description: "整理首联 Skill: one end-to-end MultiHub GEO entry point for client lists, 精做, 整客, 整理Skill, 首联Skill, company research, real AI tests, V4.2 evidence cards, matching first-contact drafts, QA, chat delivery and Drive/CRM archive. Draft only; no automatic sending."
---

# MultiHub 整理首联 Skill | V4.2

Chinese invocation: 整理首联 Skill (also 整理首联, 整理Skill, 整客Skill, 首联Skill, 精做). This is the sole maintained end-to-end first-touch Skill. The previous multihub-first-touch-v42 and multihub-image-first-outreach entry points are compatibility aliases, not separate workflows.

Status: active trial rules, confirmed direction 2026-12-08; workflow_revision=DUAL_LANE_20261209 (user-approved 2026-12-09). Keep C-V4.2 card structure; individual quantitative variables remain subject to user approval. No quota, acquisition eligibility, contact authorization or follow-up changes.


## 2026-12-09 — dual-lane production / 双轨首联 (workflow_revision=DUAL_LANE_20261209)

The canonical 整理首联 Skill controls full-list/image-first internal production. The following distinction supersedes earlier drafting-mode wording ONLY for the private, operator-review material lane. It does not relax outreach, consent, PRELOCK, evidence, history, restricted-industry or no-send rules. Daily27 research-only/text-only scope is unchanged.

- `value_first_draft`: private, NOT FOR SENDING / 仅供内部审核. For each eligible identified company in a full production batch, prepare one best evidence-grounded commercial first-touch draft independently of unresolved recipient/route/history clearance. Explain MultiHub's service in plain language (help the recipient enterprise get discovered by relevant potential customers through AI recommendations; the enterprise is our customer, not the buyer), one specific verified buyer context, at most one scoped actual observation if valid and eligible for the hypothetical cleared-recipient scenario, and one easy question. Default 25–45 words/local equivalent; shorter if natural, existing hard caps apply. Never invent evidence or promise outcomes. If evidence is missing, use only verified facts and service description, mark evidence pending; do not present as completed image-first pair. Do not create outreach materials for known refusals/DNC, confirmed historical exclusions, prohibited or ineligible businesses; research-only remains research-only. Unknown history remains HOLD. No recipient gate is silently passed.
- `recipient_check_draft`: separate, optional only when the existing policy permits a suitable business route and recipient-check intent. Transparent service identity, one role-confirmation question, no buyer-search pitch or gap claim. Never use support/order/booking/bot-only routes. It is not the value-first draft, not a completed commercial pair, and not a send authorization.
- `recommended_first_message` (outbound selection): only the currently permitted route/PRELOCK-specific draft, or null when not authorized/unknown. Existing stricter rules apply to every actual outreach recommendation; a private value draft is never automatically selected, pasted to the platform, or represented as send-ready. Actual sending remains prohibited by this workflow.
- `message` in a new full-production review pair/chat block is the selected `value_first_draft` for private operator review, explicitly labelled NOT FOR SENDING when held. It must not be populated with recipient-check copy. Keep `recipient_check_draft`, `recommended_first_message`, `message_intent`, `message_quality`, `value_draft_status`, `contact_qa_status`, `history_dedupe_status`, `send_ready` separate. Do not overload a legacy outbound field with internal-only copy. Preserve old rows and IDs.
- Generate two internal variants for the permitted private value intent (observation-first and buyer-context-first), Humanizer and the applicable commercial copy QA scorecard, at most two rewrites, select one. A hard failure always holds; 90+ with no hard failure passes copy review, 80–89 rewrite and report review required if unresolved, below 80 hold. Route-related hard failures apply to outbound selection, not private copy quality; claim/evidence and all business eligibility checks still apply. Do not claim an attachment is present or ask to send an image already attached. Record attachment state separately. No boilerplate role question in a value draft.
- Run material production and contact/history/permission verification independently, joining by original ID at release. If blocked, record exact stage, evidence, next action and continue other companies; do not mark asset complete merely because research or role-check text exists. Count value drafts, real evidence images, matched review pairs, QA and SEND_READY separately. No automatic sending, no quota change, no image template change. 

## Entry, scope and execution order
Read this canonical file and applicable current policies before any run. A full client-list or image-first request locks scope/IDs and checks exclusions, then runs business research → actual AI tests → C-V4.2 card and private value-first copy → Humanizer → material QA in parallel with contact/history/permission verification. Join by original ID at release → pair/delivery validation → CRM/Drive archive and chat delivery. Unresolved contact does not block private material production; unresolved evidence does not become verified. For a copy-only or review-only request, execute only the relevant stages using verified supplied inputs, without unnecessary new tests or bulk discovery. Existing Daily27 research-only/text-only scope remains unchanged; do not impose image quotas on discovery candidates. Preserve user-provided batch size and channel scope. Read applicable current rules:
- `prospect-os-workflow1/system/daily-27-v4.md` and latest `prospect-os-workflow1/system/daily-27-policy.md` for Daily27 scope, including stricter current overrides;
- `prospect-os-workflow1/system/outreach-message-policy.md`, `.codex/skills/geo-outreach-copy/SKILL.md` and its `references/precision-evidence.md` for copy, recipient and evidence rules; these are subordinate stage references, not alternative entry points;
- `.codex/skills/humanizer/SKILL.md` and `prospect-os-workflow1/system/conversation-copy-policy.md` for copy review;
- `.agents/skills/facebook-geo-prospect/SKILL.md` for Facebook routes; current Drive SOP_MASTER, CRM, reconciliation and presented-client trackers.
Stricter contact, evidence and history gates win. Do not recursively invoke a legacy alias from this canonical Skill.

## A. Lock scope, IDs, history, and contact route

1. Locate the current original Google Sheet CRM / CONTACT_QA batch, current SOP, prior messages, Case Engine, RECONCILIATION_LEDGER, and per-channel history. Treat entity/company, parent, normalized domain, phone and TG identity as separate dedupe keys. Check **all available** history; explicitly label unresolved coverage.
2. Freeze an ordered batch of **original prospect IDs**. Prior presented/refined prospects retain their original ID; refining them does NOT count as new acquisition. Exclude previously declined, explicitly do-not-contact and historical duplicates from *new first-contact* delivery. Avoid reusing the same image for unrelated companies.
3. Record channel, verified exact URL, whether it reaches a business/decision maker, and recipient role. WA needs an actual official WA link, not a phone number alone. TG must be real person/business contact, never a channel, bot, invite, or group. FB Page ≠ personal/DM route.
4. Separate `CONTACT_QA_HOLD`, `ASSET_DRAFT_READY`, `SEND_READY`, `USER_CONFIRMED_SENT`. **Image completion NEVER grants SEND_READY.** Reject support/order/booking-only routes, unknown human ownership and opt-outs. No automated bulk sends.

## 0. Mandatory entry and version lock
Read this canonical file from the current repository revision before every run (not memory or older examples). Record policy_version=V4.2, workflow_revision=DUAL_LANE_20261209, template_version=C-V4.2, rule_commit (actual git revision), original prospect_id, channel and run date. If the file cannot be read or rules conflict, mark QA_HOLD and do not label an asset ready. Existing stricter contact/consent, verified-badge where applicable, route, history, PRELOCK, original capture and human review gates win. Do not change quotas, acquisition lanes or follow-up policy. For text-only drafts use the copy rules below and the permitted PRELOCK/recipient intent; do not fabricate a card.

## 1. Research the actual business before writing
- Lock original ID, canonical company/site and history. Research official service/product pages, case studies, credentials and buyer-facing materials; supplement with credible independent industry evidence when needed. Identify actual paid offerings, buyer roles, buying scenarios and genuine distinguishing advantages. A homepage alone is insufficient if detailed sources are available. No unsupported strengths, invented testimonials or vague praise.
- Select 2–3 concrete source-backed advantages where available; fewer is acceptable if that is all the evidence supports. For each store advantage_id, prospect_id, specific fact, source URL, exact supporting excerpt, checked_at, buyer role and relevant scenario. Choose one commercial opportunity directly related to a verified offering.
- Separate facts, inferences and proposed service goals. Never claim a firm has a service or advantage merely to complete a layout.

## 2. Test and map each advantage
Two distinct test families; never mix numerators/denominators:
A. Brand recognition: company-named prompts to test whether AI correctly identifies actual offerings/advantages. Avoid feeding the expected fact in the question.
B. Buyer recommendation: non-brand-leading buyer prompts asking for providers in the relevant scenario; record whether the target and named competitors are mentioned/recommended.
Record test ID, prospect ID, family, exact prompt, model/platform, date/time, session/search conditions, full raw answer, screenshot reference, source URLs where available and SHA-256 of original capture. Record which advantage it tests, outcome and exact answer excerpt.
Map every displayed advantage to its own applicable verified test records, not one unrelated result shared across all rows. Use distinct outcomes: correctly recognized, partially recognized, not mentioned in this sample, contradicted by verified source, not tested. A contradiction requires the official fact and the exact inconsistent answer; omission is not contradiction. If test unavailable, omit that finding or mark untested in internal research; never fill zero for untested or treat webpage research as an AI response.
Quantitative candidates (not fixed mandatory metrics): correct recognition count / valid recognition responses, mention count / valid responses, buyer recommendation count / valid non-brand buyer tests, or comparable competitor counts under the same conditions. Derive all numbers from actual recorded outcomes, retain denominator, test family and scope. Keyword frequency is optional and not equivalent to semantic correctness. Do not use fabricated scores, search volume, market share, lost clients or revenue. No numerical forecast without validated historical evidence; future target may be explicitly labelled as a target, not a promise, and is not mandatory.

## 3. Fixed C-V4.2 mobile card
Default portrait 1080×1350; plain readable mobile typography, high contrast, ample white space. Fixed hierarchy:
1. Attention headline: “Your next customer might be asking ChatGPT.” (or natural market-language equivalent). This is a possibility, not a claim of observed demand.
2. Prominent “Business opportunity worth exploring” box: one actual paid business + buyer context, customer name visible.
3. Main module: “Your strengths — what AI recognizes” with a direct row-by-row comparison of each verified business advantage and its actual test outcome. Prefer a compact count/denominator when meaningful; a short accurate label explains omitted, partial or contradictory recognition. If evidence is strong, emphasize the most commercially meaningful gap. No dashboard overload or forced competitor chart.
4. One concise business takeaway and low-pressure growth-oriented closing line. No detailed technical changes, FAQ, implementation steps, complex scores, pricing or promised uplift in the first-touch image.
5. Small model/date/sample scope and MultiHub attribution. Real answer excerpt optional on the main card; keep original captures and full evidence in backend. Never create a simulated AI UI/screenshot as proof.
Use English naturally for English-language recipients; Chinese only for user review/examples. All demo content must be visibly labelled and never sent as customer findings. No fake logos or registration symbols. Render from verified variables; do not let the image generator invent numbers/text or evidence. A fact-only draft is not an AI evidence image. Prefer fewer rows over unreadable type.

## 4. Paired first-contact copy

Read `references/commercial-copy-qa.md` before drafting and before QA. Its hard semantic gates and value-type scorecard are mandatory; do not substitute the legacy language-only scorecard.
Apply the existing geo-outreach-copy stage rules and conversation policy with Humanizer; do not recurse into the canonical entry. One selected private value-first draft per original ID, with separate recipient-check and outbound-selection fields as defined above. Transparent MultiHub service identity, real specific offering/buyer context, one verified finding if eligible, plain commercial value (being found by relevant potential buyers in AI recommendations), one low-friction question. Default 25–45 English words, existing channel hard cap applies. No GEO/schema jargon, generic praise, technical essay, false urgency, fixed ranking or income guarantee. If a card is attached, do not ask permission to send the same card; if not attached, never claim attached. Offer a clearly scoped free analysis only if it can actually be delivered, not just a screenshot or unsupported offer. Preserve recipient_check-only and PRELOCK_REVIEW restrictions for outbound selection; unknown contact or untested buyer search does not become SEND_READY. Do not substitute recipient-check text for the private value-first draft. Humanizer may change presentation but not verified claims, excerpts or numbers. Review language and provide Chinese translation separately where requested.

## 5. Mandatory per-customer QA and release gate
Create one internal record per original prospect ID, containing rule version and revision, company/domain, buyer scenario, selected advantage IDs, source/test IDs, test family, outcome counts and denominator, card path/hash, message and claim mappings, contact/history gate status, reviewer and review date. Every applicable check must be recorded PASS/FAIL/NOT_APPLICABLE with evidence or reason:
- latest rule read, original ID and dedupe verified;
- actual business and selected advantages backed by sources;
- every displayed result has matching actual test evidence; families separated, no untested zero;
- numerical claims recomputed from test records, no unsupported prediction;
- contradictions supported by both source and exact AI answer;
- C-V4.2 hierarchy and mobile legibility, one central opportunity, no technical overload;
- image/message/recipient belong to same company, no invented attachment;
- copy Humanizer reviewed, permitted intent, one CTA, length and commercial value; value-type copy additionally has a complete COMMERCIAL_QA_20261209 review, all applicable hard gates passed, score >=90, exact selected copy/translation and evidence mappings;
- all existing independent contact, evidence, history, and human approval gates checked.
Any failed or unknown required check is QA_HOLD; correct and re-review, not silently bypass. A completed image does not grant SEND_READY. Missing actual AI test may produce a clearly untested research/text draft under existing rules, never a formal V4.2 evidence card with invented results. Do not mark as sent without actual confirmation. For user-provided lists, apply the pairing, archive and chat delivery contract below; retain full QA and original evidence in the internal archive.
A PASS label is a recorded review, not an automatic verification of source truth. Existing pair/delivery validators still apply. Machine-enforced universal runtime and CI validation are separate implementation tasks; do not claim deployment merely because this Skill exists.

## B. Asset and pairing contract
Use one original prospect ID for each image, message and contact route; exactly one primary PNG and one selected matching first-contact draft for each image-first prospect. No shifted rows, generic image reuse or missing linkage.
- Original evidence grade ORIGINAL_CAPTURE: preserve actual webpage/AI session pixels and raw text with URL, capture time and SHA-256. Overlay annotations must not change the source. A labelled TEXT_EVIDENCE_CARD (source-backed illustration, not a site screenshot) is only a draft and does not satisfy the original-capture or V4.2 AI evidence gate. No simulated AI screenshots.
- Filename: `<batch_id>__<original_prospect_id>__<company_slug>__evidence.png`. Keep original capture, raw answer, source manifest, image hash and editing assets. Physical filename, original ID and Drive file ID must agree.
- Validate pairing against `.agents/skills/multihub-image-first-outreach/references/pair-output-contract.md` and `.agents/skills/multihub-image-first-outreach/references/qa-checklist.md`; older content/layout instructions yield to C-V4.2. Keep contact route and evidence release gates independent. For unresolved evidence, use the appropriate HOLD status.

## C. transactional link/writeback/dedupe verification

1. Upload image, evidence files and a `pairs.json` / `pairs.md` manifest to a clearly labelled folder inside existing MultiHub Personalized Evidence on Google Drive; do not create a separate untracked root mess.
2. Append (do not overwrite historic IDs) to the original sheet: `image_drive_url` (single click), `value_first_draft` (private review), `recipient_check_draft`, `recommended_first_message` (nullable, permitted outbound selection), `value_draft_status`, `first_message` (existing outbound meaning; never overwrite with a held value draft), `source_urls`, `image_filename`, `image_sha256`, `evidence_type`, `raw_screenshot_status`, `contact_route`, `recipient_role`, `review_status`, `sent_status`. Existing columns may be reused.
3. Read back actual cells + Drive image IDs; validate one-to-one by original ID, no stale old copy, every image link resolves to the intended company. If a verification fails, show explicit exception and HOLD.
4. Append run location, status and dedupe/limitations to `SOP_MASTER` and Gemini master index; mark the same previously presented entity in history once, never duplicate it as a new lead.
5. Keep send and reply flags unchanged until user-provided or authorized platform event proves them.

## D. human delivery — the actual requested experience

Present sequentially for each company, in the exact CRM order:

`Company [original_id] | state HOLD/READY | Image: [clickable PNG] | Value-first draft (private review; NOT FOR SENDING if held): <literal copyable text> | source link | contact route if VERIFIED | next missing gate`. Recipient-check and permitted outbound selection are separate, optional labelled fields, never the main review copy.

Use one block per company. **Never make people cross-reference row N in one list with image N+1 in another**. When many records, additionally deliver a downloadable plain-text or Markdown/CSV pairing pack and its Drive location. If all contacts HOLD, still provide the prepared artifacts, but warn that neither verified delivery route nor sending authorization has been established.

Conclude with audited totals: companies in scope, dedupe exclusions, image-pairs created, original screenshots retained, marketing recipients verified, SEND_READY, sent, replies. Unknown means UNKNOWN, not 0 or inferred.

## Per-run failure rules

- Missing evidence → `IMAGE_PENDING_SOURCE`, not invented.
- Only illustrative text card → `TEXT_EVIDENCE_CARD_HOLD`, never portray as actual page capture.
- Missing valid business/human route → `CONTACT_QA_HOLD`; caption is a draft, NOT executable.
- Historical duplicate/refusal → `HISTORY_LOCK` and exclude from new first-contact.
- Link/file/message one-to-one mismatch → `PAIRING_QA_FAIL`, do not present as complete.
- Never automatically send or log a response without actual confirmation; never assert that an AI test ran or that payment is compatible without actual evidence.


## Mandatory chat-native delivery gate (2026-11-05)

When the user requests "整理首联Skill", "整理Skill", "发给我", "按整理Skill交付", or a prospect batch, the **primary deliverable is the chat message itself**. PDF, ZIP, Markdown, CSV and Drive are supplementary archives, NEVER substitutes. Do not claim complete delivery when only an archive was uploaded.

For each original ID in order, render ONE complete company block in the chat:
1. Company name, immutable original ID, channel, source-grounded specific fact, checked date and evidence grade.
2. **The actual company-specific evidence image displayed inline in the chat**, not merely a text link, filename, sandbox URL, or a link to a ZIP/PDF. Use a supported image display component with a verified reachable image asset; never put a sandbox path into an HTTPS link component or assume a Drive viewer URL is a directly renderable image. If inline display cannot be achieved, say IMAGE_INLINE_UNVERIFIED and do not claim CHAT_DELIVERED.
3. Clickable channel deep link immediately adjacent to the image (official wa.me / api.whatsapp.com for WA, exact verified t.me person for TG, verified individual Messenger link for FB; a Facebook Page is labelled PAGE_ONLY and cannot be presented as a personal DM).
4. Plain, copyable, company-specific private value-first draft (default 25–45 words, <=60 or existing market-specific cap), explicitly NOT FOR SENDING if held, truthful about whether the image is actually attached to a future outgoing message. Do not state it was attached merely because it is displayed in ChatGPT.
5. Sources, contact/consent, historical dedupe and evidence/AI-test status, HOLD reason or SEND_READY (independent of chat presentation).

**Preflight and final acceptance:** lock expected IDs and counts; verify image identity + full SHA256; verify link shape and read-back source; check actual inline rendering and clickability in the target client when technically possible. A syntactically valid URL is NOT proof the user can open it. If client-side visual/click verification is unavailable, report that limitation explicitly; do not assert tested mobile rendering. Never invent a direct image URL or fake a screenshot. If a company lacks a renderable image, show its truthful missing-image state in the same company block, count it as incomplete, and continue with the others.

Stage separation: RESEARCH_READY -> ASSET_READY -> CHAT_DELIVERED only after the complete in-chat block is emitted and display is verifiable; otherwise CHAT_DELIVERY_UNVERIFIED. SEND_READY is a separate outreach permission/evidence gate, never implied by CHAT_DELIVERED. User must not be asked to cross-reference image #N in one list with contact #N elsewhere. Preserve user-specified scope (e.g. WA12/FB10/TG1), not an unrelated daily quota.

Run `.agents/skills/multihub-image-first-outreach/scripts/validate_pairs.py` for asset pairing, and `.agents/skills/multihub-image-first-outreach/scripts/validate_chat_delivery.py` for the delivery manifest (legacy support directory retained). If these scripts cannot run, report the limitation and do not claim machine validation. Both must pass their respective *machine-verifiable* checks. Human/client render checks are separate and must never be claimed by script alone. End with counts: expected, chat blocks emitted, images inline verified/unverified, clickable routes verified/unverified, HOLD, SEND_READY, and exact failures.

## 6. Change control
Only user-approved updates change core card hierarchy or outreach principles. Metrics remain selectable from actual evidence until the user finalizes them. Keep old assets/history intact. Do not change other acquisition or follow-up rules. Test first-touch outcomes on comparable eligible prospects and distinguish replies, meaningful interest, quotes and payments; no automatic sending.


## 2026-12-09 — commercial copy QA / 商业价值语义验收

Mandatory for `value_first_draft` and any permitted value-type first-touch copy: read `.agents/skills/multihub-organize-first-touch/references/commercial-copy-qa.md` (copy_qa_version=COMMERCIAL_QA_20261209). It is the canonical semantic hard-gate, scorecard and example reference. MultiHub serves the recipient enterprise: help it become discoverable to relevant prospective customers in AI recommendations, not provide procurement advice or tool selection to buyers. Reject reversed or ambiguous service positioning regardless of score. Apply a separate semantic review after Humanizer to both candidates; keep the review evidence and only deliver the selected passing draft as copy-QA passed. A missing review or unresolved failure is HOLD, not a completed value pair. A new 100-point commercial scorecard replaces the previous scorecard ONLY for value-type first touch; recipient_check and PRELOCK permission-only outbound retain existing intent restrictions and prior applicable scoring. No change to C-V4.2, evidence or release requirements, quotas, follow-up, history or no-send gates.
