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

## Public extension · planned tests only

Use two organizations sharing a facility, another facility, all six staff roles, a revoked membership, existing internal shipments and a disposable training database. Each case inherits SRS §12 acceptance criteria.

- **TC-FR-26** · Public home. Open / without authentication. All twelve homepage tasks and topics in CUSTOMER_EXPERIENCE.md are reachable, including both portal entries. Refresh preserves each route.
- **TC-FR-27** · Service discovery. Open each service detail and carry the selected service into a quote or booking. No decorative action is clickable without a working destination.
- **TC-FR-28** · Public tracking. Resolve an active share code to the current masked phase. Invalid and revoked codes return identical neutral outcomes without disclosing shipment existence.
- **TC-FR-29** · Quotes. Submit a validated guest or customer request. Staff issue a priced, expiring simulated revision. Only its verified owner can accept the current version once.
- **TC-FR-30** · Bookings. Submit directly or convert accepted terms. One confirmed request creates one pending booking. Withdrawal before allocation leaves stock unchanged.
- **TC-FR-31** · Customer identity. Authenticate a staff-provisioned customer and scope lists, details, messages, exports and actions to active membership. Revocation takes effect on the next request.
- **TC-FR-32** · Operational fulfillment. Route to the responsible manager. Confirm one linked shipment only after compatibility, inventory, vehicle and capacity checks. Duplicate approval leaves one reservation.
- **TC-FR-33** · Shipment evidence. Show authorized dispatch-to-receipt temperature history, profile, data gaps and milestones. An excursion identifies affected slices and prompts a neutral customer update. Receipt preserves unresolved holds.
- **TC-FR-34** · Notifications. Persist unread updates for quotes, bookings, handling reviews, dispatch, receipt and support. Worker restart neither loses nor repeats a recipient event.
- **TC-FR-35** · Support. Create a referenced guest enquiry or owned case. An assigned employee can reply and close. Customer can reopen and never sees private notes.
- **TC-FR-36** · Employee entry. Move staff sign-in into Employee Portal. Preserve every M1–M11 feature, scope check, private QR lookup, simulation control and direct navigation.
- **TC-NFR-10** · Offline presentation. After setup disconnect internet. Public content, forms, local assets and both portals work without remote requests. Verify asset rights and simulation labels.
- **TC-NFR-11** · Responsive access. At 360, 768 and 1440 px complete the main tasks by keyboard, with labelled errors, visible focus, no page overflow and text alternatives for charts.
- **TC-NFR-12** · Consistency. Show committed changes in an open authorized view within five seconds under the baseline load. Refresh from persisted state after disconnect. No event reaches another organization.
- **TC-BR-11** · Commerce boundary. Quote acceptance or booking submission cannot move stock, approve relocation, release held doses, charge money or trigger a real shipment.
- **TC-BR-12** · Privacy. A tracking code is read-only and limited to masked milestones. Never grant account or lot access from a public reference or contact email alone.
- **TC-BR-13** · Truthful presentation. Identify training data, estimates and simulated services on all relevant surfaces. Prohibit fabricated commercial claims, certifications, customers, ratings, testimonials and partnerships.

Run Playwright from / through quote, staff issue, customer acceptance, booking, staff planning, dispatch, simulated transit breach and receipt. Compare the anonymous, customer and employee views against the same shipment ID without exposing that ID publicly. Assert a single stock debit, one notice per audience and no automatic disposition. Race two approvals, kill the worker between commit and delivery, retry, then revoke tracking and customer access. Verify foreign IDs, stale revisions, expired codes, copied QR links, oversized forms, hostile text, support note leakage and disconnected browsers. Repeat prior regression suites and validate a populated M11 database upgrade and isolated restore. Record actual results before each PR.

## M12 - Independent customer access and employee entry

FR-31 and FR-36. Admin provisioning, session isolation and immediate revocation tested. Next build and 24 tests passed including Edge staff navigation.

## M13 - Review customer quotes and support cases

FR-29 FR-35 BR-12. Build and regression suite passed including duplicate intake, verified one-time claims, superseded quotes, private messages and cross-organization denial.

## M14 - Link customer bookings with staff allocation and inventory

FR-30 FR-32 BR-11. Tested accepted quote conversion, direct requests, withdrawal, invalid destination and concurrent reservation. Build and full suite passed.

## M15 - Private shipment evidence and revocable public tracking

FR-28 FR-33 FR-34. Verified custody-bound samples, handling review, receipt, durable milestones, expired and revoked share codes and foreign-account denial. Build and suite passed.

## M16 - Activate public logistics homepage and verify connected workflows

FR-26 FR-27 NFR-10 to NFR-12 BR-13. Offline build and 30 tests passed, including responsive Edge public journey and simulated transit review. See VERIFICATION.md for limits.

## M16 - Align homepage layout and motion with Polarline recording

FR-26 and NFR-10 to NFR-12. Compared the local page with the supplied desktop clip. Adjusted hero, map, imagery, support, section proportions and staggered motion. Build and 30 tests passed including Edge scroll reveals, reduced motion and responsive widths. See DESIGN_PREVIEW.md for intentional differences.

## Require owner OTP for six-digit tracking and simplify demo access

FR-28 BR-12 FR-36. Production build and 31 tests passed. Verified the migration on both database copies, all demo task selectors and an owner-verified lookup on the running training service. The 4-digit OTP is delivered in the private customer inbox. No external SMS. D19 replaces legacy share links.
