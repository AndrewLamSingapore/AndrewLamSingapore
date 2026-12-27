"""Read-only anonymous public entry-point and GitHub landing-page observations."""
import asyncio
import hashlib
import json
import re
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
    "portal-local-discovery": "https://the-portal-ten.vercel.app/local-discovery",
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
    if name == "velyqua-website":
        lab = page.locator("#evidence-coverage")
        output = lab.get_by_role("status")
        await output.wait_for(state="visible")
        assert "4 / 4 recent records" in await output.inner_text()
        oxygen = lab.get_by_label("Dissolved oxygen availability")
        temperature = lab.get_by_label("Temperature availability")
        await oxygen.select_option("missing")
        await temperature.select_option("stale")
        assert "2 / 4 recent records" in await output.inner_text()
        assert "1 stale · 1 missing" in await output.inner_text()
        await oxygen.select_option("recent")
        await temperature.select_option("recent")
        assert "4 / 4 recent records" in await output.inner_text()
        return "fictional evidence coverage, missing and stale records, recovery"
    if name == "portal-local-discovery":
        seed = page.locator("#seed")
        output = page.locator("#local-status")
        results = page.locator("#local-results")
        submit = page.get_by_role("button", name="Build local discovery plan", exact=True)
        export = page.locator("#local-export")
        await submit.wait_for(state="visible")
        assert await export.is_disabled()
        await seed.fill("")
        await submit.click()
        assert not await seed.evaluate("e => e.validity.valid")
        assert await export.is_disabled()
        await seed.fill("How could a city reduce water waste?")
        await submit.click()
        await results.locator("article").first.wait_for(state="visible")
        assert await results.locator("article").count() == 3
        assert "Model calls: 0. Archive matches: 0" in await output.inner_text()
        assert await export.is_enabled()
        before = await results.inner_text()
        await seed.fill("How could a school reduce food waste?")
        await submit.click()
        assert await results.locator("article").count() == 3
        assert await results.inner_text() != before
        assert "Model calls: 0. Archive matches: 0" in await output.inner_text()
        return "local discovery empty-input validation, three hypotheses, changed input"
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
        start = page.get_by_role("button", name="Start practice", exact=True)
        end_turn = page.get_by_role("button", name="End turn / Nightfall", exact=True)
        restart = page.get_by_role("button", name="Restart after ending", exact=True)
        badge = page.locator("#statusBadge")
        assert "Ready to start" in await badge.inner_text()
        await start.click(timeout=10000)
        # Practice hides its start button once active; verify the playable state,
        # not the hidden button's replacement text.
        await start.wait_for(state="hidden", timeout=10000)
        await end_turn.wait_for(state="visible", timeout=10000)
        assert "The quest is underway" in await badge.inner_text()
        for _ in range(3):
            await end_turn.click(timeout=10000)
        await restart.wait_for(state="visible", timeout=10000)
        assert "Defeat" in await badge.inner_text()
        assert await restart.is_enabled()
        await restart.click(timeout=10000)
        await end_turn.wait_for(state="visible", timeout=10000)
        assert await restart.is_hidden()
        assert await end_turn.is_enabled()
        assert "The quest is underway" in await badge.inner_text()
        return "disposable tabletop start, defeat, restart"
    return None


CONTROL_SELECTOR = "a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab]"
PUBLIC_DESTINATIONS = {v.rstrip("/") for v in DESTINATIONS.values()}
LINK_CHECKS = {}


async def classify_accessible_name(loc, entry):
    # DOM text is not the accessible name. Keep browser-produced evidence,
    # and distinguish a named control from a genuinely unresolved name.
    entry["name_review_required"] = True
    try:
        snapshot = await loc.aria_snapshot(timeout=1000)
        entry["accessible_snapshot"] = snapshot[:300]
        if re.match(r'^\s*-\s+[\w-]+\s+"(?:[^"\\]|\\.)+"', snapshot):
            entry["accessible_name_observed"] = True
            entry["name_review_required"] = False
    except Exception as exc:
        entry["accessible_snapshot_error"] = str(exc)[-500:]


