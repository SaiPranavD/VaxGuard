# Scope for approval

One developer, focused engineering hours including feature tests and integration. Estimates assume Windows, four CPU cores, 8 GB RAM minimum planning envelope, 16 GB preferred, 10 GB free plus measured archive needs. No GPU. Shared process costs are not additive. Actual resource use unknown.

|Essential milestone in order|Hours|Dependency and resource driver|Exit evidence|
|---|---:|---|---|
|M1 Windows setup, migrations, audit, backup|10–16|Python, Node, SQLite disk|Clean install and isolated restore|
|M2 Sessions, roles and scope|10–16|M1, password hashing RAM|Revocation and negative matrix|
|M3 Sites, devices, settings|10–14|M2, indexed configuration|Versioned policy and assignments|
|M4 Ingestion, simulation, retention and diagnostics|20–30|M3, sustained disk writes|Headless restart and safe reset|
|M5 Dashboard, history and live events|12–18|M4, browser chart memory|Reconnect and scoped counts|
|M6 Rules, alerts, repair and incidents|16–24|M4–5, deadline scans|Escalation and verified recovery|
|M7 Inventory, exposure and QC|18–28|M6, transaction locks|Split-lot hold and reconciliation|
|M8 Transport, custody and relocation|20–32|M7, local distance and reservations|Approved transfer through receipt|
|M9 Trend forecast and evaluation|10–16|M4, M6, CPU windows|Lead-time report and outage fallback|
|M10 CSV replay and reports|12–20|M4–9, bounded staging disk|Bad rows isolated and exports reconciled|
|M11 Offline walkthrough, accessibility, performance and fixes|18–28|All, browser and load runner|Full test record for human review|

Essential total **156–242 hours**. Audit starts early because later actions require evidence. Forecasting follows deterministic response so a failed model cannot block the core drill. Include all SRS requirements and §11 extensions. Use simple repair records, batch history, simulated messaging and vehicle readings throughout.

|Additional feature|Tier and hours|Dependency, resource and trade-off|
|---|---|---|
|Authenticated QR batch passport|Advanced 4–7|M7–8, small local encoder, scanning convenience|
|Paired replay and response comparison|Advanced 8–14|M9–10, twice the scenario storage, demonstrates impact|
|Door and cooling anomaly indicators|Advanced 8–14|M9, CPU cycle windows, needs sufficient history|
|Simulated GPS, delay and shipment risk view|Advanced 8–14|M8, local waypoints, estimated travel only|
|Preventive schedules and recurring incident analysis|Advanced 8–16|M6, job storage, limited failure labels|
|Demand forecasting and facility comparisons|Optional 8–16|M10, historical aggregates, sparse demand|
|Local timeline summaries|Optional 3–6|M6, templates, review omissions|
|PDF reports and dark theme|Optional 8–16|M11, rendering and visual QA|
|Trained equipment failure classifier|Optional 20–40+|Labelled failures and CPU training, defer until data exists|

Recommend essentials plus QR and paired replay **168–263 hours**, roughly 12–18 weeks at 15 hours/week rounded up. If time is tighter, keep essentials first. Optional and remaining advanced items need separate selection. No live routing, LLM or paid service required.

Phase 2 gates each milestone on integrated UI/API where relevant, persistence, permissions, negative paths, executed tests, fixes, docs and verified Git checkpoint. Phase 3 reruns full verification. Phase 4 requires separate human release approval.
