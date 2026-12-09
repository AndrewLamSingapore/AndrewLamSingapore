"""Exercise known public link intent from prior inventory, with intercepted destination.

Actual link activation is tested, not destination functionality. All POSTs and
other mutating methods are blocked. The click phase permits no network traffic
at all: known destination documents are fulfilled with an inert marker.
"""
import asyncio
import collections
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from playwright.async_api import async_playwright

SOURCES = {
    "authority-engine": "https://authority-engine-app.vercel.app/",
    "authority-orqevia-walkthrough": "https://authority-engine-app.vercel.app/orqevia",
    "authority-professional-brief": "https://authority-engine-app.vercel.app/professional-brief.html",
    "authority-verification": "https://authority-engine-app.vercel.app/verification-centre.html",
    "living-worlds-practice": "https://living-worlds-andrew-lam-singapore.vercel.app/tabletop/practice",
    "maxwell-operations-toolkit": "https://maxwell-operations-toolkit.vercel.app/",
    "maxwell-workload": "https://maxwell-operations-toolkit.vercel.app/workload.html",
    "portal-observatory": "https://the-portal-ten.vercel.app/observatory.html",
    "sky-research": "https://sky-tablet.vercel.app/research/index.html",
    "sky-tablet": "https://sky-tablet.vercel.app/",
    "the-portal": "https://the-portal-ten.vercel.app/",
    "velyqua-website": "https://velyqua-website.vercel.app/",
}
ALLOWED = {v.rstrip("/") for v in SOURCES.values()} | {
    "https://velyqua.vercel.app", "https://living-worlds-andrew-lam-singapore.vercel.app",
    "https://github.com/AndrewLamSingapore",
} | {"https://github.com/AndrewLamSingapore/"+name for name in (
    "AndrewLamSingapore","authority-engine","orqevia","velyqua","velyqua-website",
    "the-portal","living-worlds","sky-tablet","maxwell-operations-toolkit")}
INVENTORY=Path("inventory")
OUT=Path("public-navigation-evidence")
OUT.mkdir(exist_ok=True)
cases={}
observations=0
counts=collections.Counter()
signatures=set()
for file in sorted(INVENTORY.glob("*-interaction-controls.json")):
    match=re.fullmatch(r"(.+)-(chromium|webkit)-(\d+)-(dark|light)-interaction-controls.json",file.name)
    if not match or match[1].startswith("github-"):
        continue
    source,engine,width,theme=match.groups()
    for entry in json.loads(file.read_text()):
        status=entry["interaction_status"]
        if status not in {"actionable_behavior_unverified","destination_reachable_click_unverified"}:
            continue
        counts[entry["tag"]]+=1
        signatures.add((source,entry["tag"],entry.get("label"),entry.get("href"),entry.get("id")))
        if status!="destination_reachable_click_unverified":
            continue
        observations+=1
        assert source in SOURCES and entry["tag"]=="a"
        target=urljoin(SOURCES[source],entry["href"])
        assert target.rstrip("/") in ALLOWED, (source,target)
        key=(source,engine,entry["label"],entry["href"])
        # One representative layout per distinct signature and engine, not
        # a claim to have replayed every historical repeated observation.
        cases.setdefault(key,{"source":source,"engine":engine,"width":int(width),"theme":theme,
                              "label":entry["label"],"href":entry["href"],"target":target,"prior_observations":0})
        cases[key]["prior_observations"]+=1
assert observations==688 and sum(counts.values())==4060 and len(signatures)==501
assert len({(c["source"],c["label"],c["href"]) for c in cases.values()})==82
# Preserve the original full-run evidence; rerun only twelve unresolved pairs.
RETEST = {("authority-engine","/"),("authority-orqevia-walkthrough","/orqevia"),("portal-observatory","https://github.com/AndrewLamSingapore/the-portal"),("velyqua-website","https://github.com/AndrewLamSingapore/velyqua")}
FAILED_LABELS = {"Andrew Lam\nExperience · Intelligence · Exploration","Home","ORQEVIA home","ORQEVIA","Repository ↗","Follow the build"}
cases={k:v for k,v in cases.items() if (v["source"],v["href"]) in RETEST and v["label"] in FAILED_LABELS}
assert len(cases)==12, len(cases)

