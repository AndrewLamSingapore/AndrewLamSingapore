#!/usr/bin/env bash
# Run only inside the qualified isolated CI namespace on disposable sources.
set -euo pipefail
root="$1"
project="$2"
cd "$root/source"
sha256sum -c "$root/lock.sha256"
test ! -e node_modules
if [ "$project" = authority-engine ]; then
  # Compile against the exact installed Node headers, without fetching a prebuild.
  export npm_config_build_from_source=true
  export npm_config_nodedir="$(cat "$root/node-prefix.txt")"
  test -f "$npm_config_nodedir/include/node/node.h"
fi
npm ci --offline --no-audit --no-fund --cache "$root/cache"
sha256sum -c "$root/lock.sha256"
case "$project" in
  authority-engine)
    node --input-type=commonjs -e 'const {createCanvas}=require("canvas"); const c=createCanvas(8,8); c.getContext("2d").fillRect(0,0,8,8); if(c.toBuffer("image/png").length<20) process.exit(1);'
    node --test experiments/deterministic-policy/kernel.test.mjs tests/independence-lab.test.mjs
    ;;
  the-portal)
    node --test tests/local-discovery.test.js tests/local-artifact.test.js tests/retired-generation.test.js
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
    ;;
  velyqua-website)
    npm run build
    ;;
  *)
    echo "Unsupported project" >&2
    exit 2
    ;;
esac
