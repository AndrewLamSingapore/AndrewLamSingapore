"""Read-only anonymous public entry-point and GitHub landing-page observations."""
import asyncio
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from playwright.async_api import async_playwright

DESTINATIONS = {
    "authority-engine": "https://authority-engine-app.vercel.app/",
    "velyqua": "https://velyqua.vercel.app/",
    "velyqua-website": "https://velyqua-website.vercel.app/",
    "the-portal": "https://the-portal-ten.vercel.app/",
    "living-worlds": "https://living-worlds-andrew-lam-singapore.vercel.app/",
    "sky-tablet": "https://sky-tablet.vercel.app/",
    "maxwell-operations-toolkit": "https://maxwell-operations-toolkit.vercel.app/",
    "lam-flask-portfolio": "https://lamportfolio.pythonanywhere.com/",
    # Public feature entry points: no forms submitted, login, writes or private workspace access.
    "authority-orqevia-walkthrough": "https://authority-engine-app.vercel.app/orqevia",
    "authority-verification": "https://authority-engine-app.vercel.app/verification-centre.html",
    "authority-professional-brief": "https://authority-engine-app.vercel.app/professional-brief.html",
    "portal-observatory": "https://the-portal-ten.vercel.app/observatory.html",
    "living-worlds-practice": "https://living-worlds-andrew-lam-singapore.vercel.app/tabletop/practice",
    "sky-research": "https://sky-tablet.vercel.app/research/index.html",
    "maxwell-workload": "https://maxwell-operations-toolkit.vercel.app/workload.html",
    "flask-login": "https://lamportfolio.pythonanywhere.com/login",
    # Anonymous GitHub landing pages (profile plus all ten repositories).
    "github-profile": "https://github.com/AndrewLamSingapore",
    "github-profile-source": "https://github.com/AndrewLamSingapore/AndrewLamSingapore",
    "github-authority-engine": "https://github.com/AndrewLamSingapore/authority-engine",
    "github-orqevia": "https://github.com/AndrewLamSingapore/orqevia",
    "github-velyqua": "https://github.com/AndrewLamSingapore/velyqua",
    "github-velyqua-website": "https://github.com/AndrewLamSingapore/velyqua-website",
    "github-the-portal": "https://github.com/AndrewLamSingapore/the-portal",
    "github-living-worlds": "https://github.com/AndrewLamSingapore/living-worlds",
    "github-sky-tablet": "https://github.com/AndrewLamSingapore/sky-tablet",
    "github-maxwell": "https://github.com/AndrewLamSingapore/maxwell-operations-toolkit",
    "github-flask": "https://github.com/AndrewLamSingapore/lam-flask-portfolio",
}
OUT = Path("ecosystem-public-evidence")
AXE_PATH = Path("/tmp/qa-axe/node_modules/axe-core/axe.min.js")
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


async def local_journey(page, name):
    """Only known synthetic browser controls; never submit live data or authenticate."""
    if name == "maxwell-workload":
        result = page.locator("#workload-result")
        await result.wait_for(state="visible")
        assert "Estimated worker-hours:" in await result.inner_text()
        before = await result.inner_text()
        await page.locator('input[name="crew"]').fill("8")
        assert await result.inner_text() != before
        await page.locator('input[name="skus"]').fill("801")
        assert "SKU count cannot exceed carton count" in await result.inner_text()
        await page.locator('input[name="skus"]').fill("20")
        assert "Estimated worker-hours:" in await result.inner_text()
        return "workload valid change, invalid input, recovery"
    if name == "portal-observatory":
        demo = page.locator("#comparisonDemo")
        output = demo.get_by_role("status")
        await output.wait_for(state="visible")
        assert "2/2 qualified tests" in await output.inner_text()
        await demo.locator("select").select_option("missing")
        assert "1/2 qualified tests" in await output.inner_text()
        await demo.locator("select").select_option("fall")
        assert "HYP-B: 2 matches, 0 mismatches" in await demo.inner_text()
        return "synthetic hypothesis missing observation and recovery"
    if name == "sky-tablet":
        radius = page.locator("#radius")
        await radius.wait_for(state="visible")
        before = await radius.inner_text()
        await page.locator("#scale").fill("40000")
        assert await radius.inner_text() != before
        await page.locator("#scale").fill("0")
        assert "Enter valid positive values" in await page.locator("#error").inner_text()
        await page.locator("#scale").fill("43200")
        assert await radius.inner_text() == before
        return "geometry valid change, invalid input, recovery"
    if name == "living-worlds-practice":
        await page.get_by_role("button", name="Start practice", exact=True).click(timeout=10000)
        await page.get_by_role("button", name="Practice underway", exact=True).wait_for()
        end_turn = page.get_by_role("button", name="End turn / Nightfall", exact=True)
        restart = page.get_by_role("button", name="Restart after ending", exact=True)
        for _ in range(3):
            await end_turn.click(timeout=10000)
        assert await restart.is_enabled()
        await restart.click(timeout=10000)
        assert await end_turn.is_enabled()
        return "disposable tabletop start, defeat, restart"
    return None


