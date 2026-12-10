# VELYQUA qualified dependency release candidate

**Historical evidence only — no longer qualified for release. Do not install, promote, or deploy.**

A fresh 2026-12-10 audit reported a low-severity minimatch advisory in this archived lockfile. The original bytes and qualification record below are preserved for provenance; the previous zero-advisory observation was time-bound and is not a present security claim. The replacement is being qualified in [VELYQUA PR #170](https://github.com/AndrewLamSingapore/velyqua/pull/170). Recreate a new dated release bundle only after current dependency, application and export checks pass. The release procedure below is historical and must not be used to promote this bundle.

**Not deployed.** This bundle preserves byte-identical candidate files outside the application repository to avoid triggering Vercel previews or production builds while quota is parked.

- Application base: [b676a77](https://github.com/AndrewLamSingapore/velyqua/commit/b676a77e46fb28f6af559175d2edd741ef6d9a08).
- [Qualification workflow](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47314650782), job 144978462721, artifact 15830656079.
- 7 to 0 known npm advisory findings; Expo 57 retained, 29 test files, web export and iOS export passed.
- SHA-256 package.json: e12054ed606a27ad167092cd0ffd2cfba0597c44668e40b9acb04420ada8c4cb
- SHA-256 package-lock.json: 49871cf515d03b4fa59dbbb764bdbde6d34627286051f092e5dc072bfb93e530
- Git blob identities: package.json 1b3adca4b57e52c01ac8bbcd46c2c190ec73a15a; package-lock.json a6318e4028d124a33c2afeefc5f96687215007aa. Reconstructed files were checked against these full artifact-derived Git blob IDs before commit.

Release procedure: after Vercel hold is lifted, confirm exact current base and compare source drift. Copy both files together into a reviewed application branch; verify byte identity, run npm ci, verify, web and iOS export, browser tests, and repeat advisory scan. If base changed, regenerate and requalify rather than overwriting unrelated work. Merge and deploy only after respective release gates; revert the dependency change if necessary. Do not activate production signing. These files are not an independently installable product, and no real-world or production security claim is implied.
