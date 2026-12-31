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

## Proposed extension contracts · not implemented

All routes below use /api/v1. POST requests accept explicit validated bodies. Scope comes from the session or narrow tracking grant. Use request keys for retried commands, expected versions on edits, opaque cursors on lists and UTC timestamps for quote validity.

|Endpoint|Contract|
|---|---|
|POST /public/track|Secret code → masked milestone, last update and environment only|
|POST /public/quotes, /public/cases|Bounded contact and request details → reference, private claim instructions and simulated receipt|
|POST /customer/sessions, DELETE /customer/sessions/current|Provisioned credentials → independent customer session or revocation|
|POST /customer/claims|One-time secret and verified membership → bound enquiry|
|GET /customer/quotes, POST /customer/quotes/{id}/accept|Own revisions → accepted current terms or conflict|
|GET/POST /customer/bookings, POST /customer/bookings/{id}/withdraw|Owned draft or accepted revision → pending request or permitted withdrawal|
|GET /customer/shipments, /customer/shipments/{id}, /customer/shipments/{id}/history|Scoped milestones, receipt and custody-bounded telemetry with source and gap markers|
|POST /customer/shipments/{id}/tracking-grants, DELETE /customer/tracking-grants/{id}|Issue once or revoke a time-limited tracking credential|
|GET /customer/inbox, POST /customer/inbox/{id}/read|Recipient events and read state|
|GET/POST /customer/cases, POST /customer/cases/{id}/messages|Owned public thread, follow-up or reopen request|
|GET /employee/requests, POST /employee/quotes/{id}/revisions, POST /employee/bookings/{id}/review|Scoped queues, revised offer, clarification, decline or transactional planning|
|POST /employee/cases/{id}/actions, /employee/memberships|Explicit public reply or internal note, status transition or administrator-only access change|

Use 201 for new work, 200 for a matching retry, 401 for missing sessions, 403 for prohibited actions, 404 for hidden resources, 409 for stale or incompatible transitions, 422 for invalid fields and 429 for throttling. Never include secret inputs in validation responses.
