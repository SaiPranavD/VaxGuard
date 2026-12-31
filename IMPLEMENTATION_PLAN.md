# Approved roadmap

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

Approved essentials plus QR and paired replay **168–263 hours**, roughly 12–18 weeks at 15 hours/week rounded up. If time is tighter, keep essentials first. Optional and remaining advanced items need separate selection. No live routing, LLM or paid service required.

Phase 2 gates each milestone on integrated UI/API where relevant, persistence, permissions, negative paths, executed tests, fixes, docs and verified Git checkpoint. Phase 3 reruns full verification. Phase 4 requires separate human release approval.

## Proposed public extension · separate approval gate

Estimates are additional focused engineering hours including integration and tests. Use the installed Windows stack, local assets and existing SQLite worker. No cloud subscriptions or new runtime services. Increase disk allowance for bundled imagery and test copies. Recheck memory and latency using the existing benchmark plus public traffic.

|Milestone|Deliverable and dependency|Hours|Exit gate|
|---|---|---:|---|
|M12|Shared design components, local photography and service content, route migration and separate customer identity on M11|18–28|Staff regression, keyboard navigation and account isolation|
|M13|Guest quote intake, claims, manager queue, support and inbox on M12|18–26|Quote expiry, ownership and private replies|
|M14|Direct and quote-based bookings, staff review, reservation and cancellation rules on M13|20–32|Concurrent approval and stock conservation|
|M15|Public share codes, customer shipment evidence, temperature timelines and event notifications on M14|18–28|Transit breach, privacy and reconnect tests|
|M16|Complete homepage activation, offline packaging, accessibility, demos and regression on M12–15|12–20|Every homepage action works, end-to-end drill and verified restore|

**Essential recommendation** · M12–M16, 86–134 hours. Keep the existing root until all public actions are connected. Verify and merge each milestone into develop by PR. Gate release separately.

**Advanced** · A redacted evidence export (6–10 h, M15, temporary file space), custody-leg replay (8–14 h, M15, browser memory) and pre-booking feasibility explanations (6–10 h, M14, indexed availability queries). These improve customer review but require additional privacy and stale-data tests.

**Optional** · Saved shipping templates (4–8 h, M14, local storage tables) and multilingual content (10–18 h, M16, local translations and language review). Defer live maps, payments, external messaging and real carrier integrations. Automatic pricing would require approved tariffs. Manager-issued simulated quotes avoid inventing commercial rates.