async def capture(browser, engine, version, name, url, width, height, axe_source):
    context = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1, color_scheme="light",
        reduced_motion="reduce", service_workers="block", accept_downloads=False,
    )
    host = urlsplit(url).netloc
    # GitHub landing pages need their own public static assets for rendering.
    static_hosts = {"github.githubassets.com", "avatars.githubusercontent.com", "raw.githubusercontent.com"} if host == "github.com" else set()
    allowed_hosts = {host} | static_hosts
    axe_url = f"https://{host}/__ecosystem_axe_fixture.js"
    blocked = []

    async def read_only(route):
        request = route.request
        u = urlsplit(request.url)
        if request.url == axe_url and request.method == "GET":
            await route.fulfill(status=200, content_type="application/javascript", body=axe_source)
            return
        if u.scheme != "https" or u.netloc not in allowed_hosts or request.method not in ("GET", "HEAD", "OPTIONS"):
            blocked.append({"host": u.netloc, "method": request.method})
            await route.abort()
        else:
            await route.continue_()

    await context.route("**/*", read_only)
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)[:300]))
    result = {"project": name, "url": url, "engine": engine, "browser_version": version,
              "viewport": [width, height], "observed_at_utc": datetime.now(timezone.utc).isoformat()}
    try:
        response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.locator("body").wait_for(state="visible", timeout=15000)
        await page.wait_for_timeout(1000)
        text = await page.locator("body").inner_text(timeout=10000)
        title = await page.title()
        overflow = await page.evaluate("() => Math.max(0, document.documentElement.scrollWidth-innerWidth)")
        # Diagnostic metrics are not a WCAG conformance result.
        structure = await page.evaluate("""() => {
          const visible = e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length);
          const headings = [...document.querySelectorAll('h1')].filter(visible);
          const images = [...document.querySelectorAll('img')].filter(visible);
          return {
            document_language: document.documentElement.lang,
            visible_h1: headings.map(e => e.innerText.trim()).slice(0, 5),
            missing_img_alt: images.filter(e => !e.hasAttribute('alt')).length,
            visible_main_count: [...document.querySelectorAll('main,[role=main]')].filter(visible).length
          };
        }""")
        timing = await page.evaluate("""() => {
          const n = performance.getEntriesByType('navigation')[0];
          return n ? {dom_content_loaded_ms: Math.round(n.domContentLoadedEventEnd),
                      load_event_ms: n.loadEventEnd ? Math.round(n.loadEventEnd) : null,
                      response_start_ms: Math.round(n.responseStart)} : null;
        }""")
        filename = f"{name}-{engine}-{width}.png"
        await page.screenshot(path=OUT / filename, animations="disabled", timeout=15000)
        result.update(
            status=response.status if response else None, final_url=page.url,
            title=title, visible_text_characters=len(text.strip()), overflow_px=overflow,
            javascript_errors=list(errors), structure=structure, timing=timing, blocked_requests=len(blocked),
            blocked_hosts=sorted({item["host"] for item in blocked}), screenshot=filename,
            screenshot_sha256=hashlib.sha256((OUT / filename).read_bytes()).hexdigest(),
        )
        result["passed"] = bool(response and response.status == 200 and urlsplit(page.url).netloc == host
                                and title.strip() and len(text.strip()) >= 50 and overflow <= 1 and not errors)
        # Do not infer a deployment revision from source HEAD or the URL.
        if name == "authority-engine":
            health = await context.request.get(url + "api/health", timeout=15000)
            if health.status == 200:
                revision = (await health.json()).get("revision")
                if isinstance(revision, str) and len(revision) == 40 and all(c in "0123456789abcdef" for c in revision):
                    result["reported_revision"] = revision
        # Verify the exact public stylesheet, not just the repository version.
        if name == "lam-flask-portfolio":
            diagnostic = {"expected_source_revision": "7b6c4abb82cb4a287ca6caea04215125106c631b",
                          "expected_git_blob": "b858ab7bf388a5590aa66dbae40afda22b16d2dc"}
            try:
                css = await context.request.get(
                    "https://lamportfolio.pythonanywhere.com/static/css/styles.css",
                    headers={"Cache-Control": "no-cache"}, max_redirects=0, timeout=15000)
                body = await css.body()
                diagnostic.update(status=css.status, bytes=len(body),
                                  content_type=css.headers.get("content-type"),
                                  git_blob=hashlib.sha1(f"blob {len(body)}\0".encode() + body).hexdigest(),
                                  sha256=hashlib.sha256(body).hexdigest())
                diagnostic["matches_reviewed_source"] = (
                    css.status == 200 and diagnostic["git_blob"] == diagnostic["expected_git_blob"])
                diagnostic["computed_styles"] = await page.evaluate("""() =>
                  [...document.querySelectorAll('.fake-button, .dark-eyebrow.eyebrow')].map(e => ({
                    selector: e.className, foreground: getComputedStyle(e).color,
                    background: getComputedStyle(e).backgroundColor
                  }))""")
            except Exception as exc:
                diagnostic["error"] = str(exc)[:300]
            result["flask_stylesheet_diagnostic"] = diagnostic
        # Preserve the render result even if the separate accessibility probe fails.
        # GitHub owns its surrounding UI; record findings there without claiming we can fix them.
        result["accessibility_scope"] = "github-hosted" if host == "github.com" else "product"
        result["render_passed"] = result["passed"]
        try:
            await page.add_script_tag(url=axe_url)
            findings = await page.evaluate("""async tags => {
              const r = await axe.run(document, {runOnly: {type: 'tag', values: tags}});
              return {
                violations: r.violations.map(v => ({
                  id: v.id, impact: v.impact, count: v.nodes.length,
                  targets: v.nodes.slice(0,10).map(n => n.target)
                })),
                incomplete: r.incomplete.map(v => ({id: v.id, count: v.nodes.length})),
                passed_rules: r.passes.length
              };
            }""", AXE_TAGS)
            result["accessibility"] = findings
            result["accessibility_passed"] = not findings["violations"]
        except Exception as exc:
            result["accessibility_passed"] = False
            result["accessibility_error"] = str(exc)[:300]
        journey = await local_journey(page, name)
        if journey is not None:
            result["local_journey"] = journey
            result["journey_passed"] = not errors
            result["passed"] = result["passed"] and result["journey_passed"]
        result["javascript_errors"] = list(errors)
        result["blocked_requests"] = len(blocked)
        result["blocked_hosts"] = sorted({item["host"] for item in blocked})
    except Exception as exc:
        result["passed"] = False
        result["error"] = str(exc)[:400]
    finally:
        await context.close()
    return result


