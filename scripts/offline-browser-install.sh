#!/usr/bin/env bash
# Run only inside the qualified isolated CI namespace on disposable sources.
set -euo pipefail
root="$1"
project="$2"
cd "$root/source"
sha256sum -c "$root/lock.sha256"
test ! -e node_modules
npm ci --offline --no-audit --no-fund --cache "$root/cache"
sha256sum -c "$root/lock.sha256"
case "$project" in
  authority-engine)
    node scripts/verify-og.mjs
    node --test experiments/deterministic-policy/kernel.test.mjs tests/independence-lab.test.mjs tests/og-portability.test.mjs tests/authority-policy.test.mjs
    npm run build
    ;;
  the-portal)
    node --test tests/local-discovery.test.js tests/local-artifact.test.js tests/retired-generation.test.js tests/competing-hypotheses.test.js
    ;;
  velyqua)
    ./node_modules/.bin/vitest run src/domain/decisionEngine.test.ts src/product/syntheticAquarium.test.ts
    ;;
  living-worlds)
    node --test tests/tabletop-practice.test.mjs tests/tabletop-saved-practice.test.mjs tests/turn-response.test.mjs
    ;;
  sky-tablet)
    node --test tests/geometry-lab.test.mjs
    python3 -m unittest discover -s labs/cloud -p 'test_pyramid_lab.py' -v
    python3 -m unittest discover -s labs/observatory -p 'test_cosmic_address.py' -v
    ;;
  velyqua-website)
    npm run build
    ;;
  *)
    echo "Unsupported project" >&2
    exit 2
    ;;
esac