async def inspect_interactions(page, context, controls, name):
    """Exercise safe native interactions; do not activate unknown handlers or forms.

    Trial clicks test actionability only, not behavior. Native fragment navigation
    and details disclosure are exercised and restored. Known public HTTPS
    destinations receive a read-only HTTP probe without following redirects.
    No claims are made about untested dynamic or third-party controls.
    """
    if name.startswith("github-"):
        return {"scope": "GitHub-owned UI; inventory only", "counts": {"github_hosted": len(controls)}}
    counts = {}
    def count(key):
        counts[key] = counts.get(key, 0) + 1

    for c in controls:
        if c["state_reason"]:
            c["interaction_status"] = "deferred_" + c["state_reason"]
            count(c["interaction_status"])
            continue
        if c["keyboard_skip"]:
            # Real Tab/Enter sequence in a fresh document is performed separately.
            c["interaction_status"] = "keyboard_skip_requires_separate_test"
            count(c["interaction_status"])
            continue
        if not c["visible"] or c["disabled"]:
            c["interaction_status"] = "hidden_or_disabled"
            count(c["interaction_status"])
            continue
        loc = page.locator(CONTROL_SELECTOR).nth(c["index"])
        try:
            # A preceding disclosure may change DOM indices; reject mismatches
            # rather than inadvertently interacting with a different control.
            actual = await loc.evaluate("""e => ({
                tag:e.tagName.toLowerCase(), href:e.getAttribute('href'),
                label:(e.getAttribute('aria-label')||e.innerText||e.getAttribute('title')||e.getAttribute('placeholder')||'').trim().slice(0,160)
            })""", timeout=1000)
            if any(actual[k] != c[k] for k in ("tag", "href", "label")):
                c["interaction_status"] = "state_changed_reinventory_required"
                count(c["interaction_status"])
                continue
            await loc.click(trial=True, timeout=1200)
            c["actionability"] = "passed"
        except Exception as exc:
            c["interaction_status"] = "actionability_failed"
            c["diagnostic"] = str(exc)[-1200:]
            count(c["interaction_status"])
            continue
        c["interaction_status"] = "actionable_behavior_unverified"
        if not c["label"]:
            await classify_accessible_name(loc, c)
            count("exposed_name_review_required" if c["name_review_required"] else "accessible_name_observed")
        try:
            kind = await loc.evaluate("""e => ({
                nativeSummary:e.tagName==='SUMMARY' && e.parentElement?.tagName==='DETAILS' && !e.hasAttribute('onclick'),
                nativeFragment:e.tagName==='A' && (e.getAttribute('href')||'').startsWith('#') && !e.hasAttribute('target') && !e.hasAttribute('download') && !e.hasAttribute('onclick'),
                resolvedHref:e.tagName==='A'?e.href:null
            })""")
            if kind["nativeSummary"]:
                before = await loc.evaluate("e => e.parentElement.open")
                await loc.click(timeout=1500)
                after = await loc.evaluate("e => e.parentElement.open")
                if after == before:
                    raise AssertionError("details did not toggle")
                await loc.click(timeout=1500)
                if await loc.evaluate("e => e.parentElement.open") != before:
                    raise AssertionError("details did not restore")
                c["interaction_status"] = "native_disclosure_passed"
            elif kind["nativeFragment"] and c["same_page_fragment_present"] is True:
                original = page.url
                await loc.click(timeout=1500)
                expected = urlsplit(kind["resolvedHref"]).fragment
                if urlsplit(page.url).fragment != expected:
                    raise AssertionError("fragment navigation did not reach expected hash")
                c["interaction_status"] = "native_fragment_passed"
                await page.evaluate("url => history.replaceState(history.state, '', url)", original)
            elif kind["resolvedHref"] and kind["resolvedHref"].rstrip("/") in PUBLIC_DESTINATIONS:
                target = kind["resolvedHref"]
                if target not in LINK_CHECKS:
                    response = await context.request.get(target, max_redirects=0, timeout=10000)
                    LINK_CHECKS[target] = response.status
                    await response.dispose()
                c["destination_http_status"] = LINK_CHECKS[target]
                c["interaction_status"] = "destination_reachable_click_unverified" if 200 <= LINK_CHECKS[target] < 300 else "destination_response_requires_review"
        except Exception as exc:
            c["interaction_status"] = "safe_interaction_requires_review"
            c["diagnostic"] = str(exc)[-1200:]
        count(c["interaction_status"])
    await page.evaluate("() => window.scrollTo(0,0)")
    return {"scope": "Initial product DOM; trial actionability, native disclosure/fragment clicks and allowlisted destination HTTP probes; not exhaustive behavior certification", "counts": counts}


