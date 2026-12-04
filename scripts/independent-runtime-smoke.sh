#!/usr/bin/env bash
# Run only in a disposable checkout after installing dependencies.
# The workflow supplies the verified loopback-only network namespace.
set -euo pipefail
case "${1:-}" in
  authority-engine)
    node --test experiments/deterministic-policy/kernel.test.mjs tests/independence-lab.test.mjs tests/og-portability.test.mjs tests/authority-policy.test.mjs
    ;;
  maxwell-operations-toolkit)
    command -v node >/dev/null
    python -m unittest discover -s tests -v
    ;;
  orqevia)
    python -m unittest discover -s tests -p test_public_execution_lab.py -v
    python -m scripts.public_execution_lab --quantity 800 --units 70
    python -m unittest discover -s tests -p test_local_inference_policy.py -v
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
    ./node_modules/.bin/playwright test tests/evidence-coverage.spec.ts --workers=1
    ;;
  lam-flask-portfolio)
    .independence-venv/bin/python -m pytest -q tests/test_app.py -k database_lab_isolated_transactions
    ;;
  *)
    echo 'Unknown project' >&2
    exit 2
    ;;
esac
