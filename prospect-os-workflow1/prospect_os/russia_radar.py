"""Bounded, read-only Russian business-content discovery; never sends outreach."""
import argparse
import hashlib
import json
import re
import time
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

AGENT = "MultiHubResearch/1.0"
HOSTS = {"tenchat.ru", "vc.ru", "spark.ru", "habr.com"}
SEEDS = {
    "tenchat": ["https://tenchat.ru/hashtag/marketing", "https://tenchat.ru/hashtag/biznes",
                "https://tenchat.ru/hashtag/razrabotka", "https://tenchat.ru/hashtag/iivbiznese"],
    "vc": ["https://vc.ru/marketing/new", "https://vc.ru/ai/new", "https://vc.ru/services/new"],
    "spark": ["https://spark.ru/"],
    "habr": ["https://habr.com/ru/rss/all/all/"],
}
SIGNALS = {
    "BUYER_REQUEST": ("ищем подрядчика", "ищу подрядчика", "нужен подрядчик",
                      "ищем агентство", "ищу маркетолога", "нужны клиенты", "ищем клиентов",
                      "ищем партнёров", "ищем партнеров"),
    "INTERNATIONAL": ("зарубежн", "международн", "выход на экспорт", "экспорт",
                      "внешний рынок", "внешние рынки"),
    "GROWTH": ("привлечение клиентов", "лидогенерац", "продвижение", "поиск клиентов",
               "chatgpt", "geo-продвижение", "нейропоиск"),
}

def canonical(url):
    p = urlsplit(url)
    if p.scheme != "https" or p.netloc not in HOSTS:
        return ""
    return urlunsplit(("https", p.netloc, p.path.rstrip("/") or "/", "", ""))

def article_url(url):
    u = canonical(url)
    if not u:
        return ""
    p = urlsplit(u)
    patterns = {
        "tenchat.ru": r"^/media/\d+",
        "vc.ru": r"^/[^/]+/\d+",
        "spark.ru": r"^/(?:user|startup)/[^/]+/blog/\d+",
        "habr.com": r"^/ru/(?:articles|news|companies/[^/]+/articles)/\d+",
    }
    return u if re.match(patterns[p.netloc], p.path) else ""

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Fetcher:
    def __init__(self, budget):
        self.budget = budget
        self.calls = 0
        self.robots = {}
        self.blocked = set()
        self.opener = build_opener(NoRedirect())
        self.last = {}
    def raw(self, url):
        host = urlsplit(url).netloc
        if host not in HOSTS or host in self.blocked or self.calls >= self.budget:
            raise ValueError("SOURCE_BLOCKED_OR_BUDGET")
        pause = max(0, 3 - (time.monotonic() - self.last.get(host, 0)))
        time.sleep(pause)
        self.calls += 1
        self.last[host] = time.monotonic()
        try:
            with self.opener.open(Request(url, headers={"User-Agent": AGENT}), timeout=12) as r:
                data = r.read(2_000_001)
                if len(data) > 2_000_000:
                    raise ValueError("RESPONSE_TOO_LARGE")
                return data.decode(r.headers.get_content_charset() or "utf-8", errors="replace")
        except HTTPError as e:
            if e.code in (401, 403, 429) or 300 <= e.code < 400:
                self.blocked.add(host)
            raise
    def get(self, url):
        host = urlsplit(url).netloc
        if host not in self.robots:
            parser = RobotFileParser()
            try:
                parser.parse(self.raw("https://" + host + "/robots.txt").splitlines())
            except HTTPError as e:
                if e.code != 404:
                    self.blocked.add(host)
                    raise
                parser.parse([])
            except Exception:
                self.blocked.add(host)
                raise
            self.robots[host] = parser
        if not self.robots[host].can_fetch(AGENT, url):
            raise ValueError("ROBOTS_DISALLOW")
        delay = self.robots[host].crawl_delay(AGENT) or self.robots[host].crawl_delay("*") or 0
        if delay > 3:
            time.sleep(max(0, delay - (time.monotonic() - self.last.get(host, 0))))
        data = self.raw(url)
        if re.search(r"<title>[^<]*(captcha|access denied|доступ запрещ)", data, re.I):
            self.blocked.add(host)
            raise ValueError("ACCESS_CHALLENGE")
        return data

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.meta = {}
        self.ld = []
        self.in_ld = False
        self.chunks = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "meta" and a.get("content"):
            self.meta[a.get("property") or a.get("name") or a.get("itemprop") or ""] = a["content"]
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
            self.chunks = []
    def handle_data(self, data):
        if self.in_ld:
            self.chunks.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.in_ld:
            self.in_ld = False
            try:
                self.ld.append(json.loads("".join(self.chunks)))
            except ValueError:
                pass

def objects(x):
    if isinstance(x, list):
        for i in x:
            yield from objects(i)
    elif isinstance(x, dict):
        yield x
        if "@graph" in x:
            yield from objects(x["@graph"])

