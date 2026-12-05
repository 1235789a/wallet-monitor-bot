"""Public source retrieval and conservative evidence adapters for Purchase Signal Radar."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import ipaddress
import json
from pathlib import Path
import re
from time import monotonic
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .cross_channel_dedupe import normalize_domain_key
from .purchase_motivation import evidence_url
from .purchase_signal_dictionary import signal_hints


VERTICALS = {
    "dubai_company_formation": (
        r"company formation|business set[ -]?up|trade licen[cs]e|free zone",
        ("Dubai company formation adviser", "UAE business setup consultant"),
    ),
    "web3_security_audit": (
        r"smart contract audit|blockchain securit|web3 securit|protocol audit",
        ("smart contract audit firm", "Web3 security audit provider"),
    ),
    "ai_software_development": (
        r"ai (?:software development|application development|development services|consulting|engineering services)\b|custom ai (?:development|solutions)|llm integration services",
        ("AI software development company", "AI integration development partner"),
    ),
    "marketing_agency": (
        r"marketing agency|digital agency|performance marketing agency|advertising agency|demand generation agency",
        ("B2B marketing agency for demand generation", "performance marketing agency"),
    ),
    "saas": (
        r"\bsaas\b|subscription platform|software as a service",
        ("SaaS vendor for the documented buyer task",),
    ),
}
# Scope-specific terms are lookup hints. They alone carry no score.
VERTICAL_HINTS = {
    "dubai_company_formation": ("lead generation for company formation", "free-zone expansion", "استشارات تأسيس الشركات"),
    "web3_security_audit": ("audit firm growth", "protocol ecosystem expansion", "аудит смарт-контрактов"),
    "ai_software_development": ("AI consulting pipeline", "AI development partner", "разработка ии"),
    "saas": ("founding growth", "organic acquisition", "лидогенерация"),
    "marketing_agency": ("new business director", "agency lead generation", "привлечение клиентов агентства"),
}
DEFAULT_FEEDS = [
    {"url": "https://www.ycombinator.com/jobs/role/marketing", "path_pattern": r"/companies/[^/]+/jobs/[^/]+$", "limit": 12},
    {"url": "https://www.find-tender.service.gov.uk/Search/Results?keywords=marketing",
     "path_pattern": r"/Notice/\d+-\d+$", "limit": 5},
]
AD_HOSTS = {"adstransparency.google.com", "facebook.com"}
PROCUREMENT_HOSTS = {"find-tender.service.gov.uk", "sell2wales.gov.wales", "etenders.gov.za"}
BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "td", "dd", "section"}
STRIP_TAGS = {"style", "script", "noscript"}


def clean(text: str) -> str:
    return " ".join(text.split())


class Markup(HTMLParser):
    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.parts = []
        self.metadata = []
        self.skip = None
        self.structured = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in STRIP_TAGS:
            self.skip = tag
            if tag == "script" and attrs.get("type") == "application/ld+json":
                self.structured = []
        if tag in BLOCK_TAGS and self.skip is None:
            self.parts.append("\n")
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == self.skip:
            if self.structured is not None:
                try:
                    self.metadata.append(json.loads("".join(self.structured)))
                except ValueError:
                    pass
                self.structured = None
            self.skip = None
        if tag in BLOCK_TAGS and self.skip is None:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.structured is not None:
            self.structured.append(data)
        elif self.skip is None:
            self.parts.append(data)

    @property
    def text(self):
        return clean("".join(self.parts))

    @property
    def blocks(self):
        return [clean(block) for block in "".join(self.parts).split("\n") if clean(block)]

    def records(self, types):
        pending = self.metadata.copy()
        while pending:
            item = pending.pop(0)
            if isinstance(item, list):
                pending.extend(item)
            elif isinstance(item, dict):
                names = item.get("@type", [])
                if isinstance(names, str):
                    names = [names]
                if types.intersection(names):
                    yield item
                pending.extend(item.get("@graph") or [])


@dataclass
class Page:
    url: str
    html: str
    sha256: str
    checked_at: str
    capture: str

    @property
    def markup(self):
        return Markup(self.html)


class BoundFetcher:
    def __init__(self, hosts, output: Path, *, max_requests: int, max_seconds: float):
        self.hosts = {normalize_domain_key(host) for host in hosts}
        self.output = output
        self.max_requests = max_requests
        self.start = monotonic()
        self.deadline = self.start + max_seconds
        self.attempts = []
        self.cache = {}
        self.bytes_read = 0

    def validate(self, url):
        evidence_url(url)
        parsed = urlsplit(url.strip())
        domain = normalize_domain_key(parsed.hostname or "")
        if (parsed.scheme != "https" or parsed.port not in (None, 443)
                or domain not in self.hosts
                or not re.fullmatch(r"[a-z0-9.-]+", domain)
                or domain.split(".")[-1] in {"example", "local", "localhost", "internal", "test", "invalid"}):
            raise ValueError("URL outside the approved HTTPS source hosts")
        try:
            ipaddress.ip_address(domain)
        except ValueError:
            return urlunsplit(parsed._replace(netloc=parsed.netloc.lower(), path=parsed.path or "/", fragment=""))
        raise ValueError("literal IP sources are disabled")

    def get(self, url):
        url = self.validate(url)
        if url in self.cache:
            return self.cache[url]
        if len(self.attempts) >= self.max_requests or monotonic() >= self.deadline:
            raise ValueError("research budget exhausted")
        attempt = {"url": url}
        self.attempts.append(attempt)
        # Redirects must remain on the same approved source host; cross-domain
        # aliases require explicit identity review.
        outer = self

        class SameHost(HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                newurl = outer.validate(newurl)
                if normalize_domain_key(req.full_url) != normalize_domain_key(newurl):
                    raise ValueError("redirect crosses the source host")
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        try:
            request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with build_opener(SameHost()).open(request, timeout=min(8, max(0.1, self.deadline - monotonic()))) as response:
                if response.headers.get_content_type() not in {"text/html", "application/xhtml+xml"}:
                    raise ValueError("source format unsupported")
                chunks = []
                size = 0
                while True:
                    if monotonic() >= self.deadline:
                        raise ValueError("research time limit exceeded")
                    chunk = response.read1(65536)
                    if not chunk:
                        break
                    size += len(chunk)
                    self.bytes_read += len(chunk)
                    if size > 2_000_000:
                        raise ValueError("source exceeds capture size limit")
                    chunks.append(chunk)
                data = b"".join(chunks)
                encoding = response.headers.get_content_charset() or "utf-8"
                final = self.validate(response.geturl())
            digest = sha256(data).hexdigest()
            capture = self.output / "captures" / f"{digest}.html"
            capture.parent.mkdir(mode=0o700, exist_ok=True)
            capture.write_bytes(data)
            page = Page(final, data.decode(encoding, errors="replace"), digest,
                        datetime.now(timezone.utc).isoformat(), str(capture.relative_to(self.output)))
            attempt["status"] = "FETCHED"
            self.cache[url] = page
            return page
        except (OSError, ValueError, LookupError) as error:
            attempt["status"] = "UNKNOWN"
            attempt["reason"] = str(error)
            self.cache[url] = None
            return None


def vertical_of(text):
    return next((name for name, (pattern, _) in VERTICALS.items() if re.search(pattern, text, re.I)), "UNKNOWN")


def job(page):
    source = page.markup
    for row in source.records({"JobPosting"}):
        org = row.get("hiringOrganization") or {}
        if not isinstance(org, dict):
            continue
        name, company_url = org.get("name"), org.get("sameAs") or org.get("url")
        if not isinstance(name, str) or not isinstance(company_url, str) or not name or not company_url:
            continue
        lines = Markup(row.get("description") or "").blocks
        title = clean(row.get("title") or "")
        pattern = (r"founding growth|growth market|demand generation|lead generation|qualified leads|"
                   r"customer acquisition|organic growth|pipeline generation|acquisition motions|"
                   r"qualified pipeline|new business opportunities|turn those conversations into clients")
        excerpt = next((line for line in [title] + lines if re.search(pattern, line, re.I)), "")
        # The structured data must also agree with the rendered public page.
        if not excerpt or not title or title.casefold() not in source.text.casefold():
            continue
        if not row.get("datePosted") or re.search(r"no longer accepting applications|this job is closed", source.text, re.I):
            continue
        if excerpt.casefold() not in source.text.casefold():
            continue
        yc = re.match(r"(/companies/[^/]+)/jobs/", urlsplit(page.url).path)
        identity_url = urljoin(page.url, yc[1]) if yc and normalize_domain_key(page.url) == "ycombinator.com" else company_url
        return dict(name=name, company_url=company_url, identity_url=identity_url,
                    kind="acquisition_hiring", occurred=row["datePosted"],
                    expires=row.get("validThrough"), excerpt=excerpt[:400],
                    profile_text=clean(str(row.get("industry") or "")),
                    geo="RELATED" if re.search(r"\b(AEO|GEO|SEO)\b|organic search", title, re.I) else "UNKNOWN",
                    media_type="employer_job_post", urgency="CURRENT_EVENT")


PIN_PATTERNS = {
    "active_procurement": r"seeking (?:a |an )?.{0,65}(?:agency|partner|provider)|request for proposal|tender.{0,60}marketing",
    "external_marketing_purchase": r"appoint(?:ed|ment)|selected|engaged|contract awarded|hired|partnered with",
    "founder_acquisition_problem": r"(?:we|i|our).{0,70}(?:struggl|need|lack|hard).{0,100}(?:lead|acqui|customer)|(?:проблемы|не хватает).{0,80}(?:клиент|лид)",
    "market_expansion": r"expan|new market|entering|launching in|opening of.{0,40}new office|выходим на новый рынок",
    "product_launch": r"introduc|launch|available now|запуск",
    "observed_paid_ad": r"paid|sponsored|first shown|ad ran|last shown|показ рекламы",
    "general_activity": r".{6,}",
}


def pinned_event(page, pin):
    """Named-source adapters check supplied exact anchors against captured originals."""
    markup = page.markup
    kind = pin.get("kind")
    excerpt = clean(pin.get("excerpt") or "")
    quote_in_page = excerpt.casefold() in markup.text.casefold()
    needles = [pin.get("name", ""), pin.get("date_anchor", "")]
    if not (kind in PIN_PATTERNS and 10 <= len(excerpt) <= 400 and quote_in_page
            and all(s and clean(s).casefold() in markup.text.casefold() for s in needles)
            and re.search(PIN_PATTERNS[kind], excerpt, re.I)):
        return None

    host = normalize_domain_key(page.url)
    org_host = normalize_domain_key(pin["company_url"])
    media = "official" if host == org_host else "procurement_portal" if host in PROCUREMENT_HOSTS else "trade_press"
    if kind == "active_procurement":
        if (media not in {"official", "procurement_portal"} or not pin.get("expires")
                or not pin.get("deadline_anchor") or not re.search(r"marketing|acquisition|lead generation", excerpt, re.I)):
            return None
    if kind == "external_marketing_purchase" and (
        media != "official" or not re.search(r"marketing|lead generation|SEO|acquisition", excerpt, re.I)
    ):
        return None
    if pin.get("deadline_anchor") and clean(pin["deadline_anchor"]).casefold() not in markup.text.casefold():
        return None
    if kind == "observed_paid_ad":
        path = urlsplit(page.url).path
        if (host not in AD_HOSTS or (host == "facebook.com" and not path.startswith("/ads/library"))
                or (host == "adstransparency.google.com" and "/advertiser/" not in path)
                or not pin.get("delivery_anchor") or pin["delivery_anchor"].casefold() not in markup.text.casefold()):
            return None
        media = "ad_library"
    if kind == "founder_acquisition_problem":
        founders = [
            row.get("author") for row in markup.records({"Article", "BlogPosting", "NewsArticle"})
            if isinstance(row.get("author"), dict)
        ]
        if media != "official" or not any(re.search(r"founder", str(a.get("jobTitle", "")), re.I) for a in founders):
            return None
        media = "founder_statement"

    # Tie exact occurrence and deadline to structured timestamps or a visible
    # date that encodes the same calendar day, never to the fetch clock.
    def supports_date(value, anchor):
        if not isinstance(value, str):
            return False
        try:
            day = datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            return False
        represented = {day.isoformat(), day.strftime("%d %B %Y").lstrip("0"),
                       day.strftime("%B %d, %Y").replace(" 0", " ")}
        if not any(spelling.casefold() in anchor.casefold() for spelling in represented):
            return False
        if "T" not in value:
            return True
        clock = datetime.fromisoformat(value.replace("Z", "+00:00"))
        forms = (clock.strftime("%H:%M"), clock.strftime("%I:%M%p").lstrip("0"))
        return any(form.casefold() in anchor.casefold().replace(" ", "") for form in forms)

    if not supports_date(pin.get("occurred"), pin["date_anchor"]):
        return None
    if pin.get("expires") and not supports_date(pin["expires"], pin.get("deadline_anchor", "")):
        return None

    return {**pin, "excerpt": excerpt, "media_type": media, "geo": "UNKNOWN", "profile_text": "",
            "urgency": "PUBLISHED_DEADLINE" if pin.get("deadline_anchor") else "CURRENT_EVENT"}


def source_hints(text, vertical, language="en"):
    common_vertical = {"web3_security_audit": "web3_blockchain",
                       "ai_software_development": "ai_software_b2b_agency"}.get(vertical, vertical)
    return {"kinds": signal_hints(text, language, common_vertical),
            "vertical_phrases": [word for word in VERTICAL_HINTS.get(vertical, ()) if word.casefold() in text.casefold()]}


def procurement(page):
    host = normalize_domain_key(page.url)
    if host not in {"find-tender.service.gov.uk", "sell2wales.gov.wales"}:
        return None
    markup = page.markup
    blocks = markup.blocks

    def after(label):
        for index, block in enumerate(blocks[:-1]):
            if block.casefold().rstrip(":") in label:
                return blocks[index + 1]
        return ""

    name = after({"published by", "contracting authority", "contracting organisation"})
    publication = after({"first published", "publication date", "published"})
    submission = after({"tender submission deadline"})
    excerpt = next((b for b in blocks if 20 <= len(b) <= 400
                    and re.search(PIN_PATTERNS["active_procurement"], b, re.I)
                    and re.search(r"marketing|customer acquisition|lead generation|search optimisation", b, re.I)), "")
    from zoneinfo import ZoneInfo

    def date_text(value):
        return re.search(r"\d{1,2} [A-Za-z]+ \d{4}", value)

    published_day = date_text(publication)
    deadline = re.search(r"(\d{1,2} [A-Za-z]+ \d{4}),?\s+(\d{1,2}:\d{2})\s*([AP]M)?", submission, re.I)
    domains = {normalize_domain_key(link.removeprefix("mailto:").split("?", 1)[0].split("@")[-1])
               for link in markup.links if link.startswith("mailto:") and "@" in link}
    domains -= {"gmail.com", "outlook.com", "hotmail.com", "find-tender.service.gov.uk", "sell2wales.gov.wales"}
    if not (name and published_day and deadline and excerpt and len(domains) == 1
            and name.casefold() in excerpt.casefold()):
        return None
    occurred = datetime.strptime(published_day[0], "%d %B %Y").date().isoformat()
    fmt = "%d %B %Y %I:%M %p" if deadline[3] else "%d %B %Y %H:%M"
    expires = datetime.strptime(" ".join(g for g in deadline.groups() if g), fmt).replace(
        tzinfo=ZoneInfo("Europe/London")
    ).isoformat()
    official = "https://" + next(iter(domains))
    notice = re.search(r"ocds-[a-z0-9]+-[a-z0-9]+", markup.text, re.I)
    return dict(name=name, company_url=official, identity_url=official, kind="active_procurement",
                occurred=occurred, expires=expires, excerpt=excerpt, profile_text="",
                event_key=notice[0].lower() if notice else page.url, media_type="procurement_portal",
                geo="EXPLICIT" if re.search(r"generative engine optimi[sz]ation|AI search visibility", excerpt, re.I)
                else "UNKNOWN", urgency="PUBLISHED_DEADLINE")


def official_article(page):
    markup = page.markup
    host = normalize_domain_key(page.url)
    for row in markup.records({"Article", "BlogPosting", "NewsArticle"}):
        publisher = row.get("publisher") or {}
        if not isinstance(publisher, dict):
            continue
        name, company_url = publisher.get("name"), publisher.get("url")
        occurred = row.get("datePublished")
        if not (name and isinstance(company_url, str) and normalize_domain_key(company_url) == host and occurred):
            continue
        author = row.get("author") or {}
        founder = isinstance(author, dict) and re.search(r"founder", str(author.get("jobTitle", "")), re.I)
        checks = [
            ("founder_acquisition_problem", founder and re.compile(PIN_PATTERNS["founder_acquisition_problem"], re.I)),
            ("external_marketing_purchase", re.compile(r"we (?:appointed|selected|hired|engaged|partnered with).{0,100}(?:marketing agency|demand generation|search marketing)", re.I)),
            ("market_expansion", re.compile(r"we (?:are |have )?(?:entering|entered|expanding into|expanded into|opened in|launching in)\b", re.I)),
            ("product_launch", re.compile(r"today (?:we (?:are |have )?|we're ).{0,60}(?:launch|introduc|announc)|we (?:just |have )launched", re.I)),
        ]
        for kind, pattern in checks:
            quote = next((b for b in markup.blocks if pattern and 16 <= len(b) <= 400 and pattern.search(b)), None)
            if quote:
                return dict(name=name, company_url=company_url, identity_url=company_url, kind=kind,
                            occurred=occurred, expires=None, excerpt=quote, profile_text="",
                            media_type="founder_statement" if kind == "founder_acquisition_problem" else "official",
                            geo="EXPLICIT" if re.search(r"generative engine optimi[sz]ation|AI search visibility",
                                                       quote, re.I) else "UNKNOWN",
                            urgency="CURRENT_EVENT")
    return None
