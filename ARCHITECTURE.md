# Local architecture proposal

```mermaid
flowchart LR
 UI[Next.js browser] <-->|REST and WebSocket| API[FastAPI]
 Sim[Seeded generator and replay] -->|Device contract| API
 API --> Domain[Authorisation and domain services]
 Worker[Local scheduler] --> Domain
 Domain --> DB[(SQLite)]
 DB --> Worker
 Worker --> Events[Scoped updates and local inbox]
 Events --> UI
```

Use React, TypeScript, Tailwind, shadcn/ui and Recharts with local fonts. One FastAPI process owns Pydantic validation, SQLAlchemy transactions, Alembic migrations and a lifespan-managed scheduler. Serve on loopback with a same-origin frontend proxy. No broker or internet dependency. Keep CPU-heavy model fitting offline. Separate operational and demonstration launches by fixed database path, signing key, credentials and ports.

## Processing order

1. Authenticate device and bind its assignment at event time. Persist accepted sample, update current state only for fresh data, evaluate product rules and enqueue forecast work in one transaction. Use receipt time for liveness. Late samples trigger retrospective exposure review without rolling current state back.
2. Power loss opens an equipment incident immediately. Link predicted and measured risks to the same active equipment episode, retaining individual reasons and highest severity. A new critical condition requires fresh acknowledgement. Create per-profile exposure intervals and join historical occupancy, including moved stock. Apply protective holds and queue QC. Notify through a durable outbox after commit.
3. Route to assigned officer or admin fallback, then manager on timeout. Missing manager goes to admin. Persist reminder attempts with capped backoff and expose exhausted failures. The inbox is authoritative. Simulated SMS/email only log previews. No browser means no external warning reaches staff.
4. Worker claims due jobs by conditional lease, renews during work and retries expired leases at startup. Unique effect keys prevent repeated escalation. Scan overdue heartbeats before reporting healthy. Persist scenario time, seed cursor and next due event. Pause freezes demo deadlines only. On shutdown stop intake, drain bounded work and release leases. Crash recovery replays pending effects. Backend downtime cannot provide continuous monitoring.
5. After repair verify fresh recovery, require authorised review and preserve separate QC holds. Reopen a new episode for recurrence. Publish committed change IDs only. Reconnect with backoff and reload scoped snapshots.

## Analytics proposals

|Capability and value|Data and method|Cost, limits and verification|
|---|---|---|
|Early warning and unit priority|Fit recent fresh samples against elapsed time with NumPy. Divide remaining margin by directional slope. Show slope, horizon, residual spread and sample count|Low CPU. Suppress flat, sparse, stale or unstable fits. Compare with persistence and last-pair slope on forward splits|
|Abnormal cooling and maintenance|Compare recovery times and door counts with unit median and median absolute deviation|Low CPU, needs repeated cycles. Test injected faults and benign door openings. No equipment lifetime claims|
|Exposure and incident priority|Order by measured severity, unacknowledged time and affected quantity. Show duration and unknown gaps|Indexed joins. Review against hand-calculated overlaps. No probability of damage|
|Relocation|Filter profile, capacity, operating hours, health, shared outage and vehicle availability. Rank by estimated travel time then free capacity and ID|Linear scan plus sort. Local great-circle distance and configured speed ignore road conditions. Test ties, infeasible routes and concurrent reservation|
|Expiry and facility comparison|FEFO and projected surplus from issue history, excursions per monitored hour with coverage|Low CPU. Sparse demand or missing coverage suppress comparisons. Backtest actual expiry counts|
|Patterns, summaries and what-if|Group recurring faults, render timeline templates and replay paired scenarios|Local SQL and bounded replay. Compare with source events and fixed seeds. Results depend on scenario assumptions|

Use pandas and scikit-learn only for evaluation or a justified challenger. Hold out entire devices and later periods, separate seeds, prohibit future features. Report event precision, recall, false alarms per device-day, median lead time, crossing-time MAE on matched events and abstention rate. Count missed events separately. Freeze horizon and matching rule before testing. Forecast exceptions mark unavailable and leave deterministic processing intact.

## Approved extension · three entry points

Serve the local HTML design at / and /services and static Next.js routes /track, /quote, /book, /support, /customer and /employee through the existing loopback FastAPI service. Support direct navigation and reload for exported paths. Move existing staff entry and preserve authenticated QR deep links. Never send a QR lot lookup to anonymous tracking. Keep one SQLite database per environment shared by all three views. Preserve separate keys, cookies, training records and reset protection between environments.

```mermaid
flowchart LR
  Public[Public site] --> API[FastAPI]
  Customer[Customer portal] --> API
  Employee[Employee portal] --> API
  API --> Scope[Session and ownership checks]
  Scope --> Cases[Quotes bookings and support]
  Cases --> Transport[Existing inventory and shipment services]
  Worker[Sensor worker] --> Incidents[Rules incidents and QC]
  Transport --> DB[(Shared SQLite)]
  Incidents --> DB
  Cases --> DB
  DB --> Views[Scoped timelines and inbox]
  Views --> Customer
  Views --> Employee
```

Extract transport planning from its route into a transaction-aware service reused by booking approval and staff planning. Append the source event, audit entry and durable audience-specific notification in the same transaction. Inbox delivery commits locally with the business event. Refresh authorized views after commit and reload on reconnect. Customer updates use authenticated polling. Existing staff socket access remains restricted. Anonymous tracking reads a small allowlisted projection on demand. No external services are required.

## D20 shipment escalation

Revisions 0017 and 0018 assign vehicle officer and origin manager, pin shipment readings, and persist a distinct watch per shipment and fault episode. The SQLite worker checks the original 300-second deadline even after restart. Recovery and acknowledgement must both occur by that deadline. The sender runs separately from sensor evaluation. The demo uses simulated time, including pauses. Telegram is opt-in for training only.