async def inspect_stateful_controls(page, name, url, controls):
    """Exercise real keyboard skip links, native details states and known public drawer.

    Never activate arbitrary buttons, submit forms, or mark deferred states passed.
    Each state gets separate evidence and failures are retained.
    """
    evidence = []
    async def record(kind, subject, action):
        item = {"kind": kind, "subject": subject, "passed": False}
        try:
            item["details"] = await action()
            item["passed"] = True
        except Exception as exc:
            item["error"] = str(exc)[-1600:]
        evidence.append(item)

    async def reset():
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(1000)
        await wait_for_public_archive(page, name)

    for c in controls:
        if not c["keyboard_skip"] or c["state_reason"]:
            continue
        async def skip():
            await reset()
            link = page.locator(CONTROL_SELECTOR).nth(c["index"])
            assert await link.get_attribute("href") == c["href"], "skip locator changed"
            assert c["same_page_fragment_present"], "skip target absent"
            for step in range(40):
                await page.keyboard.press("Tab")
                if await link.evaluate("e => e === document.activeElement"):
                    assert await link.is_visible(), "focused skip link not visible"
                    assert await link.evaluate("""e => {const r=e.getBoundingClientRect();return r.bottom>0&&r.right>0&&r.top<innerHeight&&r.left<innerWidth}"""), "focused skip link outside viewport"
                    await page.keyboard.press("Enter")
                    await page.wait_for_function("hash => location.hash === hash", arg=c["href"], timeout=3000)
                    focus_inside = await page.evaluate("""hash => {
                        const target = document.getElementById(decodeURIComponent(hash.slice(1)));
                        return !!target && target.contains(document.activeElement);
                    }""", c["href"])
                    if not focus_inside:
                        await page.keyboard.press("Tab")
                        focus_inside = await page.evaluate("""hash => {
                            const target = document.getElementById(decodeURIComponent(hash.slice(1)));
                            return !!target && target.contains(document.activeElement);
                        }""", c["href"])
                    assert focus_inside, "keyboard skip did not advance focus into destination"
                    return {"tabs":step+1, "hash":c["href"], "target_focus":await page.evaluate("document.activeElement?.id || null"), "focus_inside_target":True}
            raise AssertionError("skip link not reachable within 40 real Tab presses")
        await record("keyboard_skip", c["content_label"], skip)

    await reset()
    # Test each native disclosure in its actual reachable state, recursively.
    async def visit_details(detail, depth=0):
        if depth > 12:
            evidence.append({"kind":"native_details","passed":False,"error":"nesting limit exceeded"})
            return
        summary = detail.locator(":scope > summary").first
        if not await summary.count() or not await summary.is_visible():
            evidence.append({"kind":"native_details","passed":False,"error":"summary absent or not visible; state requires review"})
            return
        label = (await summary.inner_text())[:160]
        before = await detail.evaluate("e => e.open")
        async def opened():
            if not before:
                await summary.click(timeout=3000)
            assert await detail.evaluate("e => e.open"), "details failed to open"
            children = detail.locator(CONTROL_SELECTOR)
            observations = []
            for i in range(await children.count()):
                child = children.nth(i)
                # Descendants of nested details are exercised recursively.
                same = await child.evaluate("(e, d) => e.closest('details') === d", await detail.element_handle())
                if not same or await child.evaluate("e => e.tagName==='SUMMARY'"):
                    continue
                entry = await child.evaluate("""e => ({label:(e.getAttribute('aria-label')||e.innerText||e.getAttribute('title')||'').trim().slice(0,160),href:e.getAttribute('href'),tag:e.tagName.toLowerCase()})""")
                if not await child.is_visible() or await child.evaluate("e => !!e.closest('[inert],[hidden],[aria-hidden=true]') || e.matches(':disabled,[aria-disabled=true]')"):
                    entry["status"] = "deferred_not_exposed"
                else:
                    if not entry["label"]:
                        await classify_accessible_name(child, entry)
                    try:
                        await child.click(trial=True, timeout=1500)
                        entry["status"] = "actionable_behavior_unverified"
                    except Exception as exc:
                        entry["status"] = "actionability_failed"
                        entry["error"] = str(exc)[-1200:]
                observations.append(entry)
            nested = detail.locator("details")
            for j in range(await nested.count()):
                child = nested.nth(j)
                if await child.evaluate("(e,d) => e.parentElement.closest('details') === d", await detail.element_handle()):
                    await visit_details(child, depth+1)
            return observations
        try:
            await record("native_details_open", label, opened)
        finally:
            async def restore():
                if await detail.evaluate("e => e.open") != before:
                    await summary.click(timeout=3000)
                assert await detail.evaluate("e => e.open") == before, "details did not restore"
                return {"open":before}
            await record("native_details_restore", label, restore)
    roots = page.locator("details")
    for i in range(await roots.count()):
        detail = roots.nth(i)
        if not await detail.evaluate("e => e.parentElement.closest('details') !== null") and await detail.evaluate("e => !e.closest('[inert],[hidden],[aria-hidden=true]')"):
            await visit_details(detail)

    if name in ("the-portal", "portal-observatory"):
        await reset()
        for href in ("/ai-biology", "/evidence-lab"):
            link = page.locator(".public-links").locator("a[href='"+href+"']")
            if not await link.count():
                continue
            async def nav():
                await link.click(trial=True, timeout=3000)
                # Actual same-origin GET navigation; no form or unknown handler.
                async with page.expect_navigation(wait_until="domcontentloaded", timeout=10000) as navigation:
                    await link.click(timeout=3000)
                response = await navigation.value
                assert response and response.status == 200, "navigation did not return HTTP 200"
                assert urlsplit(page.url).netloc == urlsplit(url).netloc
                assert urlsplit(page.url).path.rstrip("/") == href
                return {"destination":page.url}
            await record("portal_primary_navigation", href, nav)
            await reset()
    if name == "the-portal":
        async def drawer():
            opener = page.locator("#grid button[data-id]:visible").first
            await opener.wait_for(state="visible", timeout=10000)
            drawer = page.locator("#drawer")
            close = page.locator("#closeDrawer")
            assert await drawer.get_attribute("inert") is not None
            for mode in ("click", "escape"):
                await opener.click(timeout=3000)
                await close.wait_for(state="visible")
                assert await drawer.get_attribute("aria-hidden") == "false"
                assert await drawer.get_attribute("inert") is None
                assert await close.evaluate("e=>e===document.activeElement"), "drawer initial focus absent"
                if mode == "click":
                    await close.click(timeout=3000)
                else:
                    await page.keyboard.press("Escape")
                assert await drawer.get_attribute("aria-hidden") == "true"
                assert await drawer.get_attribute("inert") is not None
                assert await opener.evaluate("e=>e===document.activeElement"), "drawer focus not restored"
            return {"close_button":True,"escape":True,"focus_restored":True}
        await record("portal_drawer", "public archive card", drawer)
    # Keep disclosure diagnostics above. Unexpected disclosures fail explicitly.
    await reset()
    async def public_content_visibility():
        count = await page.locator("details").count()
        assert count == 0, f"{name}: {count} native disclosures require visibility review"
        return {"native_disclosures":count,"scope":"initial public content, not private or unavailable interactive states"}
    await record("public_content_visibility", name, public_content_visibility)
    # Consolidate the seven-site anonymous production acceptance contract
    # from authority-engine #350 into this canonical browser matrix.
    hubs = ("authority-engine", "the-portal", "living-worlds", "velyqua-website",
            "velyqua", "maxwell-operations-toolkit", "sky-tablet")
    if name in hubs:
        async def ecosystem_contract():
            if name == "authority-engine":
                for selector in ("#builds", "#repositories"):
                    await page.locator(selector).wait_for(state="visible", timeout=20000)
                # Authority Engine deliberately separates project context from
                # product qualification. Do not require direct product links in
                # the unqualified homepage ecosystem list.
                contexts = ("/portal", "/orqevia", "/velyqua", "/living-worlds",
                            "/sky-tablet", "/maxwell-excel")
                links = page.locator("#builds .v2-ecosystem-projects a")
                assert await links.count() == len(contexts), "Expected six project context links"
                for href in contexts:
                    link = links.and_(page.locator('a[href="'+href+'"]'))
                    assert await link.count() == 1 and await link.is_visible(), href
                    await link.click(trial=True, timeout=3000)
                    await link.focus()
                    assert await link.evaluate("e=>e===document.activeElement"), href
                assert await page.locator("#repositories .v2-repository-entry").count() == 10, "Expected ten repository profiles"
                assert "not necessarily fully qualified products or verified integrations" in await page.locator("#builds").inner_text()
                for target in hubs[1:]:
                    href = DESTINATIONS[target]
                    assert await page.locator('#builds a[href="'+href+'"]').count() == 0, "Unqualified direct ecosystem link: "+href
                    destination = page.locator('#repositories .v2-repository-entry a[href="'+href+'"]')
                    assert await destination.count() == 1 and await destination.is_visible(), "Missing visible repository destination: "+href
                    await destination.click(trial=True, timeout=3000)
                    await destination.focus()
                    assert await destination.evaluate("e=>e===document.activeElement"), href
                directory = page.locator('#builds a[href="#repositories"]')
                await directory.click()
                assert await page.evaluate("location.hash") == "#repositories"
                assert await page.locator("#repositories").is_visible()
                await reset()
                return {"project_context_links": list(contexts), "repository_profiles": 10,
                        "direct_repository_destinations": list(hubs[1:]), "qualification_boundary_visible": True}
            if name == "velyqua":
                links = page.get_by_role("link", name=re.compile(r"^Ecosystem\s*(↗)?$", re.I))
            else:
                links = page.locator('a[href="'+DESTINATIONS["authority-engine"]+'#builds"]').filter(has_text=re.compile("ecosystem", re.I))
            visible = links.and_(page.locator(":visible"))
            await visible.first.wait_for(state="visible", timeout=15000)
            await visible.first.click(trial=True, timeout=3000)
            return {"ecosystem_return_visible": True, "pointer_trial": True}
        await record("ecosystem_contract", name, ecosystem_contract)
    expected_navigation = {
        "authority-engine": (".v2-visible-header nav", ["/","/capstone","/#builds","/evidence","/insights","/about","/contact"]),
        "the-portal": (".public-more-links", ["/local-discovery","/#howToRead","/living","/inhabitants","https://github.com/AndrewLamSingapore/the-portal"]),
        "portal-observatory": (".public-more-links", ["/ai-biology","/living","https://github.com/AndrewLamSingapore/the-portal"]),
    }
    if name in expected_navigation:
        async def visible_navigation():
            selector, expected = expected_navigation[name]
            for href in expected:
                link = page.locator(selector).locator("a[href='"+href+"']")
                assert await link.count() == 1, href
                assert await link.is_visible() and (await link.inner_text()).strip(), href
                assert await link.evaluate("e => {const r=e.getBoundingClientRect();return r.left>=-1 && r.right<=innerWidth+1}"), href
                await link.click(trial=True, timeout=3000)
                await link.focus()
                assert await link.evaluate("e=>e===document.activeElement"), href
            if name == "authority-engine":
                assert await page.locator(".v2-visible-header .v2-menu-toggle").count() == 0
                assert await page.locator(selector).locator("a").count() == len(expected), "compact primary navigation must contain seven destinations"
                secondary = ["/cinematic","/public-browser-evidence.html","/portal","/orqevia","/velyqua","/living-worlds","/sky-tablet","/maxwell-excel"]
                # The compact header moves secondary destinations into the visible footer.
                # Retain coverage of each retired header destination and its keyboard/pointer actionability.
                for href in secondary:
                    link = page.locator(".v2-footer").locator("a[href='"+href+"']")
                    assert await link.count() == 1, href
                    assert await link.is_visible() and (await link.inner_text()).strip(), href
                    assert await link.evaluate("e => {const r=e.getBoundingClientRect();return r.left>=-1 && r.right<=innerWidth+1}"), href
                    await link.click(trial=True, timeout=3000)
                    await link.focus()
                    assert await link.evaluate("e=>e===document.activeElement"), href
                link = page.locator(selector).locator("a[href='/#builds']")
                await link.click()
                assert await page.locator("#builds").is_visible()
                assert await page.evaluate("location.hash") == "#builds"
                await reset()
                # Capstone has its own page; its historical home anchor remains
                # valid for existing inbound links.
                await page.locator(selector).locator("a[href='/capstone']").click()
                await page.wait_for_url("**/capstone", timeout=10000)
                await page.locator("main").get_by_role("heading", name=re.compile("SilverCare", re.I)).first.wait_for(state="visible", timeout=15000)
                await reset()
                assert await page.locator("#capstone").is_visible(), "Missing compatible capstone anchor"
                link = page.locator(".v2-footer a[href='/orqevia']")
                await link.focus()
                await page.keyboard.press("Enter")
                await page.wait_for_url("**/orqevia", timeout=10000)
                await reset()
                return {"visible_destinations":expected,"visible_secondary_destinations":secondary,"fragment_navigation":True,"keyboard_focus":True,"pointer_trial":True}
            return {"visible_destinations":expected,"keyboard_focus":True,"pointer_trial":True}
        await record("visible_public_navigation", name, visible_navigation)
    if name == "living-worlds-practice":
        async def visible_practice_guide():
            guide = page.locator("#practice-guide")
            heading = guide.get_by_role("heading", name="Learn to play")
            assert await heading.is_visible() and await guide.locator("p").is_visible()
            assert await page.locator(".chapter-nav").is_visible()
            action = guide.get_by_role("button", name="Begin at the Gatehouse")
            assert await action.is_visible()
            await action.click(trial=True, timeout=3000)
            return {"guide_visible":True,"independent_commands_visible":True}
        await record("visible_practice_guide", name, visible_practice_guide)
    return evidence


