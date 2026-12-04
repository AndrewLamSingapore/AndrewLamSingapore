"""Read-only public browser evidence across eight independently hosted destinations."""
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
}
OUT = Path("ecosystem-public-evidence")


async def capture(browser, engine, version, name, url, width, height):
    context = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=1, color_scheme="light",
        reduced_motion="reduce", service_workers="block", accept_downloads=False,
    )
    host = urlsplit(url).netloc

    async def read_only(route):
        request = route.request
        u = urlsplit(request.url)
        if u.scheme != "https" or u.netloc != host or request.method not in ("GET", "HEAD", "OPTIONS"):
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
        filename = f"{name}-{engine}-{width}.png"
        await page.screenshot(path=OUT / filename, animations="disabled", timeout=15000)
        result.update(
            status=response.status if response else None, final_url=page.url,
            title=title, visible_text_characters=len(text.strip()), overflow_px=overflow,
            javascript_errors=list(errors), screenshot=filename,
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
    except Exception as exc:
        result["passed"] = False
        result["error"] = str(exc)[:400]
    finally:
        await context.close()
    return result


async def main():
    OUT.mkdir(exist_ok=True)
    results = []
    async with async_playwright() as p:
        for engine in ("chromium", "webkit"):
            browser = await getattr(p, engine).launch()
            try:
                for name, url in DESTINATIONS.items():
                    for width, height in ((390, 844), (1440, 900)):
                        result = await capture(browser, engine, browser.version, name, url, width, height)
                        results.append(result)
                        print("ECOSYSTEM_BROWSER", json.dumps(result, ensure_ascii=True), flush=True)
            finally:
                await browser.close()
    report = {
        "scope": "Public homepage render only, two engines and two emulated viewports. Same-origin read requests only; third-party content blocked. No authenticated flows, commercial outcomes, physical-device certification or uptime guarantee.",
        "passed": sum(r["passed"] for r in results), "total": len(results), "results": results,
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ECOSYSTEM_SUMMARY", report["passed"], "/", report["total"], flush=True)
    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
