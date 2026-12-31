# Permission design

Each populated cell defines both visible controls and allowed server operations. Dash means hidden and denied. SA is super administrator, FM facility manager, CO cold chain officer, TO transport officer, MT maintenance technician and QC quality control officer. One active role per session. No implicit clinical powers for administrators.

|Resource|SA|FM|CO|TO|MT|QC|
|---|---|---|---|---|---|---|
|Users, grants, device credentials|Manage|—|—|—|—|—|—|
|Settings, diagnostics, audit, demo, imports|Manage, audit read only|—|—|—|—|—|
|Facilities and units|Manage|Update assigned|Read|Route sites|Repair context|Exposure context|
|Readings and forecasts|Read|Read|Read|Trip only|Fault only|Evidence only|
|Alerts and incidents|Fallback ack|Ack, assign, resolve after review|Ack, investigate, coordinate|Report trip event|Repair evidence|Review|
|Inventory|Read|Receive, adjust, allocate|Read|Manifest only|—|Affected slices|
|Custody|Read|Dispatch, accept|Read|Record handoff|—|Evidence only|
|Relocation|Read|Approve, reserve|Propose|Execute approved|—|Co-sign held stock|
|Disposition|Audit only|Read|Read|Hold flag|—|Quarantine, release, reject|
|Repairs|Manage assets|Assign|Request|Report|Update assigned|Evidence only|
|Reports and exports|Network|Facility|Monitoring|Trip|Service|Quality|

Restrict FM to facility grants, CO to assigned units/incidents, TO to assigned trips, MT to assigned jobs and QC to assigned cases with linked history. Validate both endpoints of transfers using separate origin and destination grants. Derive actor from session. Apply the same checks to nested IDs, joins, aggregates, QR lookup, exports, subscriptions and queued results. Device credentials allow ingestion only.

## Proposed additions without changing the six staff roles

|Actor|Visible and permitted|Denied|
|---|---|---|
|Guest|Service content, masked tracking by secret, quote and support intake, booking draft|Lists, temperature, stock, private follow-up and operational commands|
|Customer member|Own organization quotes, acceptance, bookings, scoped tracking, temperature timeline, messages and cases|Other organizations, staff APIs, inventory assignments, approvals and QC|
|Facility manager|Assigned-site enquiries, quote versions, booking review, linked allocation, public replies|Unassigned sites and medical disposition|
|Super administrator|Provision and revoke membership, assign queues, review audit and orphan enquiries|Implicit quote acceptance for a customer or medical approval|
|CO, TO, MT, QC|Existing assigned work with minimum necessary linked context|Commercial terms, unrestricted customer contacts and new administrative powers|

Require explicit active organization and membership on every request, file, export, event and reconnect. Staff and customer login contexts must never substitute for each other. A customer organization is independent of the origin and destination facility. Changes to ownership must revoke or re-evaluate active access.
