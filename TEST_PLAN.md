# Verification protocol

Every TC in REQUIREMENTS_TRACEABILITY.md inherits the cited SRS inputs, flow, alternatives and expected outcome. Run Pytest domain and API suites on migrated temporary databases, component tests for forms and charts, then Playwright against real local services. Use fixed seeds and a controllable clock for transitions and wall time for latency.

|Test|Stimulus|Required evidence|
|---|---|---|
|E2E-01|PRD walkthrough including browser shutdown and reopen|One linked history, correct recipients, recovery review, preserved hold and balanced custody|
|E2E-02|Normal cycling, gradual and sudden heat, freezing, exact endpoints, short spike and sustained breach|Inclusive bounds normal, separate warnings and sustained events, correct timestamps|
|E2E-03|Power loss and restoration, stuck and frequent door openings, degradation, low battery, simultaneous failures|Distinct owners and equipment episodes, no premature closure|
|E2E-04|Disconnect, missing, invalid, delayed, replayed and reversed messages|Stale by deadline, no bogus freshness, duplicate effects or invalid insertions|
|E2E-05|Acknowledge before and after deadline, missing owner, failed delivery, worker kill before and after commit|Exactly one eligible escalation, fallback and retry history|
|E2E-06|Expired and held stock, two writers request 7 of 10, retry winner, terminate during debit|One success, 3 remain after commit, rollback preserves 10, no orphan events|
|E2E-07|Transit breach, double receipt, wrong custodian, no capacity, shared power fault, missing signature|Block invalid changes and preserve hold through authorised receipt|
|E2E-08|Anonymous, expired, revoked, wrong role and foreign IDs for every RBAC cell|No disclosure or mutation via URL, body, export, count or socket|
|E2E-09|Broken forecast, sparse history, clock pause and late data|Forecast abstains, independent alarm still works, no look-ahead|
|E2E-10|Bad CSV headers, duplicate rows, invalid times, oversized files, formula text|Preview explains rejects, no live contamination, neutral export|
|E2E-11|Socket drop, backup restore, archive corruption, disk pressure, confirmed and cancelled reset|Refresh without gaps, restore within 10 min, pinned evidence survives, operational checksum unchanged|
|E2E-12|Keyboard-only walkthrough, narrow viewport, empty results, database outage|Visible focus, labels and status text, honest degraded diagnostics|

## Load and evidence

Seed 100,000 readings, run 100 devices every five seconds for 30 minutes with 10 authenticated dashboard users refreshing every five seconds. Expect 36,000 unique new samples. Reconcile IDs, measure receipt to visible alert ≤5 s and dashboard p95 ≤2 s. Proposed extra gates: live update p95 ≤2 s, history first page p95 ≤1 s, cold startup ≤30 s, overdue processing ≤10 s after restart and combined app memory ≤3 GB. Record device, OS, versions, seed, warmup, DB size, peak RAM, CPU, latency distribution and failures. Repeat three times offline.

Use ARCHITECTURE.md for forecast evaluation. For each run record commit, test ID, fixture, expected, observed, pass/fail/skip, artefact and defect link. Rerun failed and related regression cases after fixes. No application tests executed in Phase 1.

## M1 execution

Windows, Python 3.12.10, tests/test_foundation.py on temporary SQLite files. Three passed, zero failed or skipped in both the workspace and a fresh setup. Checked missing and stale database health, repeated upgrade, WAL, foreign keys, audit rollback and redaction, mutation denial, open-source database snapshot, isolated restore under 600 seconds, corruption and overwrite rejection. A separate real Uvicorn request returned 200 ready. Starlette warned about its HTTPX test adapter. Operational data volumes and subsequent milestones remain untested.

M2 — FR-03 and FR-04 implemented. Six pytest passes including Edge login, negative permissions, expiry and revocation. Next build passed.

M3 — FR-01 and FR-16 registry and policy checks passed including credential secrecy, duplicate sensor and stale version. Unit limits and capacity set at registration. Build and suite passed.

M4 — FR-02 FR-05 FR-17 to FR-20 foundation. Tested duplicate handling, credentials, archival, pause, engine reopen and demo reset isolation. Scenario outcomes depend on later modules. Full build and suite passed.

M5 — FR-06 IF-04 scoped snapshots and WebSocket reconnect tested. Full build and suite passed.

M6 — FR-08 to FR-10. Fixed delayed escalation when a second critical reason arrives. Sustained escalation, single incident, duplicate deadline, acknowledgement and blocked early closure tested. Build and regression suite passed.

M7 — FR-11 FR-12 FR-21. Concurrent competing debits, stock conservation, protective hold and blocked release tested. Build and regression suite passed.

M8 — FR-14 FR-22 BR-09. Tested insufficient capacity, split dispatch, approval, transit exposure, receipt with hold and duplicate rejection. Build and suite passed.

M9 — FR-07. Synthetic warming and cooling, flat, sparse gap and forced model failure tests. Deterministic critical alarm survived. Build and suite passed.

M10 — FR-13 FR-15 and report queries. Tested invalid headers, duplicates, replay provenance, ten report queries and spreadsheet escape. Build and suite passed.

M11 — 22 tests passed on clean and offline Windows installs. Production builds passed. Exercised headless alerts, crash recovery, shipment and quality workflow, QR, paired replay, browser and 3 accelerated benchmarks. See VERIFICATION.md for remaining limits.
