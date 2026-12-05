# MultiHub conversation copy — Humanizer v4.0

Mandatory for new and previously prepared case captions, WA/TG/FB and X first
touches, public comments, replies, followups and quote conversations. This
extends existing evidence, route, deduplication and no-send gates; it does
not replace them.

Read the complete vendored `.codex/skills/humanizer/SKILL.md` before drafting.
Upstream: https://github.com/blader/humanizer, v4.0 pinned at
a48c60c2a3f7a0f6ecc8f9b8d2b1ef71c7927155 (MIT license included).

## How to write

- Start from the customer's actual post, service, or last message. One concrete
  reason to care, in their vocabulary. No fake friendliness, generic praise,
  report introductions, GEO jargon, or repeating the same pitch to everyone.
- First touch: identify MultiHub honestly; one easy next step. Unknown recipient:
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
