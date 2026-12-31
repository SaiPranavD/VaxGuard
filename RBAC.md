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
