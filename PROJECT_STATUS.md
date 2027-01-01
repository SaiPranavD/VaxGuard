# VaxGuard AI status

The approved academic scope covers M1–M16 plus QR passport and paired replay. User approval covers verified PR merges into develop. No main integration, external deployment or release authorised.

## Current handoff

Use DEMO.md for operations, VERIFICATION.md for performance, test evidence and limitations, and API.md for the actual route table. Clean setup and offline rebuild passed. The application includes a local monitoring worker, a separate training service, six roles and the integrated transfer and quality review flow. The end-to-end API drill and browser navigation tests are distinct. The full set of original acceptance targets has not been certified.

Remaining verification includes the sustained wall-clock performance protocol, a full independent security and accessibility review and any future real-world validation. Principal implementation limitations are local-only notifications, one slice per shipment, operating hours reviewed by the operator, a 1,000-row report window and storage monitoring for protected records.
## M1 verified

Windows Python 3.12.10 clean install in a separate directory and offline rerun in workspace succeeded. Three tests passed in both environments. Live loopback health returned 200 ready and Uvicorn shut down cleanly. See README for commands. M1 covers infrastructure only.

M2 and later checkpoints follow.

## M2 • Staff access and revocable sessions

FR-03 and FR-04 implemented. Six pytest passes including Edge login, negative permissions, expiry and revocation. Next build passed. Next: M3 registry.

## M3 • Register facilities and devices with versioned operating policy

FR-01 and FR-16 registry and policy checks passed including credential secrecy, duplicate sensor and stale version. Unit limits and capacity set at registration. Build and suite passed. Next: M4 telemetry.

## M4 • Persist simulated telemetry and device ingestion

FR-02 FR-05 FR-17 to FR-20 foundation. Tested duplicate handling, credentials, archival, pause, engine reopen and demo reset isolation. Scenario outcomes depend on later modules. Full build and suite passed. Next: M5 monitoring.

## M5 • Live scoped monitor and temperature chart

FR-06 IF-04 scoped snapshots and WebSocket reconnect tested. Full build and suite passed. Next: M6 rules.

## M6 • Route excursions and track corrective action

FR-08 to FR-10. Fixed delayed escalation when a second critical reason arrives. Sustained escalation, single incident, duplicate deadline, acknowledgement and blocked early closure tested. Build and regression suite passed. Next: M7 quality.

## M7 • Transactional stock, review holds and QC

FR-11 FR-12 FR-21. Concurrent competing debits, stock conservation, protective hold and blocked release tested. Build and regression suite passed. Next: M8 custody.

## M8 • Reserve compatible storage and transfer custody

FR-14 FR-22 BR-09. Tested insufficient capacity, split dispatch, approval, transit exposure, receipt with hold and duplicate rejection. Build and suite passed. Next: M9 forecast.

## M9 • Explain projected temperature crossings

FR-07. Synthetic warming and cooling, flat, sparse gap and forced model failure tests. Deterministic critical alarm survived. Build and suite passed. Next: M10 data.

## M10 • Validate and replay CSV with scoped reporting

FR-13 FR-15 and report queries. Tested invalid headers, duplicates, replay provenance, ten report queries and spreadsheet escape. Build and suite passed. Next: M11 integration.

## M11 • Verify integrated cold chain drill, QR passport and paired replay

22 tests passed on clean and offline Windows installs. Production builds passed. Exercised headless alerts, crash recovery, shipment and quality workflow, QR, paired replay, browser and 3 accelerated benchmarks. See VERIFICATION.md for remaining limits. Next: Human review before any release.

## Public extension

Approved under D17. The earlier design preview is now the root website. Customer accounts, request queues, quotations, bookings, support, scoped tracking and inbox updates share the existing environment database. No authorization for release or main integration.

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

## D19 · Owner verification and demo sign-in

FR-28, BR-12 and FR-36. Migration 0016 backfills unique shipment numbers and derives booking owners from the original authenticated commands. Retire legacy shares. Public status requires a fresh challenge plus an inbox OTP. Internal transfers have no customer access. OTPs are transient local demo data in SQLite, never SMS or email. Limit verification to three attempts, five minutes and one success. The owner can dismiss a request. Demo operations use task and facility selectors over existing scoped identities. Separate staff approvals remain in force. Shared training credentials are unsuitable for production.

## Require owner OTP for six-digit tracking and simplify demo access

FR-28 BR-12 FR-36. Production build and 31 tests passed. Verified the migration on both database copies, all demo task selectors and an owner-verified lookup on the running training service. The 4-digit OTP is delivered in the private customer inbox. No external SMS. D19 replaces legacy share links.

- D20 · M17 - Group employee tools under four modules and add scoped fleet dashboard

- D20 · M18 - Assign transport teams and show scoped shipment telemetry and forecasts

- D20 · M19 - Persist five-minute shipment watches and add opt-in Telegram delivery

- D20 · M20 - Connect response history, quarantine controls and relocation with recovery checks

- D20 · M21 - Complete employee reporting, route overview and private Telegram pairing with 37 passing tests
