"""Apply test-only correction to the pinned VELYQUA checkout, not its repository."""
from pathlib import Path
import sys
p = Path(sys.argv[1]) / "scripts/warning-handoff.py"
source = p.read_text()
anchor = "def verify_offline_shell(browser, url):"
assert source.count(anchor) == 1
source = source.replace(anchor, """def poll_without_page_eval_string(page, expression, timeout=20000):
    # wait_for_function evaluates a string inside the browser's page realm.
    # Direct Playwright evaluate uses browser automation, without requiring
    # the application to grant unsafe-eval.
    import time
    deadline = time.monotonic() + timeout / 1000
    while time.monotonic() < deadline:
        if page.evaluate(expression):
            return
        page.wait_for_timeout(200)
    raise AssertionError("Offline service-worker or cache readiness not observed")


""" + anchor)
start = source.index(anchor)
end = source.index('if __name__ == "__main__":', start)
section = source[start:end]
assert section.count("page.wait_for_function(") == 3
section = section.replace("page.wait_for_function(", "poll_without_page_eval_string(page, ")
section = section.replace('"navigator.serviceWorker.getRegistration().then(r => !!r && !!r.active)"', '"() => navigator.serviceWorker.getRegistration().then(r => !!r && !!r.active)"')
section = section.replace('"!!navigator.serviceWorker.controller"', '"() => !!navigator.serviceWorker.controller"')
p.write_text(source[:start] + section + source[end:])
print("Applied test-only poll correction; application CSP unchanged.")
