# Phase 2 in progress

User approved essential milestones plus QR passport and paired replay, including D08. Merge every verified milestone by PR into develop. No main integration or release.

## M1 verified

Windows Python 3.12.10 clean install in a separate directory and offline rerun in workspace succeeded. Three tests passed in both environments. Live loopback health returned 200 ready and Uvicorn shut down cleanly. See README for commands. M1 covers infrastructure only.

Next is M2 sessions, role enforcement, facility scopes, revocation and access tests. No user accounts, frontend, monitoring worker or clinical workflow yet. Open issues include the Starlette test client deprecation warning, operational-scale restoration, SQLite load limits, dataset rights and unattended notification reach.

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
