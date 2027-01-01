## Implemented interface in the academic prototype

The design below is the target contract. Current routes use /api/v1, JSON with direct objects or arrays and FastAPI detail errors. The deployed local API uses Unix seconds for sensor, simulation and operational timestamps. Audit events use ISO UTC. Every write needs X-VaxGuard set to 1. Use the session cookie for staff and X-Device-Key for devices.

|Read model|Write actions|
|---|---|
|GET /sessions/current, /users|POST /sessions, DELETE /sessions/current, POST /users, PATCH /users/{name}|
|GET /registry|POST /facilities, /equipment, /settings, /limits|
|GET /monitor?selected=A, WebSocket /events|POST /readings with sensor_id, message_id, observed_at, temperature_c and optional power, door_open, humidity_pct, battery_pct|
|GET /system|POST /simulation on demo only|
|GET /incidents|POST /actions|
|GET /inventory, /passport?lot=TRAIN-01|POST /batches, /adjustments, /decisions|
|GET /transport|POST /shipments, /custody|
|GET /reports?kind=temperature and optional site, start, end, export|POST /imports (raw UTF-8), /imports/{digest}/{speed}|
|GET /comparison with sensor, first, second, quantity|Demo only|

The UI reads field types, options and defaults from authorized form descriptions. A socket refreshes scoped snapshots instead of sending a domain event stream. Duplicate detection uses device message IDs, adjustment references, state transitions and database uniqueness. A universal command-key middleware and cursor pagination are not implemented.
# Proposed contracts

Prefix /api/v1. JSON responses contain data and request_id, list responses add next_cursor. Accept facility_id, from, to, severity, sort and bounded limit. UTC ISO 8601 with explicit offset on input. POST creates return 201, actions and GET return 200, queued work 202. Errors contain code, safe message, field_errors and request_id. Use 401 for invalid session, 403 for prohibited action, 404 for hidden object, 409 for version or transition conflict, 413 for size, 422 for invalid fields, 429 for throttling and 503 for persistence failure. Require Idempotency-Key on commands and expected_version for state changes.

|Method and resource|Input → result|
|---|---|
|POST /sessions, DELETE /sessions/current|Login and password → session cookie and scoped profile, logout revokes|
|GET/POST /users, /facilities, /equipment, /sensors, /vehicles, PATCH each /{id}|Role grants, location, capacity, profile or assignment → versioned record|
|POST /readings|Device credential, sensor_id, message_id, observed_at, temperature_c, optional humidity_pct, power, door_open, battery_pct → reading_id, freshness, incident_ids. Matching duplicate returns 200 without insertion|
|GET /dashboard, /equipment/{id}/history, /alerts, /incidents|Filters → scoped counts, samples, forecasts, deadlines or timelines|
|POST /incidents/{id}/actions, /repairs|Action, reason, evidence IDs, assignee → validated state and next deadline|
|GET/POST /batches, POST /movements, GET /batches/{id}/history|Profile, lot, dates, quantity or movement endpoints → balance and trace|
|POST /exposures/{id}/decisions|Hold, release or reject plus evidence and rationale → immutable decision|
|POST /relocations, /relocations/{id}/approvals|Slice IDs, candidate and signer context → ranked alternatives or reservation|
|POST /shipments, /shipments/{id}/events|Manifest, route, vehicle then dispatch or receipt with custody reference → current holder and status|
|POST /imports, /imports/{id}/replay|Multipart CSV and timezone → preview, errors and digest. Confirm digest and speed → job ID|
|POST /scenarios/{id}/actions|Start, pause, resume, stop or reset, seed and speed. Reset requires matching environment and confirmation nonce|
|GET /reports/{kind}, /audit, /jobs/{id}|Scoped filters and format → JSON, safe CSV or job progress|
|GET/PATCH /settings, GET /diagnostics|Versioned patch and reason → effective policy or admin health snapshot|
|GET /health|Minimal ready or unavailable|
|WS /events|Authenticated origin, cursor → event_id, kind, entity_id, version and occurred_at. Revalidate scope per event. Gap requires refetch|

Shipment transitions progress from planned to allocated, dispatched, in transit and received. Cancellation before dispatch frees reservations. Receipt requires destination authority and matching quantities. Discrepancies open investigation without closing custody.

## Implemented M12–M16 routes

Root / and /services serve the offline design. /quote, /book, /support, /track and /customer serve the customer application. /employee loads staff operations. Prefix API routes below with /api/v1. All writes require X-VaxGuard set to 1 and same-origin browser requests. Customer and employee sessions use separate cookies. Commercial dates use ISO inputs with offsets and Unix seconds in event fields. Simulation timestamps remain distinct from wall-clock request expiry.

|Routes|Behavior|
|---|---|
|GET /public/sites, POST /public/quotes, /public/cases|Registered locations, intake, one-time guest claim secret and idempotency key|
|POST /public/track|Send code (six-digit string) for an opaque challenge. Repeat with code, challenge and otp (four digits) for one masked phase, time and environment. Unknown numbers also receive a challenge.|
|POST /customer/sessions, GET/DELETE /customer/sessions/current|Sign in, inspect or revoke the customer session|
|GET/POST /employee/memberships, PATCH /employee/memberships/{login}|Administrator creates an organization membership or revokes access|
|GET /employee/requests, POST /employee/requests/{ref}|Site-scoped queue, verification, revisions, replies, private notes or closure|
|GET /customer/requests, POST /customer/requests/{ref}, /customer/claims, /customer/inbox/{id}/read|Organization records, versioned acceptance, public replies, verified claim and per-account inbox|
|POST /customer/bookings, /customer/quotes/{ref}/book, /customer/bookings/{ref}/withdraw|Direct request, exact accepted terms or pending withdrawal|
|POST /employee/bookings/{ref}/allocate|Validate site, profile, unit, stock, carrier, pickup expiry and capacity before one atomic linked reservation|
|GET /customer/shipments/{ref}, DELETE /customer/shipments/{ref}/otp/{id}|Original booker reads the shipment number, history and up to 500 samples or dismisses a pending OTP. GET /customer/requests includes active challenges for this owner only.|

The owner reference is the booking reference. Changes after allocation require an assigned support case. Customer polling runs every three seconds. Staff changes to the original custody routes generate customer events in the same transaction. No external messaging, payment provider or automatic release is involved.

## D20 training transport
GET /api/v1/journey/{code} scopes batch, crew, custody, readings and current forecast to the staff manifest. GET /api/v1/watches returns the scoped journal and backend clock. POST /api/v1/watches/{id} accepts note and acknowledge. Driver or caretaker can acknowledge and assigned team members can log corrective action.
