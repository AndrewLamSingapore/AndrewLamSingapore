# Cross-origin messaging indicator triage — 9 December 2026

Source screening run 48212018089, exact Portal b526b929 and ORQEVIA 88ac6388. Seven application/config-labelled indicators and five Portal test indicators reviewed by context (test calls classified by file). 

- Portal api/meta.js:480 and lib/discovery-rooms.js:63 are calls/definition of a database room-message function, not Window.postMessage. SQL values use tagged parameter binding. Room admission and authorization are separate review topics.
- Portal tests/discovery-rooms.test.js:53,54,55,78,87 are tests of the room function.
- ORQEVIA clients/pwa/sw-update-tests.mjs:48,72 are test mocks, not application cross-origin messages.
- ORQEVIA clients/pwa/release.mjs:87 uses the current service-worker controller and a dedicated MessageChannel, checks type/release format, ignores stale controller responses. Line 112–113 checks source against current controller for offline notification.
- ORQEVIA clients/pwa/sw.js:8 replies with non-secret cache release metadata to a supplied MessagePort; line 21 notifies the client identified by same-origin shell request. No wildcard Window.postMessage observed at these locations.

No confirmed cross-origin vulnerability from these matches. This is limited to the identified locations, not a complete audit of all inbound message handlers. Existing service-worker tests are included in the associated qualification. No live requests, private runtime or production changes.
