# Historical Flask coursework isolation — 9 December 2026

Owner decision: preserve the historical school submission, isolate it from active product release acceptance, and retain independently inspectable historical evidence. No modification to the coursework repository, PythonAnywhere hosting, its data, or its access controls is authorized by this change.

## Scope and acceptance

- Active independent reproduction runs nine pinned public repositories (the profile and eight other repositories), with the same source checks as the previous ten-repository audit except that historical Flask source verification is separately assigned. The existing active browser script and all its acceptance thresholds are unchanged.
- Historical Flask verification has a distinct manual-only workflow, `historical-flask-coursework-verification.yml`, in this evidence repository. It retains the pinned historical source, local test and recovery checks, the four browser observations, stylesheet identity assertion, accessibility checks and failing exit status. Its source and browser outcomes are reported separately; it is not an active release dependency. Manual invocation is for an explicitly authorized read-only observation, not remediation. No automatic requests to the historical host are added.
- Keep historical links and academic evidence, not active service or operational dependencies. ORQEVIA must not ingest the coursework guestbook or private records. The existing public source classification and active-browser exclusion remain intact. Actual host/database network isolation and access settings are not independently inspected by this change.

## Retained findings

[Previous ten-repository source and browser run](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/48297963829): 10/10 source jobs passed, including the separately classified Flask source check; active browser passed 152/152 rendering, 112/112 accessibility observations, 32/32 synthetic journeys and 380/380 stateful interactions. [Historical browser job](https://github.com/AndrewLamSingapore/AndrewLamSingapore/actions/runs/48297963829/job/148282281741) failed all four observations, with a mismatched live stylesheet and 13–15 contrast targets per observation. Historical browser status: **EXCLUDED_NOT_PASSED**. These results are retained unchanged in the [independent qualification checkpoint](INDEPENDENT-QUALIFICATION-20261209.md).

The new active workflow requires its own actual passing execution; this scope decision is not a claim that it already passed. Do not treat a passing active workflow as closure of historical findings or full ecosystem operational independence. The older combined-workflow candidate [PR 145](https://github.com/AndrewLamSingapore/AndrewLamSingapore/pull/145) and its failed run remain part of the audit trail.
