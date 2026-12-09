"""Browser startup under isolated fixture identity. No Sanity access or writes."""
import asyncio,json,mimetypes
from pathlib import Path
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
ROOT=Path("candidate/studio/dist").resolve()
BASE="https://studio.fixture.invalid"
async def check(browser,engine):
    context=await browser.new_context(service_workers="block")
    page=await context.new_page()
    external=[]
    errors=[]
    writes=[]
    console_errors=[]
    failed_requests=[]
    responses=[]
    page.on("console",lambda m:console_errors.append(m.text[:300]) if m.type=="error" else None)
    page.on("requestfailed",lambda q:failed_requests.append({"host":urlsplit(q.url).netloc,"path":urlsplit(q.url).path[:180],"failure":q.failure}))
    page.on("response",lambda r:responses.append({"host":urlsplit(r.url).netloc,"path":urlsplit(r.url).path[:180],"status":r.status}) if r.status>=400 else None)
    page.on("pageerror",lambda e:errors.append(str(e)[:240]))
    async def route(r):
        req=r.request;u=urlsplit(req.url)
        if req.method not in {"GET","HEAD"}:
            writes.append({"method":req.method,"host":u.netloc})
            return await r.abort()
        if u.scheme!="https" or u.netloc!="studio.fixture.invalid":
            external.append(u.netloc)
            return await r.abort()
        target=(ROOT/unquote(u.path).lstrip("/")).resolve()
        if not target.is_relative_to(ROOT):return await r.abort()
        if target.is_dir():target=target/"index.html"
        if not target.is_file():
            if req.is_navigation_request():target=ROOT/"index.html"
            else:return await r.fulfill(status=404,body="")
        return await r.fulfill(status=200,content_type=mimetypes.guess_type(target.name)[0] or "application/octet-stream",body=target.read_bytes())
    await context.route("**/*",route)
    try:
        await page.goto(BASE+"/",wait_until="domcontentloaded",timeout=25000)
        # Wait for visible content, not just document parsing or a short fixed delay.
        for _ in range(30):
            if len((await page.locator("body").inner_text()).strip())>=15:break
            await page.wait_for_timeout(1000)
        # Sanity needs identity and API for an authenticated Studio; require
        # meaningful rendered shell/login/error state rather than a blank root.
        text=(await page.locator("body").inner_text()).strip()
        recognized=any(k in text.lower() for k in ("sanity","sign in","log in","login","project","workspace","error","connect","retry","authentication","loading"))
        react_failure=any("incompatible react versions" in e.lower() or "invalid hook call" in e.lower() for e in errors)
        result={"engine":engine,"passed":len(text)>=15 and recognized and not react_failure,"visible_text":text[:300],"blocked_external_hosts":sorted(set(external)),"blocked_non_read_requests":writes,"page_errors":errors,"console_errors":console_errors[:20],"failed_requests":failed_requests[:30],"error_responses":responses[:30],"root_child_count":await page.locator("body").evaluate("e=>e.childElementCount"),"scripts":await page.locator("script[src]").evaluate_all("nodes=>nodes.map(e=>new URL(e.src).pathname)"),"scope":"Startup and visible safe offline/auth boundary only; no authenticated CMS functionality."}
        print("STUDIO_BROWSER_SUMMARY",json.dumps(result),flush=True)
        return result
    finally:await context.close()
async def main():
    rows=[]
    async with async_playwright() as p:
        for engine in ("chromium","webkit"):
            browser=await getattr(p,engine).launch()
            try:rows.append(await check(browser,engine))
            finally:await browser.close()
    Path("studio-browser.json").write_text(json.dumps(rows,indent=2))
    assert all(r["passed"] for r in rows), "Studio visible offline startup gate failed; see both-engine diagnostics"
asyncio.run(main())
