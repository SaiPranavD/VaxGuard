# Storage design

All primary keys are stable IDs. Use foreign keys on every connection, restrictive deletes, UTC instants, versioned settings and effective-dated assignments. Preserve deactivated records. Use fixed-point Celsius and integer quantities with explicit units. Persist transaction time separately from source and scenario time.

```mermaid
erDiagram
 Facility ||--o{ Refrigerator : contains
 Refrigerator ||--o{ SensorAssignment : hosts
 Sensor ||--o{ SensorAssignment : maps
 Sensor ||--o{ Reading : emits
 VaccineBatch ||--o{ StockSlice : splits
 StockSlice ||--o{ Occupancy : occupies
 Shipment ||--|{ ManifestLine : includes
 StockSlice ||--o{ ManifestLine : travels
 Shipment ||--o{ CustodyEvent : records
 Incident ||--o{ Notification : routes
 Incident ||--o{ Exposure : identifies
 StockSlice ||--o{ Exposure : experiences
 Exposure ||--o{ QualityDecision : receives
```

|Tables|Keys and invariants|
|---|---|
|User, Grant, Session, Facility, Vehicle, Refrigerator, Sensor|Unique login and device serial. Grants join user, role and scope. One active sensor assignment to unit or vehicle. Reject overlapping intervals|
|ProfileVersion, SettingsVersion, Reading, Forecast, ImportRun|Unique sensor/message pair, payload digest, source, observed and received time. Forecast references window and rule version. Index sensor/time and import/row|
|VaccineBatch, StockSlice, Occupancy, Movement|Unique manufacturer/product/lot, expiry after manufacture, positive movement quantity, nonnegative balances. Occupancy uses half-open intervals indexed by location/start/end. Preserve split ancestry|
|Shipment, ManifestLine, CustodyEvent, Relocation, Reservation|Unique shipment/sequence and command ID. Positive allocation. One active reservation per transfer line. Store packed volume per unit and reserve volume against usable capacity|
|Incident, Alert, Notification, Repair, Exposure, QualityDecision|Unique active episode per equipment via partial index. Index owner/state/deadline. Record trigger, severity, evidence, action, reviewer and reason. Unique alert/recipient/stage/attempt|
|Job, Outbox, Scenario, AuditEvent, HourlySummary|Unique effect key, index state/due time. Append actor, target, outcome, redacted changes and correlation ID. Unique sensor/hour/profile/source summary|

Use WAL, bounded busy retry and short immediate write transactions. Recheck grants, expected version, hold, expiry, profile and capacity under lock. Conditional debit, credit or transit posting, ledger, custody, audit and outbox commit together. Fail on zero affected rows. Repeated matching command returns saved response. Different body with same key conflicts. Reconcile opening plus signed movements against physical counts. Prevent double counting reservations and received stock.

At 20 samples/s expect 1,728,000 rows/day. Measure actual bytes per row including indexes and WAL before sizing. Partition logically by UTC day. Each hour retain min/max, mean, count, missing span and time outside each bound. Pin trigger samples, pre/post context, rule versions, exposure and custody links independently. Archive closed days in checksummed compressed files with row count and range manifest. Verify readback before chunked deletion. Recompute affected buckets on late arrivals. Retain message fingerprints through allowed retry window and reject older live retries. Never silently discard evidence.

Set raw age, archive quota and free-space alarm in admin settings. Rotate only expired unprotected archives. Require export or added space when protected records fill the quota. Pause simulation before exhaustion and visibly report inability to persist. Periodically checkpoint WAL. Use SQLite online backup plus manifests, restore into a separate directory and compare integrity, foreign keys, counts and pending deadlines before switching.

## Implementation notes

See migrations/versions for the authoritative SQLite schema. A unit combines equipment and one sensor assignment. The clock, risk, health, incidents, notices and actions tables hold scheduler state and durable inbox delivery. Stock rows represent slices. history_windows and parent links support retrospective exposure checks. A shipment holds a single slice reservation, with separate custody events. Stock capacity uses counts. Hourly payloads are compressed inside archive with SHA-256 and readback before removal. The stored summaries cover extrema, average and count. WAL growth and backup space are outside the training budget. Human intervention remains necessary for protected data growth.

## Proposed additive migration for the customer experience

|New relation|Keys and protections|
|---|---|
|organization, customer_account, membership, customer_session|Independent customer login and revocation. Unique active account/organization pair. Keep current staff role constraint intact.|
|quote_request, quote_revision|Optional guest owner until verified claim. Unique quote/version. Snapshot requested route, conditions, quantity and expiry. Store amount in minor units with currency. Preserve issued terms.|
|booking|Required organization, optional accepted revision, assigned site, version and unique nullable shipment FK. Ensure revision ownership matches. A quote revision converts once.|
|tracking_grant, claim_grant|Separate purpose-specific token digests, expiry, revocation and single-use claim state. No raw secrets in audit.|
|service_case, case_message|Verified owner or guest intake, assigned site, optional owned booking, author and explicit visibility per reply.|
|customer_event, inbox_item|Immutable source key, timestamp, approved message code and organization. Unique source event/audience and recipient/event. Index organization plus event sequence.|
|command_receipt|Unique actor, action and request key. Compare input digest before returning saved response.|

Index pending work by assigned site, state and creation time. Enforce owner consistency through composite keys or transactional checks. Validate capacity and version under the existing write lock. Roll back reservation, shipment, booking and notification together. Existing shipments stay internal until explicitly linked. No automatic customer access on migration. Verify backup and restore on a populated M11 copy. Extend confirmed demo reset in FK order, revoke training grants and preserve operational data. Retain required custody and QC evidence independently of contact-data cleanup.

## D19 · Owner verification and demo sign-in

FR-28, BR-12 and FR-36. Migration 0016 backfills unique shipment numbers and derives booking owners from the original authenticated commands. Retire legacy shares. Public status requires a fresh challenge plus an inbox OTP. Internal transfers have no customer access. OTPs are transient local demo data in SQLite, never SMS or email. Limit verification to three attempts, five minutes and one success. The owner can dismiss a request. Demo operations use task and facility selectors over existing scoped identities. Separate staff approvals remain in force. Shared training credentials are unsuitable for production.
