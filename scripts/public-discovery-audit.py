"""Read-only public discovery sampling. No credentials, telemetry or writes to sites."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

SITES = {
    "authority-engine": ("https://authority-engine-app.vercel.app", ["/", "/about", "/orqevia"]),
    "velyqua": ("https://velyqua.vercel.app", ["/"]),
    "velyqua-website": ("https://velyqua-website.vercel.app", ["/", "/zh-CN"]),
    "the-portal": ("https://the-portal-ten.vercel.app", ["/", "/local-discovery", "/local-discovery-zh"]),
    "living-worlds": ("https://living-worlds-andrew-lam-singapore.vercel.app", ["/", "/product-previews"]),
    "sky-tablet": ("https://sky-tablet.vercel.app", ["/", "/geometry-zh.html", "/sources.html"]),
    "maxwell": ("https://maxwell-operations-toolkit.vercel.app", ["/", "/workload.html", "/workload-zh.html"]),
    "flask": ("https://lamportfolio.pythonanywhere.com", ["/", "/database-lab"]),
}
LIMIT = 2_000_000
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def get(url):
    try:
        with build_opener(NoRedirect()).open(Request(url, headers={"User-Agent": "PortfolioPublicDiscoveryAudit/1.0", "Accept": "*/*"}), timeout=15) as r:
            raw = r.read(LIMIT + 1)
            if len(raw) > LIMIT:
                return {"status": r.status, "error": "response_too_large"}, ""
            return {"status": r.status, "content_type": r.headers.get_content_type(),
                    "noindex": "noindex" in r.headers.get("X-Robots-Tag", "").lower()}, raw.decode("utf-8", errors="replace")
    except HTTPError as e:
        return {"status": e.code, "error": "http_or_redirect"}, ""
    except (URLError, TimeoutError, OSError):
        return {"status": None, "error": "network_unverified"}, ""

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.meta = {}
        self.canonical = []
        self.languages = []
        self.title = False
        self.language = None
        self.jsonld = []
        self.in_jsonld = False
        self.buffer = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.language = a.get("lang")
        if tag == "head":
            self.active = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_jsonld = True
            self.buffer = []
        if not self.active:
            return
        if tag == "title":
            self.title = True
        if tag == "meta":
            self.meta[a.get("property") or a.get("name")] = a.get("content") or ""
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href") or "")
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"):
            self.languages.append(a["hreflang"])
    def handle_data(self, data):
        if self.in_jsonld:
            self.buffer.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.in_jsonld:
            try:
                self.jsonld.append(isinstance(json.loads("".join(self.buffer)), (dict, list)))
            except ValueError:
                self.jsonld.append(False)
            self.in_jsonld = False
        if tag == "head":
            self.active = False

def page_checks(body, url, header_noindex=False):
    p = Head()
    p.feed(body)
    return {
        "title_tag": p.title,
        "description": bool(p.meta.get("description")),
        "canonical_exact": p.canonical == [url],
        "language_declared": bool(p.language),
        "hreflang_labels": sorted(set(p.languages)),
        "open_graph": all(p.meta.get(k) for k in ("og:title", "og:description", "og:url")),
        "social_image": bool(p.meta.get("og:image")),
        "social_card": bool(p.meta.get("twitter:card")),
        "jsonld_parseable": bool(p.jsonld) and all(p.jsonld),
        "noindex": header_noindex or "noindex" in p.meta.get("robots", "").lower(),
    }

def sitemap_checks(body, origin):
    if re.search(r"<!DOCTYPE|<!ENTITY", body, re.I):
        return {"valid": False, "reason": "unexpected_declaration"}
    try:
        root = ElementTree.fromstring(body)
        loc = [e.text or "" for e in root.findall(NS + "url/" + NS + "loc")]
        valid = root.tag == NS + "urlset" and bool(loc)
        return {"valid": valid, "count": len(loc), "unique": len(loc) == len(set(loc)),
                "same_origin": all(urlsplit(x).scheme == "https" and urlsplit(x).netloc == urlsplit(origin).netloc for x in loc)}
    except (ElementTree.ParseError, ValueError):
        return {"valid": False, "reason": "invalid_xml"}

def audit():
    report = {"observed_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "unauthenticated HTTP sample; no indexing or ranking assertion", "sites": {}}
    for name, (origin, paths) in SITES.items():
        result = {}
        for path in ("/robots.txt", "/sitemap.xml", "/llms.txt"):
            status, body = get(origin + path)
            if status.get("status") == 200 and "error" not in status:
                if path == "/sitemap.xml":
                    status.update(sitemap_checks(body, origin))
                elif path == "/robots.txt":
                    status["sitemap_reference"] = origin + "/sitemap.xml" in body
                    status["user_agent_directive"] = bool(re.search(r"^User-agent:", body, re.M | re.I))
                else:
                    status["navigation_document"] = body.lstrip().startswith("#") and "<html" not in body.lower()
            result[path] = status
        for path in paths:
            status, body = get(origin + path)
            if status.get("status") == 200 and "error" not in status:
                status.update(page_checks(body, origin + path, status.get("noindex", False)))
            result[path] = status
        report["sites"][name] = result
    return report

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("public-discovery-evidence.json"))
    args = parser.parse_args()
    report = audit()
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Recorded public discovery responses for", len(report["sites"]), "sites; inspect evidence for gaps.")
    # Bounded public summary: no response bodies, redirects, headers or visitor data.
    for site, routes in report["sites"].items():
        print(site + ": " + json.dumps(routes, sort_keys=True))
    # A diagnostic report is not a passing production acceptance gate.
    return 0

if __name__ == "__main__":
    sys.exit(main())