async def check(browser,case):
    result=dict(case,passed=False)
    source=SOURCES[case["source"]]
    origin=urlsplit(source).netloc
    phase={"click":False}
    requests=[]
    context=await browser.new_context(viewport={"width":case["width"],"height":900 if case["width"]==1440 else 844},
        color_scheme=case["theme"],service_workers="block",accept_downloads=False)
    try:
        async def route_request(route):
            request=route.request
            parsed=urlsplit(request.url)
            if request.method not in {"GET","HEAD"}:
                return await route.abort()
            if phase["click"]:
                if request.is_navigation_request() and request.url.rstrip("/")==case["target"].rstrip("/"):
                    requests.append(request.url)
                    return await route.fulfill(status=200,content_type="text/html",body="<html><body>Inert navigation evidence</body></html>")
                return await route.abort()
            # Source rendering only. No APIs, external hosts or credential endpoints.
            if parsed.netloc!=origin or parsed.scheme!="https" or re.search(r"/(?:api|auth|rpc|functions|rest|admin|login|logout|token)(?:/|$)",parsed.path,re.I):
                return await route.abort()
            await route.continue_()
        await context.route("**/*",route_request)
        page=await context.new_page()
        response=await page.goto(source,wait_until="domcontentloaded",timeout=25000)
        assert response and response.ok, "source not reachable"
        await page.wait_for_timeout(1800)
        # Match exact original href and original browser-derived label.
        links=page.locator("a[href]")
        match=None
        for link in await links.all():
            if await link.get_attribute("href")!=case["href"] or not await link.is_visible():
                continue
            label=await link.evaluate("(e)=>(e.getAttribute('aria-label')||e.innerText||e.getAttribute('title')||e.getAttribute('placeholder')||'').trim().slice(0,160)")
            if " ".join(label.split())==" ".join(case["label"].split()):
                match=link
                break
        if match is None:
            # Report current same-href candidates, not automatically treat a
            # changed label as acceptance of the historical anchor.
            current=[]
            for link in await links.all():
                if await link.get_attribute("href")==case["href"]:
                    current.append({"visible":await link.is_visible(),"label":(await link.inner_text())[:160],"title":await link.get_attribute("title"),"aria_label":await link.get_attribute("aria-label")})
            result["current_same_href_anchors"]=current
            raise AssertionError("matching visible source anchor absent")
        assert not await match.evaluate("e=>e.hasAttribute('download')"),"download excluded"
        await match.click(trial=True,timeout=3000)
        # Capture actual click events in the matched native anchor, without
        # changing the product handler or forcing a default navigation.
        clicked=[]
        await page.expose_function("recordNavigationClick",lambda value:clicked.append(value))
        await match.evaluate("""e=>e.addEventListener('click',event=>{
            const detail={href:e.href,trusted:event.isTrusted};
            queueMicrotask(()=>window.recordNavigationClick({...detail,prevented:event.defaultPrevented}));
        },{once:true})""")
        phase["click"]=True
        await match.click(timeout=5000,no_wait_after=True)
        expected=case["target"].rstrip("/")
        for _ in range(30):
            if requests or any(p.url.rstrip("/")==expected for p in context.pages if p!=page) or (page.url.rstrip("/")==expected and source.rstrip("/")!=expected):
                break
            await asyncio.sleep(.1)
        observed=[p.url for p in context.pages]
        # SPA navigation may not issue a document request. Require URL evidence;
        # same-route links require intercepted request (not preexisting URL).
        destination_observed=bool(requests or (source.rstrip("/")!=expected and any(v.rstrip("/")==expected for v in observed)))
        same_route=source.rstrip("/")==expected and page.url.rstrip("/")==expected
        # Same-route intent is a distinct semantic outcome, not a claim of
        # observed navigation. Require a real trusted click and correct href.
        same_route_intent=same_route and any(e["trusted"] and e["href"].rstrip("/")==expected for e in clicked)
        result.update(intercepted_document_requests=requests,observed_urls=observed,click_events=clicked)
        assert destination_observed or same_route_intent, "click destination or same-route intent not observed"
        result.update(passed=True,qualification="destination-observed" if destination_observed else "same-route-trusted-click-intent")
    except Exception as e:
        result["error"]=type(e).__name__+": "+str(e)[-800:]
    finally:
        await context.close()
    return result

async def main():
    rows=[]
    async with async_playwright() as pw:
        for engine in ("chromium","webkit"):
            browser=await getattr(pw,engine).launch()
            try:
                for case in cases.values():
                    if case["engine"]!=engine:
                        continue
                    row=await check(browser,case)
                    rows.append(row)
                    print("NAVIGATION_CASE",json.dumps(row),flush=True)
            finally:
                await browser.close()
    report={"historical_observations":observations,"original_full_run":{"id":48211236184,"passed":150,"tested":162},"retest_only":True,"residual_tag_counts":dict(counts),
            "distinct_residual_signatures":len(signatures),"distinct_targeted_signatures":82,
            "tested_signature_engine_pairs":len(rows),"passed":sum(r["passed"] for r in rows),
            "scope":"Retest 12 prior unresolved pairs only. Same-route trusted click intent separately classified; no claim of actual same-route navigation. Other destinations require observed navigation. No live form submission or destination functionality certification.",
            "rows":rows}
    (OUT/"report.json").write_text(json.dumps(report,indent=2))
    print("NAVIGATION_SUMMARY",json.dumps({k:v for k,v in report.items() if k!="rows"}),flush=True)
    if not rows or any(not r["passed"] for r in rows):
        raise SystemExit("Navigation evidence requires review")
asyncio.run(main())
