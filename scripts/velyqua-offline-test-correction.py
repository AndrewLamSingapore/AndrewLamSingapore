"""Apply test and PWA registration candidate corrections to a disposable checkout."""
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

pwa = Path(sys.argv[1]) / "src/pwa.ts"
old = pwa.read_text()
assert "window.addEventListener('load', () => {" in old
pwa.write_text("""let registrationRequested = false;

export function registerPwa(): void {
  if (typeof window === 'undefined' || !('serviceWorker' in navigator) || registrationRequested) return;
  registrationRequested = true;
  const register = () => {
    void navigator.serviceWorker.register('/sw.js').catch((error: unknown) => {
      registrationRequested = false;
      console.warn('VELYQUA offline shell is unavailable:', error instanceof Error ? error.message : String(error));
    });
  };
  // React effects may execute after the initial window load event.
  if (document.readyState === 'complete') register();
  else window.addEventListener('load', register, { once: true });
}
""")
print("Applied isolated PWA ready-state registration candidate; CSP unchanged.")

# The registered worker must precache the exact emitted shell JS/CSS during
# installation. Do not rely on a reload timing race to warm the cache.
prepare = Path(sys.argv[1]) / "scripts/prepare-pwa.cjs"
source = prepare.read_text()
assert "fs.writeFileSync(indexPath, html);" in source
source += r"""
// Generate the offline entry asset set from the emitted public Expo HTML.
const crypto = require('node:crypto');
const entryAssets = new Set(['/','/manifest.webmanifest','/velyqua-icon.png']);
for (const tag of html.matchAll(/<(?:script|link)\b[^>]*>/gi)) {
  const raw = tag[0];
  const match = raw.match(/\b(?:src|href)\s*=\s*["']([^"']+)["']/i);
  if (!match) continue;
  const value = match[1];
  if (!/^\/?_expo\/static\/[A-Za-z0-9_./-]+\.(?:js|css)$/.test(value)) continue;
  const asset = '/' + value.replace(/^\/+/, '');
  if (asset.split('/').includes('..') || !fs.statSync(path.join(dist, asset.slice(1))).isFile()) throw new Error('Invalid offline entry asset');
  entryAssets.add(asset);
}
if (![...entryAssets].some(asset => asset.endsWith('.js'))) throw new Error('Offline entry JS was not identified');
const digest = crypto.createHash('sha256');
for (const asset of [...entryAssets].sort()) {
  digest.update(asset);
  digest.update(fs.readFileSync(path.join(dist, asset === '/' ? 'index.html' : asset.slice(1))));
}
const workerPath = path.join(dist,'sw.js');
let worker = fs.readFileSync(workerPath,'utf8');
if (!worker.includes("const CACHE = 'velyqua-shell-v2';") || !worker.includes("const SHELL = ['/', '/manifest.webmanifest'];")) throw new Error('Worker template changed');
worker = worker.replace("const CACHE = 'velyqua-shell-v2';", "const CACHE = 'velyqua-shell-v3-" + digest.digest('hex').slice(0,20) + "';");
worker = worker.replace("const SHELL = ['/', '/manifest.webmanifest'];", 'const SHELL = '+JSON.stringify([...entryAssets].sort())+';');
fs.writeFileSync(workerPath,worker);
console.log('Offline precache entry assets:', [...entryAssets].sort().join(', '));
"""
prepare.write_text(source)
p = Path(sys.argv[1]) / "scripts/warning-handoff.py"
source = p.read_text()
old = "const cache = await caches.open('velyqua-shell-v2');"
assert old in source
source = source.replace(old, """const name = (await caches.keys()).find(name => name.startsWith('velyqua-shell-v3-'));
        if (!name) return false;
        const cache = await caches.open(name);""")
source = source.replace('    page.reload(wait_until="load")\n    poll_without_page_eval_string(page, "() => !!navigator.serviceWorker.controller"', '    page.reload(wait_until="load")\n    poll_without_page_eval_string(page, "() => !!navigator.serviceWorker.controller"')
p.write_text(source)
print("Applied isolated build-time shell precache candidate with versioned cache key.")
