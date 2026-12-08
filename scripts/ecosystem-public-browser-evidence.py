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
    # Public feature entry points: no forms submitted, login, writes or private workspace access.
    "authority-orqevia-walkthrough": "https://authority-engine-app.vercel.app/orqevia",
    "authority-verification": "https://authority-engine-app.vercel.app/verification-centre.html",
    "authority-professional-brief": "https://authority-engine-app.vercel.app/professional-brief.html",
    "portal-observatory": "https://the-portal-ten.vercel.app/observatory.html",
    "living-worlds-practice": "https://living-worlds-andrew-lam-singapore.vercel.app/tabletop/practice",
    "sky-research": "https://sky-tablet.vercel.app/research/index.html",
    "maxwell-workload": "https://maxwell-operations-toolkit.vercel.app/workload.html",
    # Anonymous GitHub landing pages (profile plus nine in-scope repositories).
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
}
# Owner-approved scope boundary, 2026-12-05: historical school coursework
# is not an active product and is intentionally not contacted or release-gated.
# Prior failed observations remain public, not converted into passing results.
EXCLUDED_COURSEWORK = {
    "repository": "lam-flask-portfolio",
    "destinations": ["lam-flask-portfolio", "flask-login", "github-flask"],
    "reason": "Historical school assignment; owner directed preservation without remediation",
    "prior_evidence": "https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47496635504",
    "prior_known_findings": "Four homepage color-contrast failures; live stylesheet differs from reviewed source",
    "status": "EXCLUDED_NOT_PASSED",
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


async def capture(browser, engine, version, name, url, width, height, axe_source, scheme):
    context = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1, color_scheme=scheme,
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
              "viewport": [width, height], "requested_color_scheme": scheme, "observed_at_utc": datetime.now(timezone.utc).isoformat()}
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
        # Inventory actionable controls without executing unknown handlers or writes.
        # This is discovery evidence, not a claim of successful interaction.
        controls = await page.evaluate("""() => {
          const visible = e => !!e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
          return [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab]')].map((e, index) => {
            const rect = e.getBoundingClientRect();
            const href = e.getAttribute('href');
            let fragment = null;
            if (href && href.startsWith('#') && href.length > 1) {
              try { fragment = !!document.getElementById(decodeURIComponent(href.slice(1))); } catch { fragment = false; }
            }
            const label = (e.getAttribute('aria-label') || e.innerText || e.getAttribute('title') || e.getAttribute('placeholder') || '').trim().slice(0,160);
            return {index, tag:e.tagName.toLowerCase(), role:e.getAttribute('role'), label,
              href, visible:visible(e), disabled:e.matches(':disabled,[aria-disabled=true]'),
              width:Math.round(rect.width), height:Math.round(rect.height),
              same_page_fragment_present:fragment, interaction_status:'not_exercised'};
          });
        }""")
        inventory_name = f"{name}-{engine}-{width}-{scheme}-controls.json"
        (OUT / inventory_name).write_text(json.dumps(controls, indent=2), encoding="utf-8")
        result["control_inventory"] = inventory_name
        result["control_count"] = len(controls)
        result["visible_control_count"] = sum(c["visible"] for c in controls)
        result["missing_fragment_candidates"] = sum(c["visible"] and c["same_page_fragment_present"] is False for c in controls)
        # Computed typography: text-bearing elements only, with effective CSS pixels.
        # Record initial DOM state, not a manual readability or zoom certification.
        typography = await page.evaluate("""() => {
          const round = n => Math.round(n * 100) / 100;
          const visible = e => {
            const r=e.getBoundingClientRect(), c=getComputedStyle(e);
            return r.width>0 && r.height>0 && c.visibility==='visible' &&
              !e.closest('[hidden],[inert],.sr-only,.visually-hidden') &&
              !(r.width<=1 && r.height<=1) && c.opacity!=='0';
          };
          const directText=e=>[...e.childNodes].some(n=>n.nodeType===Node.TEXT_NODE && n.textContent.trim());
          const textInput=e=>e.matches('textarea,select,input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]):not([type=image])');
          const entries = [...document.querySelectorAll('body *')].filter(e => {
            if (!visible(e) || e.closest('svg,script,style,noscript,[aria-hidden=true]')) return false;
            return directText(e) || textInput(e) || e.matches('button');
          }).map(e => {
            const c = getComputedStyle(e), size = parseFloat(c.fontSize), line = parseFloat(c.lineHeight);
            const functional = !!e.closest('a[href],button,input,select,textarea,summary,[role=button],[role=tab],[role=link],label');
            const rect = e.getBoundingClientRect();
            const textBearing=directText(e)||textInput(e);
            return {tag:e.tagName.toLowerCase(), text_bearing:textBearing, wrapper_only:!textBearing, id:e.id || null, class_name:typeof e.className === 'string' ? e.className.slice(0,160) : '',
              role:e.getAttribute('role'), font_px:round(size), line_height:c.lineHeight,
              line_height_ratio:Number.isFinite(line) && size ? round(line/size) : null,
              font_family:c.fontFamily, font_weight:c.fontWeight, letter_spacing:c.letterSpacing,
              color:c.color, background_color:c.backgroundColor, border_color:c.borderColor,
              outline_color:c.outlineColor, outline_style:c.outlineStyle,
              opacity:c.opacity, background_image_present:c.backgroundImage !== 'none',
              ancestor_backgrounds:(() => {
                const values = [];
                for (let p=e.parentElement; p; p=p.parentElement) {
                  const a=getComputedStyle(p);
                  if (a.backgroundColor !== 'rgba(0, 0, 0, 0)' || a.backgroundImage !== 'none' || a.opacity !== '1') {
                    values.push({color:a.backgroundColor,image_present:a.backgroundImage !== 'none',opacity:a.opacity});
                  }
                }
                return values;
              })(),
              functional, width:round(rect.width), height:round(rect.height),
              below_12:textBearing && size<12, below_14:textBearing && size<14, functional_below_14:textBearing && functional && size<14};
          });
          return {root_font_px:parseFloat(getComputedStyle(document.documentElement).fontSize),
            device_pixel_ratio:devicePixelRatio, document_language:document.documentElement.lang,
            color_scheme:getComputedStyle(document.documentElement).colorScheme,
            entries};
        }""")
        typography_name = f"{name}-{engine}-{width}-{scheme}-typography.json"
        (OUT / typography_name).write_text(json.dumps(typography, indent=2), encoding="utf-8")
        entries = typography["entries"]
        result["typography_inventory"] = typography_name
        result["typography_text_elements"] = sum(e["text_bearing"] for e in entries)
        result["typography_wrapper_observations"] = sum(e["wrapper_only"] for e in entries)
        result["typography_below_12"] = sum(e["below_12"] for e in entries)
        result["typography_functional_below_14"] = sum(e["functional_below_14"] for e in entries)
        result["computed_foreground_colors"] = sorted({e["color"] for e in entries})
        result["computed_background_colors"] = sorted({e["background_color"] for e in entries})
        timing = await page.evaluate("""() => {
          const n = performance.getEntriesByType('navigation')[0];
          return n ? {dom_content_loaded_ms: Math.round(n.domContentLoadedEventEnd),
                      load_event_ms: n.loadEventEnd ? Math.round(n.loadEventEnd) : null,
                      response_start_ms: Math.round(n.responseStart)} : null;
        }""")
        filename = f"{name}-{engine}-{width}-{scheme}.png"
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
                        for scheme in (("light",) if name.startswith("github-") else ("light", "dark")):
                            result = await capture(browser, engine, browser.version, name, url, width, height, axe_source, scheme)
                            results.append(result)
                            print("ECOSYSTEM_BROWSER", json.dumps(result, ensure_ascii=True), flush=True)
            finally:
                await browser.close()
    report = {
        "scope": "Anonymous public entry-point render only (active product and GitHub pages; historical Flask coursework explicitly excluded), two engines and two emulated viewports; product pages in light and dark OS preference, GitHub in light preference. Same-origin read requests only plus explicit GitHub static asset hosts. Four selected synthetic local journeys, no authenticated flows, live writes, exhaustive interaction, WCAG conformance, commercial outcomes, physical-device certification or uptime guarantee.",
        "passed": sum(r["passed"] for r in results), "total": len(results), "results": results,
        "excluded_coursework": EXCLUDED_COURSEWORK,
        "control_inventory_scope": "Initial rendered DOM; records controls, target dimensions and missing fragment candidates. Not click acceptance. Dynamic states and external targets require separate verification.",
        "control_inventory_observations": sum(r.get("control_count", 0) for r in results),
        "typography_scope": "Computed CSS font sizes and line-height on initial visible direct text and text inputs; wrapper-only buttons are recorded separately, not counted as visible labels. Thresholds are review candidates, not WCAG pass/fail. No text values recorded. Dynamic states and zoom require separate tests.",
        "typography_text_observations": sum(r.get("typography_text_elements", 0) for r in results),
        "typography_below_12_observations": sum(r.get("typography_below_12", 0) for r in results),
        "typography_functional_below_14_observations": sum(r.get("typography_functional_below_14", 0) for r in results),
        "github_accessibility_scope": "Informational; GitHub-hosted UI and CSP are outside product ownership",
        "journey_passed": sum(r.get("journey_passed", False) for r in results),
        "journey_total_expected": 32,
        "product_accessibility_passed": sum(r.get("accessibility_passed", False) for r in results if not r["project"].startswith("github-")),
        "product_accessibility_total": sum(not r["project"].startswith("github-") for r in results),
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ECOSYSTEM_SUMMARY", report["passed"], "/", report["total"], flush=True)
    print("PRODUCT_ACCESSIBILITY_SUMMARY", report["product_accessibility_passed"], "/", report["product_accessibility_total"], flush=True)
    print("COURSEWORK_EXCLUDED", json.dumps(EXCLUDED_COURSEWORK, ensure_ascii=True), flush=True)
    print("SYNTHETIC_JOURNEY_SUMMARY", report["journey_passed"], "/", report["journey_total_expected"], flush=True)
    # Fixed expected coverage prevents silently dropping any active destination.
    if (report["total"] != 152 or report["passed"] != 152
            or report["product_accessibility_total"] != 112
            or report["product_accessibility_passed"] != 112
            or report["journey_passed"] != report["journey_total_expected"]):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
