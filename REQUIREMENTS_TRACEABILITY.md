# Requirements coverage
Approved scope. M1 partially covers TC-NFR-06 through tests/test_foundation.py (isolated foundation restore). See VERIFICATION.md for executed coverage and remaining gaps. TC numbers match source identifiers. UC references inherit their linked FR tests.
|ID|Planned owner|Test|Expected outcome|
|---|---|---|---|
|FR-01|Registry|TC-FR-01|Register facilities, refrigerators and unique sensor IDs; assign responsible staff.|
|FR-02|Devices|TC-FR-02|Validate device credentials and facility mapping before accepting data.|
|FR-03|Identity|TC-FR-03|Authenticate active users with hashed passwords and expiring sessions.|
|FR-04|Identity|TC-FR-04|Allow administrators to assign roles and revoke access.|
|FR-05|Ingest|TC-FR-05|Accept timestamped temperature, power, door and battery readings; reject invalid data and deduplicate retries.|
|FR-06|Monitor|TC-FR-06|Display latest readings, sensor freshness and configured limits in real time.|
|FR-07|Forecast|TC-FR-07|Estimate time to a limit using recent trends; show insufficient data when appropriate.|
|FR-08|Incidents|TC-FR-08|Create incidents for excursions, missing readings or predicted breaches; notify assigned officers.|
|FR-09|Routing|TC-FR-09|Escalate unacknowledged alerts to the facility manager after a configurable interval.|
|FR-10|Incidents|TC-FR-10|Record acknowledgement, corrective actions and authorised resolution.|
|FR-11|Ledger|TC-FR-11|Track vaccine batches, expiry, quantity, storage profile and shipment custody.|
|FR-12|Quality|TC-FR-12|Flag affected batches for quarantine and quality review; never automatically certify usability.|
|FR-13|Reports|TC-FR-13|Show historical readings and audit logs; export filtered CSV reports.|
|FR-14|Relocation|TC-FR-14|Recommend alternative facilities using available capacity and estimated distance; require approval.|
|FR-15|Replay|TC-FR-15|Import validated historical CSV data or generate labelled demo readings; audit sensitive actions.|
|NFR-01|Identity|TC-NFR-01|Reject unauthenticated requests; hash passwords and enforce role checks.|
|NFR-02|Scope|TC-NFR-02|Deny cross-facility access in all negative permission tests.|
|NFR-03|Dashboard|TC-NFR-03|95% of dashboard requests complete within 2 seconds under the stated workload.|
|NFR-04|Ingest|TC-NFR-04|Repeated sensor message IDs create one reading; invalid input creates none.|
|NFR-05|Worker|TC-NFR-05|Detect a missing heartbeat within the configured timeout; display stale status.|
|NFR-06|Backup|TC-NFR-06|Restore a local backup within 10 minutes in a documented test.|
|NFR-07|UI|TC-NFR-07|Support keyboard navigation, labelled controls and non-colour status indicators.|
|NFR-08|Replay|TC-NFR-08|Replay 100 sensors at one reading per 5 seconds without losing accepted readings.|
|NFR-09|Routing|TC-NFR-09|Display an alert within 5 seconds of an accepted triggering reading.|
|IF-01|UI|TC-IF-01|Responsive dashboard, filters, charts and role-specific forms.|
|IF-02|Ingest|TC-IF-02|JSON with sensor ID, timestamp, temperature and optional telemetry; return validation errors.|
|IF-03|CSV|TC-IF-03|Validate headers, timestamps and numeric values; retain source labels and report rejected rows.|
|IF-04|Events|TC-IF-04|Push readings and incident updates; reconnect and refresh after interruption. Local in-app alerts only.|
|BR-01|Profiles|TC-BR-01|Use vaccine-specific approved storage profiles; demo default is 2–8°C.|
|BR-02|Heartbeat|TC-BR-02|Never interpret a missing reading as a safe temperature.|
|BR-03|Ingest|TC-BR-03|Reject duplicate sensor message IDs without duplicating incidents.|
|BR-04|Routing|TC-BR-04|Route alerts to assigned staff and escalate on timeout.|
|BR-05|Quality|TC-BR-05|Quarantine exposed batches pending quality officer assessment.|
|BR-06|Approvals|TC-BR-06|Require human approval before relocation or release.|
|BR-07|Replay|TC-BR-07|Label simulated and imported data; preserve original timestamps and provenance.|
|FR-16|Settings|TC-FR-16|Verify all outcomes in SRS §11 Settings including negative paths where specified.|
|FR-17|Worker|TC-FR-17|Verify all outcomes in SRS §11 Worker including negative paths where specified.|
|FR-18|Diagnostics|TC-FR-18|Verify all outcomes in SRS §11 Diagnostics including negative paths where specified.|
|FR-19|Simulation|TC-FR-19|Verify all outcomes in SRS §11 Simulation including negative paths where specified.|
|FR-20|Lifecycle|TC-FR-20|Verify all outcomes in SRS §11 Lifecycle including negative paths where specified.|
|FR-21|Inventory|TC-FR-21|Verify all outcomes in SRS §11 Inventory including negative paths where specified.|
|FR-22|Transport|TC-FR-22|Verify all outcomes in SRS §11 Transport including negative paths where specified.|
|FR-23|Response|TC-FR-23|Verify all outcomes in SRS §11 Response including negative paths where specified.|
|FR-24|Reports|TC-FR-24|Verify all outcomes in SRS §11 Reports including negative paths where specified.|
|FR-25|Monitoring|TC-FR-25|Verify all outcomes in SRS §11 Monitoring including negative paths where specified.|
|BR-08|Quality|TC-BR-08|Held stock cannot issue after transfer until QC release.|
|BR-09|Custody|TC-BR-09|Dispatch alone never records destination acceptance.|
|BR-10|Rules|TC-BR-10|Gap prevents continuous exposure inference.|

