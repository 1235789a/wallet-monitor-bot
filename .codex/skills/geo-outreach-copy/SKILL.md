---
name: geo-outreach-copy
description: Generate and review short evidence-grounded first-contact WhatsApp and Telegram messages for GEO / buyer-search visibility prospects.
---

# geo-outreach-copy

For the user's 精做 workflow and automatic delivered-list deduplication, read
`references/precision-evidence.md`. This is the explicit user extension recorded
2026-10-24: produce real evidence images and their matching captions, research
the industry's actual buying criteria in depth, and persist every delivery as
provided history even if the next user message changes topic. Refinements keep
the original company IDs and never inflate new-client counts.

Use for first-contact WhatsApp/Telegram drafts only. Prospect OS stays at research → draft → human review; never send messages.

1. Read prospect-os-workflow1/system/outreach-message-policy.md, references/message-rules.md, .codex/skills/humanizer/SKILL.md, and prospect-os-workflow1/system/conversation-copy-policy.md. Apply Humanizer to both variants before semantic review; output the chosen message with an idiomatic Chinese translation separately.
   If a Purchase Signal Radar handoff exists for the exact original prospect ID,
   use its dated, captured public fact as an optional source only after the existing
   identity and contact checks. Keep buyer-query hypotheses as explicitly proposed
   tests. A procurement, launch or hiring fact supplies no claim about GEO budget,
   willingness to buy, missing recommendations or permission to contact.
2. Read only the supplied prospect record and cited evidence. Do not perform new research or add facts.
3. Determine channel, market language, Track A/B, and PRELOCK state. Apply the stricter PRELOCK_REVIEW gate whenever buyer-query and visibility proof are incomplete.
4. Check the selected route's recipient assessment first. Customer-service/bot routes receive no recommended outreach draft. Unverified WhatsApp routes use recipient_check only, asking for the person responsible for marketing or new customers without a search-check pitch.
5. Draft two internal candidates appropriate to the permitted intent. For buyer_search, use observation-first and buyer-query-first. Keep the exact tested query in metadata only when evidence supports it. Use a transparent sender role without a name placeholder by default.
6. Review both against grounding, specificity, naturalness, compression, one CTA, friction, salesiness, jargon, and claim safety. Rewrite at most twice.
7. Output one recommended message, both candidates for debugging, and message_quality. If hard checks remain or the final score is below 80, output MESSAGE_REVIEW_REQUIRED.

Do not conflate message_quality with buyer_priority_score. Never send.
