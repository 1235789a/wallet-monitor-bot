# ACTIVE Daily27 v4.0 notice — 2026-11-07

**2026-11-22 WA override:** Gemini handles WA research only; [WA website preflight](wa-website-preflight.md) is mandatory before deep research. WA commercial activity uses a 60-day window; same-day last-seen is optional. No change to FB/TG freshness, quotas, history, buyer fit, or outreach permission.

The current WA15 + TG2 + FB10 **daily lead research** flow now uses [daily-27-v4.md](daily-27-v4.md) as its operational delta, together with the authoritative [Google Drive SOP](https://docs.google.com/document/d/10wKi_feQ37vOS4JTf8kx0MxJ73h5nTu5ETpGFckfjTk/edit). The original 2026-10-29 evidence authenticity rules and later hold/handoff safeguards remain binding. In this Daily27 flow only: 24 core B2B seats become up to 5 A (prioritized deep AI test) and 19 B (low-cost text-first), while the three regulated WA seats remain research-only. B does not require a preliminary PNG or fake model test. Distinguish contact permission, web evidence, AI proof, ASSET_READY, SEND_READY, actual SENT/REPLIED and PAID. Never pad quotas or score past a company-domain mismatch. The independent 30-company Buyer-Intent Sprint policy is a separate workflow; do not override it with Daily27 quotas.

---

# MultiHub Growth Engine — current daily 27 specification (confirmed 2026-10-31)

Source of truth: user's Google Drive 2026-10-29 evidence-image v2.0 (with 10-31 addendum), not the old daily 12+2 or 12+3 pilot. URL: https://docs.google.com/document/d/1AUn5Oopy7-VzAIt9oPxloZ2prJlQrzfkuS6JKtZCoGU/edit

DAILY 27 PRIMARY
- WhatsApp: 15 (WA-1/2/3 each 5). Core B2B 12 + regulated retail experiment 3.
- Telegram: 2 (TG-1/2 each 1). Core B2B.
- Facebook: 10 (two accounts, each 5). Core B2B. Up to 10 FB reserves beyond primary 27.
- No repeated company across any lanes or days.
- Core: small Web3, AI, SaaS, IT/tech services, 2-20 workers preferred, max 50; independent/non-chain, documented last-30-days activity, founder/business buyer reachable, credible purchasing reason for external GEO.
- Daily retail experiment for 14 days: 1 independent specialty wine shop, 1 independent vape shop, 1 independent adult-goods shop. These 3 occupy WA slots, NOT additional 3. Compare verified company yield, actual interest, human replies and paid conversion, never assume novelty equals demand. Local operation, geography and platform restrictions must be checked.

REGULATED RETAIL SAFETY
- Default RESEARCH_ONLY: research public business details and legal/platform contact suitability. Do not auto-send, draft product advertising, facilitate restricted product promotion or evade platform restrictions.
- A retail lead may become SEND_READY only after documented legality/appropriate human-reviewed non-promotional B2B contact in the actual market, valid recipient and all standard gates. Otherwise preserve research record and HOLD reasons, never falsely fill READY.

THREE DISTINCT STAGES
1. ICP_PASS: real independent identified company, proper public independent discovery source, real buyer scenario and external GEO purchase relevance, recent activity (30 days), permitted scale, Drive history checked, no prior presentation/opt-out. Screenshot failure must not reset an already verified ICP_PASS.
2. ASSET_READY: genuine webpage/source capture and exact citation, raw screenshot/HTML or text and hashes, natural mobile evidence PNG, customer ID and source manifest; exactly one verified source-backed matching first message and accessible Drive references. AI recommendation claim only after genuine full original AI test.
3. SEND_READY: ICP_PASS + ASSET_READY + suitable verified human business contact route, channel-specific validation, compliant human review including legal/platform checks for regulated retail, dedupe recheck and human-approved copy. This is ready for user review and manual sending, not a sent event. Actual SENT/REPLIED/PAID need separately observed records.

DRIVE HISTORY AND WRITEBACK — mandatory on every run
- Former 103: https://docs.google.com/spreadsheets/d/1kVYPo9b6z_TAaTLtKtTiSEKE-zapkNTd4kBU6HtCl7k/edit
- Former 112 master and v3 QA / DAILY_LOG: https://docs.google.com/spreadsheets/d/1zxgVIDyUJIAWWPgV0RFNOWW96IR6fXW0Fn045U6xDlk/edit
- Central History / Reconciliation: https://docs.google.com/spreadsheets/d/1gMiJr8TODAvJxweoXb7Y6hoJPTvP7NVX0BUo-knnwmk/edit
- FB presented registry: https://docs.google.com/spreadsheets/d/1dZxd1gsbcxQiea9sNrdmLDkbZDvInXtn9zaXH3-EKZg/edit
- All intervening independent presented/sent batch logs and known case history; original dedupe memory: https://drive.google.com/file/d/1UKnT5_SAQLPjsPKCaGXNmTUHRX5Xt-Da/view
- Match legal company, normalized domain/redirect, parent/sub-brand and owner, WA international number, TG/FB accounts. A partial/ambiguous match is HOLD. A presented client is already used even when never sent. Reworks preserve original ID; an imported REPLIED field without message evidence is not a verified reply.
- Before each run and before delivery, read original history. After delivering a new company card, write an append-only independent batch presented record to Drive and read it back to verify actual saved IDs/URLs. Never overwrite historic lists. Save staged outcomes and HOLD reasons separately.

OUTREACH (SAVED REVISION WINS)
- Use 2026-10-29 evidence-image v2.0, Work execution notes and the existing image-first + geo-outreach-copy skills.
- No AI voice, no empty website-content editing question. Transparent MultiHub identity; real company-specific public fact; clearly explain AI supplier-recommendation visibility opportunity; one easy-answer question, 25-45 words/local equivalent. Attach a real source-backed company evidence graphic only when actually attached.
- Unverified recipient => only role/permission check through a suitable allowed route. Never invent a ChatGPT/Gemini/Perplexity test, competitor rank, loss, outcome or sender identity. Only draft, never automatic outreach.

REPORT DAILY: target 27 and observed DISCOVERED, ICP_PASS, ASSET_READY, SEND_READY, HOLD + reason per WA/TG/FB and retail vertical; separate actual user-confirmed sent / replies / invoices / paid. Validator is structural; a PASS label, URL or hash string alone is no proof that a researcher saw evidence. QA must check real links and source contents.

MIGRATION: draft PR #9's original 12 WA + 2 TG validator is superseded here; do not execute old and new validators simultaneously. Older 30-company sampling is not the daily quota.
## Two-stage execution — Chat research first, Work assets second (2026-10-31)

Stage 1 Chat (scheduled daily 06:00 Asia/Shanghai): discover prospects via independent structured sources, verify current company pages and buying scenario, deduplicate against the Drive master and all actually presented batches, verify true business contact route where possible, and prepare company-specific source-grounded first-contact drafts. Use TinyFish Search/Fetch for public web/JS-rendered page research when available; its metered interactive browser may be used only for a *specific* site needing clicks/navigation, not bulk crawling 27 companies. This scheduled Chat task may not have an interactive browser; never claim otherwise without execution.

Stage 1 creates a separate date+batch_id Drive research batch and a WORK_HANDOFF checklist keyed to the **immutable original_prospect_id**. Every item carries the company and official/independent source, channel/account slot, segment/retail vertical, 30-day activity proof, buyer question, business purchase fit, contact source/recipient evidence, history sources checked, ICP_PASS/HOLD outcome and natural draft. Append actually presented identities to a separate presented-history file and read it back. A screenshot outage cannot reset independently verified ICP_PASS.

Stage 2 runs **only when separately started in ChatGPT Work** (not automatically switched from the scheduled Chat task). Load the latest WORK_HANDOFF from Drive and preserve all original IDs. Capture actual source screenshot and raw page text/HTML, perform recorded original AI answer tests only if available and authorized, prepare 1080x1350 genuine evidence PNG and one matching draft, upload original evidence, hashes and manifests, read back Drive links/IDs; then complete correct channel-specific verified human recipient, policy and regulated-retail compliance gates. Only mark ASSET_READY or SEND_READY where *all* relevant evidence exists. Three regulated retail tests remain RESEARCH_ONLY until a legitimate B2B contact route and documented human compliance review pass.

Both phases report discovered, ICP_PASS, ASSET_READY, SEND_READY, HOLD and reasons by WA/TG/FB plus wine/vape/adult tests. Distinguish presented, user-confirmed sent, real replied and paid. No bulk sending, invented model results or invented file links. The Drive 2026-10-29 v2.0 standard with 10-31 addenda is the active authority.


## 2026-11-22 FB activity / history override
Use [fb-activity-verification.md](fb-activity-verification.md) for the personal activity source; FB, LinkedIn, X and Instagram personal commercial posts qualify after exact identity/date/capture verification. Company activity and independently verified FB personal DM contact remain separate required gates. Different-platform activity does not prove FB reachability. No change to the 30-day window, grade weights, ICP or quotas. History must be fail-closed: incomplete authoritative source coverage is HOLD_HISTORY, even on no match. Use the private portable Drive history index, current deltas, actual readback and stable entity IDs. Do not commit client records to this public repo. Repair existing candidates before new discovery.

## 2026-12-05 user override — VERIFIED BADGE ONLY (mandatory Daily27 gate)

The user explicitly prioritizes observed reply behavior and now requires native platform verification, not merely a score bonus. This latest rule supersedes conflicting selection instructions for WhatsApp, Telegram and Facebook Daily27 lanes; X and the independent Buyer-Intent Sprint are separate workflows and are unchanged.

- Discover and verify badge-bearing accounts first. Only a currently observed, platform-native official verification checkmark on the actual intended business contact account, matched to the company/recipient, may pass `VERIFIED_BADGE_PASS`. A paid Meta Verified checkmark qualifies if genuinely observed on that account. A website link, business account label, emoji, Premium star, self-claimed badge, verified unrelated social account, or verified broadcast channel/bot instead of the intended human contact does not qualify. Telegram Premium and official/third-party verification must be recorded separately; only genuine platform-native verification meeting the exact-account requirement passes.
- Before expensive research, capture the actual account identifier, channel, badge type, exact source/account locator, UTC check time, reviewer, identity match, original screenshot and SHA256; verify visually in a permitted official interface. A screenshot/hash or claimed PASS alone is not proof. Recheck within 72 hours before final presentation and again before manual contact if stale. No access circumvention, status probing, enumeration or message to test a badge.
- States: `VERIFIED_BADGE_PASS`, `NO_VERIFIED_BADGE_OBSERVED`, `HOLD_BADGE_UNKNOWN`. Missing/inaccessible/ambiguous evidence stays HOLD, never inferred absent or present. Non-PASS cannot enter formal daily client selection, reserves, deep AI tests, ASSET_READY/SEND_READY or first-contact packs under this rule. Retain raw/internal research and historical identities without deleting records; do not count HOLD as delivered qualified clients.
- Keep base ICP, independent discovery, activity, private history coverage/dedupe, verified human recipient, contact permission, regulated research-only and manual approval requirements independent. A blue badge is not proof of reply willingness, purchase intent, opt-in or payment. Purchase motivation ranks badge-qualified candidates; never compensate for missing badge with a score.
- If verified supply is insufficient, report actual badge-verified counts and shortfalls by channel, source, evidence status and observed replies. Never fill quotas with nonverified accounts. Existing approved/in-progress follow-up cases retain their historical IDs/statuses; do not auto-contact or retroactively change events. No automatic sending. Preserve the current opt-in shadow mode and separate Sample Lock.
- Record first-contact counts, meaningful replies, commercial replies, quotes and attributed payments for badge-qualified cohorts; user's observed high reply rate is a hypothesis pending denominator and outcome evidence. Keep all prospect evidence and private history outside public repository.

This is an operator policy gate; the executable validator must be separately implemented and regression-tested before claiming automated enforcement. Until then operators must apply the gate manually and report code enforcement as pending.