async def main():
    OUT.mkdir(exist_ok=True)
    results = []
    axe_source = AXE_PATH.read_text(encoding="utf-8")
    async with async_playwright() as p:
        for engine in ("chromium", "webkit"):
            browser = await getattr(p, engine).launch()
            try:
                for name, url in DESTINATIONS.items():
                    for width, height in ((390, 844), (1440, 900)):
                        result = await capture(browser, engine, browser.version, name, url, width, height, axe_source)
                        results.append(result)
                        print("ECOSYSTEM_BROWSER", json.dumps(result, ensure_ascii=True), flush=True)
            finally:
                await browser.close()
    report = {
        "scope": "Anonymous public entry-point render only (product and GitHub pages), two engines and two emulated viewports. Same-origin read requests only plus explicit GitHub static asset hosts. Four selected synthetic local journeys, no authenticated flows, live writes, exhaustive interaction, WCAG conformance, commercial outcomes, physical-device certification or uptime guarantee.",
        "passed": sum(r["passed"] for r in results), "total": len(results), "results": results,
        "product_accessibility_passed": sum(r.get("accessibility_passed", False) for r in results if not r["project"].startswith("github-")),
        "product_accessibility_total": sum(not r["project"].startswith("github-") for r in results),
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ECOSYSTEM_SUMMARY", report["passed"], "/", report["total"], flush=True)
    print("PRODUCT_ACCESSIBILITY_SUMMARY", report["product_accessibility_passed"], "/", report["product_accessibility_total"], flush=True)
    if report["passed"] != report["total"] or report["product_accessibility_passed"] != report["product_accessibility_total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
