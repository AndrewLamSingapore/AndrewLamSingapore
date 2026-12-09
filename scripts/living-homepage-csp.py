"""Actual homepage with enforced candidate CSP and deliberately unavailable backend."""
import asyncio,json,mimetypes
from pathlib import Path
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
ROOT=Path("candidate").resolve()
# Narrow product correction: public offline practice must not require
# guest login. Do not expose dashboard or saved mode.
index=ROOT/"index.html"
source=index.read_text()
anchor='<div class="trust-row"><span>No account required</span><span>Persistent guest campaigns</span><span>Consequential decisions</span></div></div><span class="opening-edition"'
replacement='<div class="trust-row"><span>Guest preview requires backend</span><span>Consequential decisions</span></div><div class="gateway-hero-actions"><a class="gateway-cta gateway-cta-primary" href="/tabletop/practice">Play free browser practice <span class="gateway-cta-note">No account or game backend</span><span aria-hidden="true">↗</span></a></div></div><span class="opening-edition"'
assert source.count(anchor)==1
index.write_text(source.replace(anchor,replacement))
BASE="https://living.fixture.invalid"
headers={h["key"]:h["value"] for rule in json.loads((ROOT/"vercel.json").read_text())["headers"] if rule["source"]=="/(.*)" for h in rule["headers"]}
assert "Content-Security-Policy" in headers and "script-src-attr 'none'" in headers["Content-Security-Policy"]
async def check(browser,engine):
    context=await browser.new_context(service_workers="block",viewport={"width":390,"height":844})
    page=await context.new_page()
    errors=[]
    blocked=[]
    writes=[]
    practice_navigation=[]
    click_phase=False
    page.on("pageerror",lambda e:errors.append(str(e)[:240]))
    await page.add_init_script("window.fixtureCspViolations=[]; document.addEventListener('securitypolicyviolation',e=>window.fixtureCspViolations.push({directive:e.effectiveDirective,disposition:e.disposition,blocked:e.blockedURI}));")
    async def route(r):
        req=r.request;u=urlsplit(req.url)
        if click_phase:
            if req.method=="GET" and req.is_navigation_request() and req.url==BASE+"/tabletop/practice":
                practice_navigation.append(req.url)
                return await r.fulfill(status=200,headers=headers,content_type="text/html",body="<html><body>Inert practice destination</body></html>")
            return await r.abort()
        if req.method not in {"GET","HEAD"}:
            writes.append(req.method+" "+u.path)
            return await r.abort()
        if req.url=="https://esm.sh/@supabase/supabase-js@2":
            # Explicit fixture module, not actual Supabase compatibility proof.
            return await r.fulfill(status=200,content_type="application/javascript",headers={"access-control-allow-origin":"*"},body="export function createClient(){throw Error('fixture must not create a client')}")
        if u.scheme!="https" or u.netloc!="living.fixture.invalid":
            blocked.append(u.netloc)
            return await r.abort()
        if u.path=="/api/runtime-config":return await r.fulfill(status=503,json={"error":"fixture unavailable"})
        if u.path.startswith("/api/"):return await r.abort()
        target=(ROOT/unquote(u.path).lstrip("/")).resolve()
        if not target.is_relative_to(ROOT):return await r.abort()
        if target.is_dir():target=target/"index.html"
        if not target.is_file():return await r.fulfill(status=404,body="")
        return await r.fulfill(status=200,headers=headers,content_type=mimetypes.guess_type(target.name)[0] or "application/octet-stream",body=target.read_bytes())
    await context.route("**/*",route)
    try:
        await page.goto(BASE+"/",wait_until="domcontentloaded",timeout=25000)
        await page.locator("#soundToggle").wait_for()
        await page.locator("#notice").get_by_text("This preview needs a separate game backend before play is available.").wait_for()
        assert await page.locator("#play").is_hidden()
        assert await page.locator("#dashboard").is_hidden()
        assert await page.locator("#soundToggle").get_attribute("aria-pressed")=="false"
        # Public practice link must remain usable without backend.
        practice=page.locator("a[href='/tabletop/practice']:visible")
        assert await practice.count()==1, "Expected public practice link outside hidden dashboard"
        await practice.first.click(trial=True)
        related=page.locator("details.public-related")
        await related.locator("summary").click()
        assert await related.evaluate("e=>e.open")
        assert await related.locator("a[data-ecosystem-destination='portal']").is_visible()
        # Test actual public preview code only when exposed in initial state;
        # never force a hidden authenticated dashboard visible.
        preview="not exposed in unavailable-backend state"
        starters=page.locator(".starter:visible")
        if await starters.count():
            await starters.first.click()
            assert await page.locator("#worldPreview").evaluate("e=>e.open")
            await page.locator("#previewCancel").click()
            assert not await page.locator("#worldPreview").evaluate("e=>e.open")
            preview="visible preview open/close passed"
        violations=await page.evaluate("window.fixtureCspViolations")
        enforced_script=[v for v in violations if v["disposition"]=="enforce" and v["directive"].startswith("script-src")]
        assert not enforced_script,enforced_script
        assert not writes,writes
        unexpected=[e for e in errors if "game_backend_not_configured" not in e]
        assert not unexpected,unexpected
        click_phase=True
        await practice.first.click(timeout=5000)
        assert practice_navigation==[BASE+"/tabletop/practice"],practice_navigation
        result={"engine":engine,"practice_destination_observed":True,"practice_actionable":True,"ecosystem_disclosure":True,"backend_unavailable_notice":True,"play_remains_hidden":True,"world_preview":preview,"csp_violations":violations,"blocked_external_hosts":sorted(set(blocked)),"expected_page_errors":errors,"scope":"Actual homepage and scripts; stub Supabase module, intentionally unavailable runtime config. No guest auth, saved game, actual CDN module or production backend qualification."}
        print("LIVING_HOMEPAGE_SUMMARY",json.dumps(result),flush=True)
        return result
    except Exception as exc:
        result={"engine":engine,"failed":True,"error":str(exc)[:400],"page_errors":errors,"blocked_external_hosts":sorted(set(blocked)),"writes":writes,"visible_text":(await page.locator("body").inner_text())[:400]}
        print("LIVING_HOMEPAGE_FAILURE",json.dumps(result),flush=True)
        return result
    finally:await context.close()
async def main():
    rows=[]
    async with async_playwright() as p:
        for engine in ("chromium","webkit"):
            browser=await getattr(p,engine).launch()
            try:rows.append(await check(browser,engine))
            finally:await browser.close()
    Path("living-homepage.json").write_text(json.dumps(rows,indent=2))
    assert len(rows)==2 and not any(r.get("failed") for r in rows), "Homepage acceptance failed; see both-engine evidence"
asyncio.run(main())