def parse_date(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        try:
            dt = parsedate_to_datetime(value)
        except (ValueError, TypeError, IndexError):
            return None
    if not dt or dt.tzinfo is None:
        return None
    return dt.astimezone(timezone.utc)

def classify(title, description):
    text = (title + " " + description).casefold()
    return {k: [word for word in words if word in text] for k, words in SIGNALS.items()
            if any(word in text for word in words)}

def candidate(url, title, description, date, now, days):
    dt = parse_date(date)
    if not dt or not (now - timedelta(days=days) <= dt <= now):
        return None
    signals = classify(title, description)
    if not signals or not title.strip():
        return None
    return {
        "research_id": "RU-POST-" + hashlib.sha256(url.encode()).hexdigest()[:16],
        "source_url": url, "source_host": urlsplit(url).netloc,
        "title": title[:250], "published_at": dt.isoformat(),
        "observed_at": now.isoformat(), "signal_hints": signals,
        "status": "HOLD_RESEARCH", "history_status": "NOT_CHECKED",
        "company_verified": False, "contact_verified": False, "send_ready": False,
        "next_gate": "Review buyer versus seller; verify company and website; authoritative private history dedupe; lawful contact review",
    }

def html_article(raw):
    page = Page()
    page.feed(raw)
    for root in page.ld:
        for obj in objects(root):
            if obj.get("datePublished") and obj.get("headline"):
                return str(obj["headline"]), str(obj.get("description", "")), obj["datePublished"]
    return page.meta.get("og:title", ""), page.meta.get("og:description", ""), page.meta.get("article:published_time", "")

def run(sources, budget, days, limit):
    f = Fetcher(budget)
    now = datetime.now(timezone.utc)
    out, errors, seen, coverage = [], [], set(), {}
    for source in sources:
        coverage[source] = {"seed_success": 0, "articles_examined": 0, "matched": 0}
        for seed in SEEDS[source]:
            if f.calls >= f.budget or len(out) >= limit:
                break
            try:
                raw = f.get(seed)
                coverage[source]["seed_success"] += 1
                if source == "habr":
                    if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
                        raise ValueError("UNSAFE_XML")
                    records = [(article_url(i.findtext("link", "")), i.findtext("title", ""),
                                re.sub(r"<[^>]+>", " ", i.findtext("description", "")),
                                i.findtext("pubDate", "")) for i in ET.fromstring(raw).iter("item")]
                else:
                    page = Page()
                    page.feed(raw)
                    urls = list(dict.fromkeys(article_url(urljoin(seed, h)) for h in page.links))
                    records = []
                    for u in [u for u in urls if u and u not in seen][:5]:
                        if f.calls >= f.budget:
                            break
                        try:
                            records.append((u, *html_article(f.get(u))))
                        except Exception as e:
                            errors.append({"source": source, "url": u, "error": type(e).__name__ + ": " + str(e)[:150]})
                            if urlsplit(u).netloc in f.blocked:
                                break
                for u, title, description, date in records:
                    if not u or u in seen or len(out) >= limit:
                        continue
                    seen.add(u)
                    coverage[source]["articles_examined"] += 1
                    row = candidate(u, title, description, date, now, days)
                    if row:
                        out.append(row)
                        coverage[source]["matched"] += 1
            except Exception as e:
                errors.append({"source": source, "url": seed, "error": type(e).__name__ + ": " + str(e)[:150]})
    return {"schema": "multihub-ru-research-v1", "observed_at": now.isoformat(),
            "coverage": coverage, "http_requests": f.calls, "research_candidates": len(out),
            "ready": 0, "sent": 0, "history_status": "NOT_CHECKED",
            "records": out, "errors": errors, "blocked_hosts": sorted(f.blocked)}

def self_test():
    now = datetime(2026, 12, 1, tzinfo=timezone.utc)
    u = "https://vc.ru/marketing/123"
    assert article_url(u + "?utm=1") == u
    assert article_url("https://evil.example/marketing/123") == ""
    row = candidate(u, "Ищем подрядчика", "", "2026-11-30T00:00:00Z", now, 7)
    assert row and row["status"] == "HOLD_RESEARCH" and not row["send_ready"]
    assert candidate(u, "Ищем подрядчика", "", "2026-01-01T00:00:00Z", now, 7) is None
    assert candidate(u, "Ищем подрядчика", "", "", now, 7) is None
    assert html_article('<meta property="og:title" content="test"><meta property="article:published_time" content="2026-11-30T00:00:00Z">')[0] == "test"
    print("offline smoke checks passed")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", nargs="+", choices=SEEDS, default=["tenchat", "vc", "spark", "habr"])
    p.add_argument("--budget", type=int, default=40)
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--output", type=Path)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.output:
        p.error("--output is required; use a private local directory outside the public repo")
    if not 1 <= a.budget <= 60 or not 1 <= a.days <= 30 or not 1 <= a.limit <= 10:
        p.error("pilot bounds: budget 1..60, days 1..30, limit 1..10")
    result = run(a.sources, a.budget, a.days, a.limit)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, ensure_ascii=False))

if __name__ == "__main__":
    main()
