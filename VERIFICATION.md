# Academic prototype verification

## Reproduce locally

Run .\setup.ps1. Then use .\.venv\Scripts\python with -m pytest -q, benchmark.py or evaluate.py. The browser suite requires Edge. Tests create temporary SQLite databases and do not reset the local workspace.

|Evidence|Test surface|
|---|---|
|test_foundation, test_boundaries|Upgrade, backup, corruption, abrupt process exit, invalid and delayed telemetry, configuration revision|
|test_access, test_registry|Six roles, session expiration, redaction, revocation, login, device and site assignment|
|test_telemetry, test_worker|Autonomous escalation, deterministic drills, replay state, duplicate and conflict, invalid credentials, archive readback and reset|
|test_monitor, test_browser|Scoped snapshots, socket connectivity and reconnect, real Edge login and navigation, sign-out|
|test_response, test_stock|Earliest deadline, repeated escalation sweep, conflicting debits, review hold, early release denial|
|test_transport, test_walkthrough|Split shipment, insufficient capacity, blocked dispatch, QC approval, vehicle excursion, duplicate receipt, full power drill, QR generation and paired comparison|
|test_analysis, test_reports|Trend calculations and failure isolation, invalid CSV, duplicate detection, provenance, report queries, safe export|

## Accelerated performance

Windows, Python 3.12.10, FastAPI TestClient and local SQLite. Each run starts with 100,000 readings. One writer executes 360 synthetic five-second cycles for 100 sensors. Ten authenticated clients each request one dashboard snapshot while writes proceed. The test asserts 136,000 readings, checks a backup and restores to a fresh path. Times below are seconds.

|Run|36,000 new samples|Dashboard p95|Restore|
|---|---:|---:|---:|
|1|24.01|0.528|0.694|
|2|21.40|0.463|0.560|
|3|20.66|0.487|0.633|

Earlier p95 reached 9.24 s when every sensor returned its full chart. Only the selected unit now returns chart history. The accelerated runs met the two-second API and ten-minute restore targets on this workload. They measure server responses in-process. They do not establish sustained production throughput, network latency, memory ceilings or performance for ten continuously active browsers. The wall-clock endurance protocol in TEST_PLAN.md remains separate.

## Forecast evaluation

Five-second artificial series, 180 points each. Includes warming, freezing, stable traces and a reversible rise. Score the first warning against the first crossing within a 600-second horizon. No observed crossing means an alarm is counted as unmatched. In the development set (seed 1097), increasing minimum fitted movement from 0.15 to 0.30 °C reduced alerts from 118 to 94 and matched events from 79 to 74. The setting is adjustable. Use evaluate(27991) in evaluate.py to repeat the separate synthetic check.

|Method|Alarms|Matched of 80|Median lead|Mean absolute crossing error on matches|
|---|---:|---:|---:|---:|
|Trend|95|75|130 s|53.19 s|
|Last two samples|120|76|185 s|112.15 s|
|Persistence|0|0|Unavailable|Unavailable|

The trend check matched 78.9% of its alerts and detected 93.75% of crossings. It missed five and produced 20 unmatched warnings. Real devices, external datasets and vaccine potency were not evaluated. Only deterministic rules enforce temperature alarms.

## Boundaries for review

- Delivery is local. SMS and email are labelled simulations. Browser closure does not stop backend processing. No service runs while the backend is shut down.
- One primary facility per staff login, one sensor per unit and one allocated stock slice per shipment. Multiple lots require separate shipments. The comparison estimates dose-minutes on the same trace. It does not predict damage.
- Inventory availability and capacity use integer units. Routing uses coordinates and estimated speed. Operators must check displayed hours, road access and shared power constraints. Maintenance records are incident actions.
- Hourly summaries and compressed raw archives share SQLite. The configured storage budget pauses training generation. Live ingestion and protected records require operator monitoring and additional disk if necessary. Raw reports show at most 1,000 results. Compacting old records affects detailed query availability.
- Sign-in is local HTTP on loopback with rotating in-memory signing keys. The workstation owner can change files. No external security certification or medical validation. Do not deploy or use for clinical decisions.

## Final executions

The same 22 tests passed in an independent Windows install (22.47 s) and after an offline setup in the project workspace (33.97 s). Both production frontend builds succeeded. In a separate real Edge smoke test on the training service, the QR image loaded and a power-loss drill reached an escalated incident with 100 held training doses after 60 simulated samples per device. The browser smoke test stopped the simulation clock using Pause. Full multi-role state transitions were exercised separately through the API.

## M16 integration check

Offline setup, migrations, production frontend build and 30 tests passed. The Edge walkthrough covered mobile and desktop public entry, quote and claim, customer booking, tracking and simulated transit evidence with staff and sensor actions exercised through the API. Upgrade and restore on a copy of the existing demo retained 420 readings, 31 staff accounts, stock, incident and simulation time. The original demo was not reset.

These checks do not establish production readiness. No repeat of the combined public traffic benchmark, physical shipment, real payment, live GPS or external messaging test was performed.

## D20 portal checks

A copy of the demo with 405782 was exercised through Edge as the assigned driver. A simulated 9.5 °C reading started the watch. The driver recorded an acknowledgement. With the browser closed, a backend tick after 300 simulation seconds escalated the unresolved excursion, recorded a separate monitoring failure and retained Hold on slice 4. Real Telegram delivery requires pairing and has not been verified. The static route represents the leg and does not use GPS.
