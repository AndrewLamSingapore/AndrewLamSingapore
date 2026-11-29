> Portfolio status: [STATUS.md](https://github.com/AndrewLamSingapore/orqevia/blob/main/STATUS.md) is the sole portfolio status reference. Each product owns its source, configuration, contracts and domain records. The [operational manifest](https://github.com/AndrewLamSingapore/orqevia/blob/main/governance/operational-manifest.json) provides dated ORQEVIA component and observation references; it does not establish deployment status.

# Portfolio Contracts

This directory is the public, canonical source for contracts exchanged among
ORQEVIA, The Portal, VELYQUA, Living Worlds and Authority Engine.

Contract rules:

- Semantic versions are strings and use full `major.minor.patch` form (`"1.0.0"`).
- Consumers pin `contract_version` and the SHA-256 hashes in `manifest.json`.
- JavaScript, TypeScript and Python validators are generated from the schemas.
- Product-local contracts must not reuse these canonical filenames.
- Breaking suite changes increment `contract_version`; bundle `2.0.0` standardized every envelope on `schema_version: "1.0.0"` and bundle `3.0.0` adopted ORQEVIA as the shared source identity.
- Historic event-source identifiers (including `game-platform`) remain compatibility values in the current schema; they are not current product names. Removing them needs a versioned migration and verified consumer cutover.
- A schema change requires a new version; existing versions are immutable.

Run `node scripts/generate.mjs` after changing a schema. The generator updates
all validator bundles and the manifest deterministically.
