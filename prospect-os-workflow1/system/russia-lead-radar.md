# Russia Lead Radar — research-only pilot (2026-12-01)

This opt-in Prospect OS module discovers Russian-language business posts from public TenChat, vc.ru, Spark.ru pages and Habr's published RSS feed. It is not a qualified company list and does not modify the production CRM, daily quotas or contact history.

## Run
From `prospect-os-workflow1`:

```bash
python -m prospect_os.russia_radar --self-test
python -m prospect_os.russia_radar --sources habr vc tenchat spark --days 7 --budget 40 --limit 10 --output /private/path/ru-pilot-20261201.json
```

Choose an output path outside the public Git repository (replace the placeholder with an actual writable private path). Do not commit results, personal data, credentials or private history. Output is exclusive-create; use a new filename for each run.

## Source strategy
- TenChat: public hashtag pages and article metadata; reference design: https://github.com/DmitryChuchulin/tenchat-parser (no copied code).
- vc.ru: public category pages and article metadata.
- Spark.ru: public homepage links; coverage and current markup are not yet verified.
- Habr: official RSS, documented at https://habr.com/en/docs/help/lenta/.
- VK: deferred pending a permitted official API credential and method/terms review. No account login or scraping fallback.
- Respect site terms and robots; only run on sources authorized for automated collection. Stop on access denial, rate limits, challenge or redirection. No proxies, CAPTCHA bypass, authentication or messaging.

## Output and handoff
JSON envelope `multihub-ru-research-v1` with coverage by source, HTTP budget, failures, and fresh matched posts. Keyword signals are hints, not AI tests or proof of buyer intent. A stable RU-POST ID deduplicates a post within the run, not a company or historical contact. No author name, contact details or full body are intentionally extracted. Titles/URLs may still contain personal information; keep local and confirm applicable requirements before storing or transferring.

Each record starts HOLD_RESEARCH / NOT_CHECKED. A human reviewer must identify a real company and official website, validate a dated independent discovery source, distinguish buyer demand from seller promotion, then run the existing private history and ICP gates. Do not count these records as ICP_PASS, SEND_READY or SENT. After verification, map into the existing discovery intake using original company prospect IDs, not the post ID. Do not bypass existing history, recipient or consent gates. Until the history index is verified, the pilot is capped at ten research records per run; no bulk quotas.

No live execution or production integration is claimed by this initial patch. First run acceptance: inspect per-source success/failure, validate actual source dates and intent, confirm terms and history coverage before scaling.
