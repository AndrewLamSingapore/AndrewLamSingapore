# Ecosystem public-browser audit

This profile repository is the shared entry to a separate read-only audit of eight public destinations. It is not a hosting or deployment workflow. It runs Chromium and WebKit at 390×844 and 1440×900, producing 32 homepage observations, screenshots, screenshot SHA-256 digests and a JSON report. Same-origin public read requests only; no sign-in, submissions, external-origin requests, private records or spending actions. It records the public health revision only when available, never assuming a GitHub HEAD is the deployed revision.

The daily schedule is 03:17 UTC (11:17 SGT), subject to GitHub scheduling and public-runner availability. A manual run is also supported after merge. The first run is triggered by the PR itself. Results and failures are visible in [workflow history](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/workflows/ecosystem-public-browser-evidence.yml); archives are retained for 14 days. Download the artifact and inspect report.json and PNG files. A passed rendering check is not an exhaustive product acceptance test. Authority Engine retains its deeper dedicated browser audit.

There is no Vercel API call or deployment action in this workflow. It does not alter any destination.