M2 — FR-03 and FR-04 implemented. Six pytest passes including Edge login, negative permissions, expiry and revocation. Next build passed.

M3 — FR-01 and FR-16 registry and policy checks passed including credential secrecy, duplicate sensor and stale version. Unit limits and capacity set at registration. Build and suite passed.

M4 — FR-02 FR-05 FR-17 to FR-20 foundation. Tested duplicate handling, credentials, archival, pause, engine reopen and demo reset isolation. Scenario outcomes depend on later modules. Full build and suite passed.

M5 — FR-06 IF-04 scoped snapshots and WebSocket reconnect tested. Full build and suite passed.

M6 — FR-08 to FR-10. Fixed delayed escalation when a second critical reason arrives. Sustained escalation, single incident, duplicate deadline, acknowledgement and blocked early closure tested. Build and regression suite passed.

M7 — FR-11 FR-12 FR-21. Concurrent competing debits, stock conservation, protective hold and blocked release tested. Build and regression suite passed.

M8 — FR-14 FR-22 BR-09. Tested insufficient capacity, split dispatch, approval, transit exposure, receipt with hold and duplicate rejection. Build and suite passed.

M9 — FR-07. Synthetic warming and cooling, flat, sparse gap and forced model failure tests. Deterministic critical alarm survived. Build and suite passed.

M10 — FR-13 FR-15 and report queries. Tested invalid headers, duplicates, replay provenance, ten report queries and spreadsheet escape. Build and suite passed.

## Evidence index

|Requirements|Implementation|Executed suites|
|---|---|---|
|FR-01–04, FR-16, NFR-01–02|auth, registry|access, registry, boundaries, monitor|
|FR-05–07, FR-17–20, FR-25, IF-01–02, IF-04|telemetry, monitor, analysis, app/Monitor|browser, monitor, telemetry, worker, analysis|
|FR-08–10, FR-23, BR-02–04, BR-10|incidents and telemetry|response, boundaries, worker, walkthrough|
|FR-11–12, FR-14, FR-21–22, BR-01, BR-05–06, BR-08–09|inventory, transport, study|stock, transport, walkthrough|
|FR-13, FR-15, FR-24, BR-07, IF-03|reports, storage|reports, foundation|
|NFR-03–09|worker, UI and database|benchmark.py, browser, foundation, worker, telemetry|

These mappings identify relevant coverage. They do not certify every alternative or non-functional target. See VERIFICATION.md.

M11 — 22 tests passed on clean and offline Windows installs. Production builds passed. Exercised headless alerts, crash recovery, shipment and quality workflow, QR, paired replay, browser and 3 accelerated benchmarks. See VERIFICATION.md for remaining limits.

## Approved public extension · see M12–M16 results below

|Requirement|Planned component|Acceptance case|
|---|---|---|
|FR-26|Public home|TC-FR-26|
|FR-27|Service discovery|TC-FR-27|
|FR-28|Public tracking|TC-FR-28|
|FR-29|Quotes|TC-FR-29|
|FR-30|Bookings|TC-FR-30|
|FR-31|Customer identity|TC-FR-31|
|FR-32|Operational fulfillment|TC-FR-32|
|FR-33|Shipment evidence|TC-FR-33|
|FR-34|Notifications|TC-FR-34|
|FR-35|Support|TC-FR-35|
|FR-36|Employee entry|TC-FR-36|
|NFR-10|Offline presentation|TC-NFR-10|
|NFR-11|Responsive access|TC-NFR-11|
|NFR-12|Consistency|TC-NFR-12|
|BR-11|Commerce boundary|TC-BR-11|
|BR-12|Privacy|TC-BR-12|
|BR-13|Truthful presentation|TC-BR-13|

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
