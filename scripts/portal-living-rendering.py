"""Qualify two additional rendering fields in the actual pinned Portal script."""
import asyncio
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright
p=Path("candidate/living.js")
s=p.read_text()
def expression(text):
    return "$"+chr(123)+text+chr(125)
for before,after in [("g.generation","esc(g.generation)"),("g.fossil_count||0","esc(g.fossil_count||0)")]:
    assert s.count(expression(before))==1
    s=s.replace(expression(before),expression(after))
p.write_text(s)
MARKER='<strong data-render-probe="inert">fixture text</strong>'
BASE="https://portal.fixture.invalid"
async def run(browser,engine):
    context=await browser.new_context(service_workers="block")
    page=await context.new_page()
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    data={"result":{},"cognition":{},"generations":[{"generation":MARKER,"fossil_count":MARKER,"population":[],"experiments":[]}],"decisive_experiment":{"verdict":{"passed":False}}}
    async def route(r):
        req=r.request
        u=urlsplit(req.url)
        if req.method!="GET" or u.netloc!="portal.fixture.invalid":return await r.abort()
        if u.path=="/":
            ids=["verdict","criteria","metrics","state","summary","generations","meta","tools","critics","communication","plan","timeline","fossils","acceptance","safety","evidenceResult","intake"]
            body=''.join(f'<div id="{i}"></div>' for i in ids)+'<button id="sendObservation">Evaluate</button><textarea id="observation"></textarea><script src="/living.js"></script>'
            return await r.fulfill(status=200,content_type="text/html",body=body)
        if u.path=="/living.js":return await r.fulfill(status=200,content_type="application/javascript",body=p.read_text())
        if u.path=="/api/living":return await r.fulfill(json=data)
        return await r.abort()
    await context.route("**/*",route)
    await page.goto(BASE)
    await page.locator("#generations .gen").wait_for()
    assert await page.locator("[data-render-probe]").count()==0
    assert MARKER in await page.locator("#generations h2").inner_text()
    assert MARKER in await page.locator("#generations .tag").inner_text()
    assert not errors,errors
    # Confirm ordinary numeric output is unchanged.
    data["generations"][0].update(generation=3,fossil_count=7)
    await page.reload()
    await page.locator("#generations .gen").wait_for()
    assert await page.locator("#generations h2").inner_text()=="Generation 3"
    assert "FOSSILS 7" in await page.locator("#generations .tag").inner_text()
    assert not errors,errors
    print("PASS",engine,"literal text marker and normal generation/fossil numeric rendering")
    await context.close()
async def main():
    async with async_playwright() as pw:
        for engine in ("chromium","webkit"):
            browser=await getattr(pw,engine).launch()
            try:await run(browser,engine)
            finally:await browser.close()
asyncio.run(main())
