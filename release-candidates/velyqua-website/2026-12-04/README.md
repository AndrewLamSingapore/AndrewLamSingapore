# VELYQUA website qualified framework candidate

Deployment parked. [Existing WebGL retirement PR #33](https://github.com/AndrewLamSingapore/velyqua-website/pull/33) stays unmerged. The successful framework candidate is based on its head debeebb601b4d906d2488b14ca8e4550266648fd, not the older main branch.

[Exact qualification run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47315587970), job 144981659636; artifact [15830948340](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/47315587970/artifacts/15830948340). Next 16.5.0, generated ambient types before TypeScript, production build, 16 desktop/mobile Chromium tests, static export and zero-known-advisory gate all passed. The earlier scoped PostCSS override was rejected because two advisory findings persisted despite browser success.

Artifact-derived SHA-256:
- package.json: 90b3eb2ff0b4fe04ab273c1b2624f158a36a42abf1d3c26cebceefd0531958d3
- package-lock.json: e02030cc9948a46654219f130224e309ed82bb581fa2532abb130365e4df4012
- full-candidate.patch: 408b9a45077a71ff0bfee9a767880afcf4bdaf983b9e5190c0b11fcee11765d2

The manifest, lockfile and full candidate patch are now preserved alongside this record; all three match the original artifact's full Git blob identities and SHA-256 checksums. The recurring candidate evidence gate reads these durable files rather than requiring the temporary artifact. If regenerated, compare hashes and rerun all qualification gates on any drift. Do not infer a live production fix. When the Vercel hold is lifted, check target branch drift, apply the reviewed complete patch to the exact candidate base, and qualify production preview, rollback and release independently. No production signing activation.
