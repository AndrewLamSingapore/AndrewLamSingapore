"""Retest current equivalent destinations, preserving historical labels as superseded."""
import asyncio,json,re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright

CASES=[
 {"source":"https://the-portal-ten.vercel.app/observatory.html","target":"https://github.com/AndrewLamSingapore/the-portal","historical_label":"Repository ↗","current_label":"GitHub source ↗","disclosure":None,"visible_navigation":"nav.public-more-links"},
 {"source":"https://velyqua-website.vercel.app/","target":"https://github.com/AndrewLamSingapore/velyqua","historical_label":"Follow the build","current_label":"GitHub repository","disclosure":None},
]
async def check(browser,engine,case):
    result={**case,"engine":engine,"passed":False}
    context=await browser.new_context(viewport={"width":390,"height":844},service_workers="block",accept_downloads=False)
    phase=False
    observed=[]
    try:
        async def route(r):
            q=r.request; u=urlsplit(q.url)
            if q.method not in {"GET","HEAD"}:return await r.abort()
            if phase:
                if q.is_navigation_request() and q.url.rstrip("/")==case["target"].rstrip("/"):
                    observed.append(q.url)
                    return await r.fulfill(status=200,content_type="text/html",body="<html><body>Inert destination</body></html>")
                return await r.abort()
            if u.scheme!="https" or u.netloc!=urlsplit(case["source"]).netloc or re.search(r"/(?:api|auth|rpc|functions|rest|admin|login|logout|token)(?:/|$)",u.path,re.I):return await r.abort()
            await r.continue_()
        await context.route("**/*",route)
        page=await context.new_page()
        response=await page.goto(case["source"],wait_until="domcontentloaded",timeout=25000)
        assert response and response.ok
        await page.wait_for_timeout(1800)
        if case["disclosure"]:
            details=page.locator(case["disclosure"])
            assert await details.count()==1
            if not await details.evaluate("e=>e.open"):
                await details.locator("summary").click(timeout=5000)
            assert await details.evaluate("e=>e.open")
            result["disclosure_opened"]=True
        if case.get("visible_navigation"):
            navigation=page.locator(case["visible_navigation"])
            assert await navigation.count()==1 and await navigation.is_visible(),"Expected always-visible replacement navigation"
            assert await navigation.locator("details, summary").count()==0,"Replacement navigation must not be collapsed"
            links=navigation.locator("a[href]")
        else:
            links=page.locator("a[href]")
        match=None
        for link in await links.all():
            if await link.get_attribute("href")!=case["target"] or not await link.is_visible():continue
            label=await link.evaluate("(e)=>(e.getAttribute('aria-label')||e.innerText||e.getAttribute('title')||'').trim()")
            if " ".join(label.split())==" ".join(case["current_label"].split()):
                match=link;break
        assert match is not None,"Current expected source anchor unavailable"
        assert not await match.evaluate("e=>e.hasAttribute('download')")
        await match.click(trial=True,timeout=5000)
        clicked=[]
        await page.expose_function("recordReplacementClick",lambda value:clicked.append(value))
        await match.evaluate("e=>e.addEventListener('click',event=>window.recordReplacementClick({href:e.href,trusted:event.isTrusted}),{once:true})")
        phase=True
        await match.click(timeout=5000,no_wait_after=True)
        for _ in range(50):
            if observed and clicked:break
            await asyncio.sleep(.1)
        assert observed,"Destination navigation not intercepted"
        assert any(x["trusted"] and x["href"].rstrip("/")==case["target"].rstrip("/") for x in clicked),"Trusted activation missing"
        result.update(passed=True,qualification="current-equivalent-destination-observed",intercepted=observed,clicks=clicked)
    except Exception as exc:
        result["error"]=type(exc).__name__+": "+str(exc)[-700:]
    finally:await context.close()
    return result
async def main():
    rows=[]
    async with async_playwright() as p:
        for engine in ("chromium","webkit"):
            browser=await getattr(p,engine).launch()
            try:
                for case in CASES:
                    row=await check(browser,engine,case)
                    rows.append(row)
                    print("CURRENT_NAVIGATION_CASE",json.dumps(row),flush=True)
            finally:await browser.close()
    report={"rows":rows,"passed":sum(x["passed"] for x in rows),"total":4,"historical_exact_label_claim":False,"scope":"Current replacement link destinations at one mobile viewport per engine. Historical exact labels not requalified. No live submission or destination functionality claim."}
    Path("current-navigation.json").write_text(json.dumps(report,indent=2))
    print("CURRENT_NAVIGATION_SUMMARY",json.dumps({k:v for k,v in report.items() if k!="rows"}))
    assert report["passed"]==4
asyncio.run(main())
