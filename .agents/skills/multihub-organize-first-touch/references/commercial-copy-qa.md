# Commercial copy QA | COMMERCIAL_QA_20261209
User-approved supplement to 整理首联 Skill V4.2 / DUAL_LANE_20261209. Applies to private value drafts and authorized value-type first touch, not recipient-check or permission-only PRELOCK messages. Do not treat an internal draft as authorized outreach.

## 1. Business meaning (mandatory)
MultiHub's prospective paying customer is the recipient business. Its service is to help that business be discovered by relevant potential customers through AI recommendations. This is a proposed service objective, not proof of uplift, ranking, demand, revenue, or actual lead generation. A buyer scenario personalizes the offer; the buyer is not our service client. Use natural local-market language. The recipient should understand within about five seconds what MultiHub does, why it relates to their business, and why replying might be worthwhile. Do not force a single exact slogan or keyword, or claim a fixed position in ChatGPT.

## 2. Hard semantic gates (PASS/FAIL/UNKNOWN, with quoted text and reason)
- SERVICE_DIRECTION: recipient enterprise is the beneficiary; no procurement concierge, tool-selection assistance, or ambiguity about whom we serve.
- OFFER_CLARITY: explain the commercial benefit of discovery by relevant potential customers through AI recommendations; an audit, report, result, or competitor list alone is not the offer.
- EVIDENCE_SAFETY: all specific facts and observations map to verified sources/test IDs; maintain actual scope and denominators when relevant; no invented gap, claim of real customer demand, lost buyers, guarantees, or false attachment.
- INTENT_AND_CTA: one natural low-friction question appropriate to a value-type draft, not a role-confirmation question; no extra asks, meeting, quotation or pressure. It must be meaningful in context. Do not request to show an image already attached. Asking to see a genuinely distinct query/comparison can be acceptable if useful, available and permitted; it is not automatically wrong, but cannot replace the commercial offer.
- SPECIFICITY: real relevant offering/buyer context, not interchangeable company-name-only copy; no forced gap in positive or inconclusive results.
- PACK_ALIGNMENT: copy and available card use consistent evidence. Image proves; copy earns a reply. Do not recite the entire card. If evidence or card is absent, mark pending; only source-backed private text may be produced, never a completed image pair.
- Existing hard rules for identity, eligibility, claim safety, length, attachment and permitted outbound intent remain. Unknown required checks cannot pass. Contact/permission uncertainty holds release without blocking eligible private copy; known DNC/exclusions remain excluded.

## 3. Value-type scorecard, 100 points
Score independently after hard checks (do not compensate for hard failure):
| Dimension | Max | Full-credit criterion |
|---|---:|---|
| Commercial value | 25 | Correct enterprise beneficiary; clear relevant AI recommendation/acquisition opportunity and reason to respond |
| Evidence grounding | 20 | Specific claims traceable, scoped, no overstatement |
| Personalization | 15 | Specific real buyer/service context, relevant to recipient |
| Naturalness | 15 | Idiomatic local language, conversational, low sales pressure, plain vocabulary |
| Compression | 10 | Default 25–45 words/local equivalent, shorter when natural; no duplication or unnecessary exposition; existing hard caps |
| Reply invitation | 10 | One easy, relevant, non-mechanical CTA; appropriate to attachment state |
| Claim safety | 5 | Honest identity, no guarantees, invented facts or implied unsupported outcomes |

90–100 with every applicable hard check PASS = COPY_QA_PASS (not SEND_READY). 80–89: rewrite at least once; unresolved after permitted rewrites = MESSAGE_REVIEW_REQUIRED. Below 80 or any hard fail: reject and rewrite, at most two rewrite rounds; unresolved = MESSAGE_REVIEW_REQUIRED / QA_HOLD. Missing or unknown required semantic review = QA_HOLD. No invented scores. Do not lower threshold for quotas.

## 4. Independent review procedure
1. Draft observation-first and buyer-context-first from verified research. Apply Humanizer to both; preserve facts.
2. Review both in a separate semantic pass, using the final exact text, its intended stage, card/attachment state, actual evidence, and the reader's language. Identify beneficiary and offer in the reviewer’s own words before scoring. Review both local-language text and Chinese translation; translation must not hide reversed positioning or inflate findings. Separate reviewer pass from generation; if a distinct agent/human is unavailable, record that the same agent performed a second pass, do not claim a separate reviewer or human approval.
3. Record per candidate: copy_qa_version, exact text, candidate_id, reviewer/role, time, seven dimension scores, sum, hard_checks (name/status/text excerpt/reason/evidence IDs where applicable), review method, rewrite round, decision. Record selected candidate and rationale, exact selected text and Chinese translation; keep review logs in QA archive, only deliver one best draft to operator. If neither passes, keep HOLD and report reason; do not quietly replace it with recipient_check.
4. Keep copy-QA, image-QA, contact/history, chat delivery and SEND_READY independent. Re-review after changes to selected text or evidence. A numeric score, code lint, or self-reported Humanizer invocation alone does not prove semantic QA. No actual sending.

## 5. Illustrative contrast cases (synthetic phrases, not tested findings or ready-to-send templates)
- FAIL: "We help software buyers find tools through ChatGPT recommendations." Beneficiary is buyers. PASS for direction only: "We help software companies get discovered by potential customers through ChatGPT recommendations."
- FAIL: "We help overseas founders find setup firms." PASS for direction only: "We help company setup firms reach founders looking for recommendations on ChatGPT."
- FAIL: Russian "Мы помогаем покупателям находить подходящие продукты через ChatGPT." PASS for direction only: "Мы помогаем компаниям быть заметнее в рекомендациях ChatGPT, когда потенциальные клиенты ищут такие услуги."
- FAIL: "Want to see who ChatGPT recommended?" as the entire value proposition; it is a report teaser, not a service offer. A scoped test observation plus a clear enterprise benefit and natural reply invitation may pass; judge whole message.
- REWRITE: entire prompt, all competitor names, several metrics and a redundant question when a card already supplies them. Keep one relevant observation if it adds value. Do not ask to see the already attached image.
- FAIL: "You're losing customers every day" or "We'll get you into the top three" without valid support; do not infer losses or promise outcomes.
- Positive result: acknowledge genuine recommendation; explore relevant additional buyer scenarios without manufacturing a gap. Missing evidence: omit test claim and mark evidence pending.
- CTA examples for meaning only (not mandatory templates): interest in exploring this buyer channel, relevance of the specific customer segment, or a genuinely useful distinct follow-up. No copy-paste closing mandate.

## 6. Integration contract
For all new value-copy review rows record `copy_qa_version=COMMERCIAL_QA_20261209`, `commercial_copy_qa` (candidate-level review record or stable archived QA reference, with selected candidate and score), `value_draft_status` and `message_quality`. A review-only row can be retained while held; it cannot count as a passed commercial draft/pair until required QA is complete. Legacy rows must be re-reviewed when resumed before being counted as new-version passed copy; do not discard valid original evidence or rewrite already passing copy unnecessarily. No change to send permissions. Runtime implementation must validate review structure separately from semantic judgment; until implemented/tested, report this as policy-level enforcement only.
