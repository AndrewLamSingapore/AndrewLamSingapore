"""Actual candidate scripts, synthetic DOM and intercepted responses only."""
import asyncio
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright
ROOT=Path("candidate")
MARKER='<strong data-render-probe="inert">fixture text</strong>'
ATTRIBUTE='UNKNOWN" data-render-probe="inert'
BASE="https://portal.fixture.invalid"
async def run(browser,engine):
    context=await browser.new_context(service_workers="block")
    page=await context.new_page()
    requests=[]
    artifact={"id":"fixture","title":"Synthetic example","description":"fixture","year":MARKER,"status":"UNRESOLVED","sources":[{"url":"javascript:/* inert fixture */","title":"Disallowed scheme"},{"url":"https://example.invalid/source","title":"Allowed HTTPS"}]}
    report={"checks":[{"field":"fixture","reason":MARKER,"result":ATTRIBUTE,"expected":"x","observed":"y"},{"field":"valid","reason":"ok","result":"MATCH","expected":"x","observed":"x"}],"notice":"fixture","finality":{"status":"UNKNOWN","basis":"fixture"},"observation":{"source":"synthetic"},"declaration_digest":{"value":"fixture"},"tool":{"version":"fixture"},"limitations":[],"digest":{"value":"fixture"}}
    async def route(r):
        req=r.request
        u=urlsplit(req.url)
        if u.netloc!="portal.fixture.invalid":return await r.abort()
        requests.append((req.method,u.path))
        if u.path=="/v2":
            body='<button id="open">Open</button><button id="jump">Jump</button><button id="close">Close</button><div id="detail"></div><div id="drawer"></div><div id="grid"></div><div id="track"></div><div id="exhibitions"></div><script src="/v2.js"></script>'
            return await r.fulfill(status=200,content_type="text/html",body=body)
        if u.path=="/lab":
            ids=["labState","summary","mandatoryNotice","evidenceDetails","limitations","reportDigest","results","exportVerification"]
            body=''.join(f'<div id="{i}"></div>' for i in ids)+'<table><tbody id="checkRows"></tbody></table><button id="loadExample">Example</button><form id="evidenceForm"><input name="transaction_hash" value="fixture"><button id="verifyButton" type="submit">Verify</button></form><button id="downloadReport">Download</button><input id="exportFile" type="file"><script src="/evidence-lab.js"></script>'
            return await r.fulfill(status=200,content_type="text/html",body=body)
        if u.path in ("/v2.js","/evidence-lab.js"):
            return await r.fulfill(status=200,content_type="application/javascript",body=(ROOT/u.path[1:]).read_text())
        if u.path=="/api/archive" and req.method=="GET":
            return await r.fulfill(json={"artifacts":[artifact],"exhibitions":[]})
        if u.path=="/api/evidence-lab" and req.method=="POST":
            return await r.fulfill(json=report)
        return await r.abort()
    await context.route("**/*",route)
    await page.goto(BASE+"/v2")
    await page.locator("#grid [data-id=fixture]").wait_for()
    assert await page.locator("[data-render-probe]").count()==0
    assert MARKER in await page.locator("#grid").inner_text()
    await page.locator("#grid [data-id=fixture]").click()
    assert await page.locator("#drawer").evaluate("e=>e.classList.contains('open')")
    assert await page.locator("[data-render-probe]").count()==0
    assert MARKER in await page.locator("#detail").inner_text()
    assert await page.locator("#detail a").count()==1
    assert await page.locator("#detail a").get_attribute("href")=="https://example.invalid/source"
    assert "link unavailable" in await page.locator("#detail").inner_text()
    await page.goto(BASE+"/lab")
    await page.locator("#verifyButton").click()
    await page.wait_for_function("document.querySelector('#reportDigest').textContent.includes('fixture')")
    assert await page.locator("[data-render-probe]").count()==0
    assert await page.locator("#checkRows td.result-unknown").count()==1
    assert await page.locator("#checkRows td.result-match").count()==1
    assert MARKER in await page.locator("#checkRows").inner_text()
    assert ATTRIBUTE not in await page.locator("#summary").inner_text()
    assert requests.count(("POST","/api/evidence-lab"))==1
    print("PASS",engine,"V2 text and HTTPS scheme boundary; evidence result enum normalization; intercepted synthetic submission")
    await context.close()
async def main():
    async with async_playwright() as p:
        for engine in ("chromium","webkit"):
            browser=await getattr(p,engine).launch()
            try:await run(browser,engine)
            finally:await browser.close()
asyncio.run(main())