async def wait_for_public_archive(page, name):
    if name == "the-portal":
        await page.wait_for_function("""() => {
            const state = document.querySelector('#systemState')?.textContent || '';
            return state !== 'CHECKING ARCHIVE' &&
                document.querySelectorAll('#grid button[data-id]').length > 0;
        }""", timeout=12000)


async def inventory_controls(page):
    return await page.evaluate("""() => {
          const visible = e => !!e.getClientRects().length && getComputedStyle(e).visibility === 'visible';
          const closedDetails = e => {
            for (let p=e.parentElement;p;p=p.parentElement) {
              if (p.tagName === 'DETAILS' && !p.open) {
                const summary = [...p.children].find(x=>x.tagName==='SUMMARY');
                if (!summary || !summary.contains(e)) return p;
              }
            }
            return null;
          };
          const stateReason = e => {
            if (e.closest('[inert]')) return 'inert';
            if (e.closest('[hidden]')) return 'hidden_attribute';
            if (e.closest('[aria-hidden=true]')) return 'aria_hidden_requires_review';
            if (closedDetails(e)) return 'closed_details';
            if (!visible(e)) return 'css_hidden';
            return null;
          };
          return [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab]')].map((e, index) => {
            const rect = e.getBoundingClientRect();
            const href = e.getAttribute('href');
            let fragment = null;
            if (href && href.startsWith('#') && href.length > 1) {
              try { fragment = !!document.getElementById(decodeURIComponent(href.slice(1))); } catch { fragment = false; }
            }
            const label = (e.getAttribute('aria-label') || e.innerText || e.getAttribute('title') || e.getAttribute('placeholder') || '').trim().slice(0,160);
            return {index, id:e.id || null, tag:e.tagName.toLowerCase(), role:e.getAttribute('role'), label,
              deferred_owner:closedDetails(e)?.querySelector(":scope > summary")?.textContent?.trim().slice(0,160) || null,
              href, visible:visible(e), state_reason:stateReason(e),
              keyboard_skip:e.tagName==='A' && !!href && href.startsWith('#') && (e.classList.contains('skip-link') || /^skip to /i.test(label)),
              content_label:(e.getAttribute('aria-label') || e.textContent || e.getAttribute('title') || '').trim().slice(0,160),
              disabled:e.matches(':disabled,[aria-disabled=true]'),
              width:Math.round(rect.width), height:Math.round(rect.height),
              same_page_fragment_present:fragment, interaction_status:'not_exercised'};
          });
        }""")

