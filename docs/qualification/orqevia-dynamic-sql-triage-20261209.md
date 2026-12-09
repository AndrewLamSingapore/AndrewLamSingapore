# ORQEVIA dynamic SQL triage
Pinned revision 88ac6388a82a93efa8c4129098c3c1175bd27664; screening run 48212018089. Reviewed all 38 application/config call-site indicators from the artifact. This is source-context review, not a full reachability, authorization or taint proof.

| File | Lines | Observed construction |
|---|---|---|
| app/agent_coaching.py | 326,327 | Fixed query fragments |
| app/agent_coaching.py | 399 | Database-derived phase identifier; explicit enum mapping proposed |
| app/agent_notebooks.py | 383 | Two fixed identifier alternatives |
| app/background_admission.py | 176 | Schema-derived identifiers with existing character validation; ASCII tightening proposed; schema trust remains required |
| app/collective_intelligence.py | 225,642,646,2268 | Fixed KINDS set; fixed conditional clauses and bound values |
| app/fabric_foundations.py | 558,565 | Fixed optional clauses; bound values |
| app/geo_ingest.py | 289 | Fixed clauses and bound geographic filters |
| app/interface_telemetry.py | 323 | Generated placeholders |
| app/job_queue.py | 179,190,774 | Fixed migration definitions and generated placeholders |
| app/job_queue.py | 566 | Time from internal clock; replace numeric concatenation with bound parameter |
| app/media_generation.py | 332 | Generated placeholders |
| app/memory.py | 169,194 | Generated placeholders |
| app/objective_api.py | 115 | Generated placeholders |
| app/offline_survival.py | 395 | Private helper; eight observed call sites use fixed keyword names; explicit allowlist proposed |
| app/phase2_intelligence.py | 392,405,442,716,717 | Generated placeholders and bound evidence identifiers |
| app/pif/history.py | 117,121 | Fixed conditional clause and bound agent |
| app/postgres_intelligence.py | 236 | Fixed clauses/operators and bound values |
| app/pwa_sessions.py | 44,45,46,47 | Two fixed table names |
| app/release_gate.py | 159 | Generated placeholders |
| app/sovereign_plane.py | 113,378 | Three fixed table call sites; conditional fixed clause and bound key |
| app/workspace_observation.py | 341 | Generated placeholders |

No confirmed externally exploitable injection established by this review. Four defensive changes proposed for isolated regression testing, not deployed. Remaining authorization, database integrity, all other source indicators and broader security assessment are open. No secret values or production data included.
