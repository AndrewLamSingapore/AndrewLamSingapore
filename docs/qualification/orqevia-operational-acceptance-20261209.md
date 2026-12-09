# ORQEVIA operational acceptance — P0 checkpoint

Current evidence base: ORQEVIA 88ac6388a82a93efa8c4129098c3c1175bd27664 with integrated five-file patch, archived at profile commit 1dbca204f50a56010ee34d9be256d40d0925c092. Exact patch digest b4faa705877f0ef646185595b3f53db6ac8a3683d4f3865dfe42f538d5a3c7b9. Prior combined 183 tests, 99 subtests, recovery, multiprocess and four disposable infrastructure modes passed.

## Blocking source contracts (confirmed from pinned source)
- app/gateway_qualification.py requires qualification mode, scoped-file auth, local-staging quota and tenant-staging records. It is not a production-mode gateway. Provider plan/reservation are explicitly nonbillable and non-dispatching.
- app/integration_quota.py and app/gateway_budget.py connect to fixed 127.0.0.1:55432 staging database with separate least-privilege roles and sslmode=disable. This is a local-only fixture boundary, not a remote production DB contract. Do not silently reuse it for remote DB.
- deploy/staging/Caddyfile.gateway binds loopback TLS only; never widen its listener to owner hosts or Internet by convenience.
- app/integration_auth.py uses protected /run/orqevia-integration/clients.json and expiring hashed scoped credentials. app/integration_records.py uses operator-provisioned private tenant files under /run/orqevia-integration/tenant-data. A production volume and durability policy are needed; tmpfs or ephemeral serverless storage is not durable.
- deploy/product-runtime-v1.json and ORQEVIA-CURRENT-STATE.md keep existing owner entrypoints/ABEX runtime separate. Actual host state is not observable via public GitHub. No direct host, approved independent runtime endpoint, region/account, or validated rollback target has been established in this chat. Do not expose ABEX/DELL, copy owner data, or infer access from historical receipts.
- Vercel release hold and no new paid resources remain in force.

## Gate sequence
A0: Preserve exact candidate and evidence — PASS. 
A1: Actual independent Linux package startup and fail-closed behavior under no-network, nonroot, read-only container — workflow pending. No real data or secrets.
A2: Independent staging runtime selection/authorization (account, region, existing cost envelope, owner, storage, backup, network). BLOCKED until verified. Use only synthetic data.
A3: Design explicitly qualified deployment configuration and production-capable data/transport contract without weakening staging checks. Review migrations, secure DB transport where remote, network policy, protected key rotation and quota/budget failure behavior. No automatic cloud/provider calls.
A4: Deploy exact approved candidate to private staging; verify TLS, health/source identity, auth denial, revocation, tenant isolation, quota, budget, persistence, restart and recovery, outbound restrictions and alerts. Separate provider activation gate.
A5: Observe production-authorized endpoint with consent and synthetic requests; bounded load and rollback rehearsal, independent evidence and owner sign-off. No commercial/public service claims until all applicable gates pass.

The new container probe is a qualification image, not a deployable production image. Image base tag is mutable; record image ID and pin digest before a real release. It intentionally has no DB/password and expects fail-closed 503; prior actual PostgreSQL/TLS tests cover separate disposable infrastructure, not this image. No host or production mutation, paid resource creation or publication.