async def inspect_public_profile(page):
    """Check the rendered profile's advertised directory, not GitHub-owned UI."""
    readme = page.locator("article.markdown-body").filter(
        has=page.get_by_role("heading", name="Selected projects", exact=True)
    )
    await readme.wait_for(state="visible", timeout=15000)
    table = readme.get_by_role("table").filter(
        has=page.get_by_role("columnheader", name="Project", exact=True)
    )
    await table.wait_for(state="visible", timeout=10000)
    expected = {
        "authority-engine", "AndrewLamSingapore", "orqevia", "velyqua",
        "velyqua-website", "the-portal", "living-worlds", "sky-tablet",
        "maxwell-operations-toolkit", "lam-flask-portfolio",
    }
    hrefs = await table.locator("a[href]").evaluate_all("links => links.map(a => a.href)")
    sources = set()
    for href in hrefs:
        u = urlsplit(href)
        parts = u.path.strip("/").split("/")
        if u.scheme == "https" and u.netloc == "github.com" and len(parts) == 2 and parts[0].lower() == "andrewlamsingapore":
            sources.add(parts[1].lower())
    expected = {slug.lower() for slug in expected}
    row_count = await table.locator("tbody tr").count()
    role_link = readme.get_by_role("link", name="Discuss a role", exact=True).first
    chinese_link = readme.get_by_role("link", name="README.zh-CN.md", exact=True).first
    result = {
        "project_rows": row_count,
        "repository_links": sorted(sources),
        "missing_repository_links": sorted(expected - sources),
        "unexpected_repository_links": sorted(sources - expected),
        "role_link_visible": await role_link.is_visible(),
        "chinese_readme_link_visible": await chinese_link.is_visible(),
    }
    result["passed"] = (
        row_count == len(expected) and sources == expected and
        result["role_link_visible"] and result["chinese_readme_link_visible"]
    )
    return result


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
        controls = await inventory_controls(page)
        inventory_name = f"{name}-{engine}-{width}-{scheme}-controls.json"
        (OUT / inventory_name).write_text(json.dumps(controls, indent=2), encoding="utf-8")
        result["control_inventory"] = inventory_name
        result["control_count"] = len(controls)
        result["visible_control_count"] = sum(c["visible"] and not c["state_reason"] for c in controls)
        result["missing_fragment_candidates"] = sum(c["visible"] and not c["state_reason"] and c["same_page_fragment_present"] is False for c in controls)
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
        if name == "github-profile":
            try:
                result["profile_directory"] = await inspect_public_profile(page)
            except Exception as exc:
                result["profile_directory"] = {"passed": False, "error": str(exc)[:500]}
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
        # Preserve original render inventory and re-inventory immediately before
        # interacting, after the public archive has loaded. Never reuse stale indices.
        try:
            if journey is not None:
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(1000)
            await wait_for_public_archive(page, name)
            controls = await inventory_controls(page)
            interaction_inventory_name = f"{name}-{engine}-{width}-{scheme}-interaction-controls.json"
            result["interaction_control_inventory"] = interaction_inventory_name
            result["interaction_control_count"] = len(controls)
            result["interaction_evidence"] = await inspect_interactions(page, context, controls, name)
            (OUT / interaction_inventory_name).write_text(json.dumps(controls, indent=2), encoding="utf-8")
        except Exception as exc:
            result["interaction_evidence"] = {"scope": "interaction stage incomplete", "error": str(exc)[-1200:], "counts": {}}
        if not name.startswith("github-") and "interaction_control_inventory" in result and "error" not in result["interaction_evidence"]:
            try:
                result["stateful_interactions"] = await inspect_stateful_controls(page, name, url, controls)
            except Exception as exc:
                result["stateful_interaction_error"] = str(exc)[-1600:]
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
        "scope": "Anonymous public entry-point render only (active product and GitHub pages; historical Flask coursework explicitly excluded), two engines and two emulated viewports; product pages in light and dark OS preference, GitHub in light preference. Same-origin read requests only plus explicit GitHub static asset hosts. Six selected synthetic local journeys, no authenticated flows, live writes, exhaustive interaction, WCAG conformance, commercial outcomes, physical-device certification or uptime guarantee.",
        "passed": sum(r["passed"] for r in results), "total": len(results), "results": results,
        "excluded_coursework": EXCLUDED_COURSEWORK,
        "control_inventory_scope": "Initial rendered DOM; records controls, dimensions, fragment candidates and individually classified safe interaction results. Dynamic states, unknown handlers and third-party links require separate verification.",
        "control_inventory_observations": sum(r.get("control_count", 0) for r in results),
        "typography_scope": "Computed CSS font sizes and line-height on initial visible direct text and text inputs; wrapper-only buttons are recorded separately, not counted as visible labels. Thresholds are review candidates, not WCAG pass/fail. No text values recorded. Dynamic states and zoom require separate tests.",
        "typography_text_observations": sum(r.get("typography_text_elements", 0) for r in results),
        "typography_below_12_observations": sum(r.get("typography_below_12", 0) for r in results),
        "typography_functional_below_14_observations": sum(r.get("typography_functional_below_14", 0) for r in results),
        "github_accessibility_scope": "Informational; GitHub-hosted UI and CSP are outside product ownership",
        "journey_passed": sum(r.get("journey_passed", False) for r in results),
        "journey_total_expected": 48,
        "product_accessibility_passed": sum(r.get("accessibility_passed", False) for r in results if not r["project"].startswith("github-")),
        "product_accessibility_total": sum(not r["project"].startswith("github-") for r in results),
    }
    profile_results = [r.get("profile_directory", {}) for r in results if r["project"] == "github-profile"]
    report["profile_directory_total"] = len(profile_results)
    report["profile_directory_passed"] = sum(bool(r.get("passed")) for r in profile_results)
    print("PROFILE_DIRECTORY_SUMMARY", report["profile_directory_passed"], "/", report["profile_directory_total"], flush=True)
    interaction_counts = {}
    for result in results:
        for key, value in result.get("interaction_evidence", {}).get("counts", {}).items():
            interaction_counts[key] = interaction_counts.get(key, 0) + value
    stateful = [x for r in results for x in r.get("stateful_interactions", [])]
    children = [c for x in stateful if isinstance(x.get("details"), list) for c in x["details"]]
    targeted = {}
    for kind, minimum in (("keyboard_skip", 40), ("portal_drawer", 8), ("portal_primary_navigation", 24), ("public_content_visibility", 120), ("visible_public_navigation", 24), ("visible_practice_guide", 8), ("ecosystem_contract", 56)):
        tests = [x for x in stateful if x["kind"] == kind]
        targeted[kind] = {"passed":sum(x["passed"] for x in tests), "total":len(tests), "minimum":minimum}
    report["stateful_summary"] = {
        "passed":sum(x["passed"] for x in stateful), "total":len(stateful),
        "exposed_child_actionability_failed":sum(c["status"]=="actionability_failed" for c in children),
        "exposed_child_name_review":sum(c.get("name_review_required",False) for c in children),
        "child_observations":len(children),
        "incomplete_product_captures":sum("stateful_interactions" not in r for r in results if not r["project"].startswith("github-")),
        "targeted":targeted,
    }
    # Exact route/configuration coverage prevents missing routes or duplicates.
    visibility_expected = {
        "public_content_visibility": {k for k in DESTINATIONS if not k.startswith("github-")},
        "visible_public_navigation": {"authority-engine", "the-portal", "portal-observatory"},
        "visible_practice_guide": {"living-worlds-practice"},
        "ecosystem_contract": {"authority-engine", "the-portal", "living-worlds", "velyqua-website", "velyqua", "maxwell-operations-toolkit", "sky-tablet"},
    }
    visibility_coverage = {}
    for kind, projects in visibility_expected.items():
        expected = {(project, engine, width, scheme) for project in projects
                    for engine in ("chromium", "webkit") for width in (390, 1440)
                    for scheme in ("light", "dark")}
        observations = [(r["project"], r["engine"], r["viewport"][0], r["requested_color_scheme"])
                        for r in results for x in r.get("stateful_interactions", []) if x["kind"] == kind]
        visibility_coverage[kind] = len(observations) == len(expected) and set(observations) == expected
    report["visibility_coverage"] = visibility_coverage
    report["targeted_stateful_acceptance"] = (
        all(visibility_coverage.values()) and
        report["stateful_summary"]["incomplete_product_captures"] == 0 and
        report["stateful_summary"]["exposed_child_actionability_failed"] == 0 and
        report["stateful_summary"]["passed"] == report["stateful_summary"]["total"] and
        report["stateful_summary"]["exposed_child_name_review"] == 0 and
        interaction_counts.get("exposed_name_review_required", 0) == 0 and
        all(t["total"] >= t["minimum"] and t["passed"] == t["total"] for t in targeted.values())
    )
    print("STATEFUL_INTERACTION_SUMMARY", json.dumps(report["stateful_summary"], sort_keys=True), flush=True)
    print("VISIBILITY_COVERAGE", json.dumps(visibility_coverage, sort_keys=True), flush=True)
    print("TARGETED_STATEFUL_ACCEPTANCE", report["targeted_stateful_acceptance"], flush=True)
    report["interaction_counts"] = interaction_counts
    report["interaction_scope"] = "Diagnostic stage; distinguish actual native interactions from trial-only actionability, link HTTP status and outstanding behavior. Existing render/accessibility/journey gates unchanged."
    print("PUBLIC_INTERACTION_SUMMARY", json.dumps(interaction_counts, sort_keys=True), flush=True)
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ECOSYSTEM_SUMMARY", report["passed"], "/", report["total"], flush=True)
    print("PRODUCT_ACCESSIBILITY_SUMMARY", report["product_accessibility_passed"], "/", report["product_accessibility_total"], flush=True)
    print("COURSEWORK_EXCLUDED", json.dumps(EXCLUDED_COURSEWORK, ensure_ascii=True), flush=True)
    print("SYNTHETIC_JOURNEY_SUMMARY", report["journey_passed"], "/", report["journey_total_expected"], flush=True)
    # Fixed expected coverage prevents silently dropping any active destination.
    if (report["total"] != 160 or report["passed"] != 160
            or report["product_accessibility_total"] != 120
            or report["product_accessibility_passed"] != 120
            or report["journey_passed"] != report["journey_total_expected"]
            or report["profile_directory_total"] != 4
            or report["profile_directory_passed"] != 4
            or not report["targeted_stateful_acceptance"]):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
