# VaxGuard AI requirements

Baseline v1.0 transcribed from the local Word source with personal identifiers omitted. Proposed additions follow section 10.

VAXGUARD AI     /     SOFTWARE REQUIREMENTS SPECIFICATION

Intelligent Vaccine Cold Chain Management System

Healthcare supply     •     End-to-end SDLC     •     Simplified IEEE format

### 1   Introduction

### 1.1   Purpose

This SRS specifies VaxGuard AI for the challenge “Guardians of the Cold Chain: Protecting Every Vaccine from Factory to Village”. Problem statement: Build and test a system that monitors refrigerator temperatures and warns the right person before vaccines are damaged.

### 1.2   Scope

The local web platform monitors existing sensors, predicts temperature excursions, routes alerts, tracks vaccine batches and shipments, and recommends relocation. Hardware installation, live government integration and clinical decisions about vaccine usability are excluded.

### 2   Overall system description

A Next.js and TypeScript browser interface connects to a FastAPI backend with SQLite storage and WebSocket updates. Existing sensors are assumed; a local generator or imported historical CSV replays readings through the same ingestion API.

The backend validates readings, evaluates configured storage limits, detects missing data and routes incidents to assigned staff. Trend forecasts are advisory. Quality officers assess exposed batches and approve release; the system never certifies vaccine safety.

### 3   User roles and responsibilities

| Actor | Responsibilities | Access boundary |
| --- | --- | --- |
| Administrator | Manage accounts, facilities and devices. | Network configuration and audits. |
| Facility Manager | Monitor assigned equipment and stock. | Assigned facility only. |
| Cold Chain Officer | Acknowledge alerts and coordinate response. | Assigned incidents and readings. |
| Transport Officer | Track shipments and custody. | Assigned shipments. |
| Maintenance Technician | Investigate equipment faults. | Assigned repair incidents. |
| Quality Control Officer | Assess exposed batches and approve disposition. | Assigned batch history and decisions. |

### 4   Functional requirements

All requirements are proposed for the local prototype unless marked optional. The final column links each requirement to the use cases in Section 7.

### 4.1   Registration and access

| ID | The system shall… | Use case |
| --- | --- | --- |
| FR-01 | Register facilities, refrigerators and unique sensor IDs; assign responsible staff. | UC-01 |
| FR-02 | Validate device credentials and facility mapping before accepting data. | UC-01, UC-04 |
| FR-03 | Authenticate active users with hashed passwords and expiring sessions. | UC-02 |
| FR-04 | Allow administrators to assign roles and revoke access. | UC-03 |

### 4.2   Monitoring and alert management

| ID | The system shall… | Use case |
| --- | --- | --- |
| FR-05 | Accept timestamped temperature, power, door and battery readings; reject invalid data and deduplicate retries. | UC-04 |
| FR-06 | Display latest readings, sensor freshness and configured limits in real time. | UC-05 |
| FR-07 | Estimate time to a limit using recent trends; show insufficient data when appropriate. | UC-05 |
| FR-08 | Create incidents for excursions, missing readings or predicted breaches; notify assigned officers. | UC-06 |
| FR-09 | Escalate unacknowledged alerts to the facility manager after a configurable interval. | UC-06 |
| FR-10 | Record acknowledgement, corrective actions and authorised resolution. | UC-07 |

### 4.3   Inventory, logistics and reporting

| ID | The system shall… | Use case |
| --- | --- | --- |
| FR-11 | Track vaccine batches, expiry, quantity, storage profile and shipment custody. | UC-08 |
| FR-12 | Flag affected batches for quarantine and quality review; never automatically certify usability. | UC-07, UC-08 |
| FR-13 | Show historical readings and audit logs; export filtered CSV reports. | UC-09 |
| FR-14 | Recommend alternative facilities using available capacity and estimated distance; require approval. | UC-10 |
| FR-15 | Import validated historical CSV data or generate labelled demo readings; audit sensitive actions. | UC-04, UC-09 |

### 5   Non-functional requirements

These are proposed acceptance targets for a local laptop demonstration with 100 sensors, 10 concurrent users and 100,000 stored readings. Record test conditions and results.

| ID | Attribute | Acceptance criterion and verification |
| --- | --- | --- |
| NFR-01 | Security | Reject unauthenticated requests; hash passwords and enforce role checks. |
| NFR-02 | Access control | Deny cross-facility access in all negative permission tests. |
| NFR-03 | Performance | 95% of dashboard requests complete within 2 seconds under the stated workload. |
| NFR-04 | Reliability | Repeated sensor message IDs create one reading; invalid input creates none. |
| NFR-05 | Availability | Detect a missing heartbeat within the configured timeout; display stale status. |
| NFR-06 | Recovery | Restore a local backup within 10 minutes in a documented test. |
| NFR-07 | Accessibility | Support keyboard navigation, labelled controls and non-colour status indicators. |
| NFR-08 | Scalability | Replay 100 sensors at one reading per 5 seconds without losing accepted readings. |
| NFR-09 | Alert latency | Display an alert within 5 seconds of an accepted triggering reading. |

### 6   External interface requirements

| ID | Interface | Inputs, outputs and error handling |
| --- | --- | --- |
| IF-01 | Browser | Responsive dashboard, filters, charts and role-specific forms. |
| IF-02 | Sensor REST API | JSON with sensor ID, timestamp, temperature and optional telemetry; return validation errors. |
| IF-03 | CSV import/export | Validate headers, timestamps and numeric values; retain source labels and report rejected rows. |
| IF-04 | WebSocket / alerts | Push readings and incident updates; reconnect and refresh after interruption. Local in-app alerts only. |

### 7   Use case descriptions

Human use cases require an active session; sensor ingestion requires a device credential. Permissions are checked on every request.

### UC-01   Register facility and sensor

**Actors** Administrator

**Preconditions** Approved facility and sensor details exist.

**Main flow** Enter facility, device and staff mapping; validate and save.

**Alternative flows** Reject duplicate IDs or invalid assignments.

**Postconditions** Device is registered with a responsible officer.

### UC-02   Sign in or sign out

**Actors** All staff

**Preconditions** Active account exists.

**Main flow** Enter credentials; open permitted dashboard; sign out.

**Alternative flows** Reject invalid credentials and rate-limit retries.

**Postconditions** Session created or revoked.

### UC-03   Manage staff access

**Actors** Administrator

**Preconditions** Approved access change exists.

**Main flow** Select account; assign role and facility; save audit event.

**Alternative flows** Reject invalid role; retain previous access.

**Postconditions** New permissions apply.

### UC-04   Ingest sensor readings

**Actors** Sensor service

**Preconditions** Registered device and valid credential.

**Main flow** Submit reading; validate; deduplicate; store; evaluate limits.

**Alternative flows** Reject malformed data; mark stale devices; retry safely.

**Postconditions** Reading and any incident are persisted.

### 7   Use cases continued

### UC-05   Monitor and forecast risk

**Actors** Cold Chain Officer

**Preconditions** Readings exist for assigned device.

**Main flow** Open dashboard; inspect trends; estimate time to configured limit.

**Alternative flows** Show unavailable forecast if data is insufficient or stale.

**Postconditions** Current status and advisory forecast are visible.

### UC-06   Route and escalate alerts

**Actors** Cold Chain Officer, Facility Manager

**Preconditions** Incident trigger detected.

**Main flow** Create incident; route to assigned officer; acknowledge or escalate on timeout.

**Alternative flows** If no assignee exists, route to administrator; retry failed notification.

**Postconditions** Alert has an accountable owner and history.

### UC-07   Resolve incident

**Actors** Technician, Quality Control Officer

**Preconditions** Active incident exists.

**Main flow** Record repair; verify recovery; assess affected stock; approve closure.

**Alternative flows** Keep incident open if recovery is unverified; retain quarantine.

**Postconditions** Resolution and batch decisions are audited.

### UC-08   Track batches and shipments

**Actors** Facility Manager, Transport Officer

**Preconditions** Batch and shipment records exist.

**Main flow** Register batch; assign storage; record dispatch and receipt.

**Alternative flows** Reject negative stock or invalid custody transitions.

**Postconditions** Inventory and custody history updated.

### UC-09   Review history and reports

**Actors** Authorised staff

**Preconditions** Permitted historical data exists.

**Main flow** Filter readings and incidents; view charts; export CSV.

**Alternative flows** Reject unauthorised records; show empty results clearly.

**Postconditions** Report reflects selected scope.

### 7   Use cases continued

### UC-10   Approve emergency relocation

**Actors** Facility Manager, Quality Control Officer

**Preconditions** At-risk stock and candidate facilities exist.

**Main flow** Compare capacity and distance; review recommendation; approve transfer.

**Alternative flows** Reject insufficient capacity; retain original custody until receipt.

**Postconditions** Approved relocation is recorded and tracked.

### 8   System entities and relationships

Entities support monitoring, incident routing, inventory, shipment tracking and audit history.

| Entity | Principal attributes | Operations |
| --- | --- | --- |
| User | ID, role, facility, password hash | Authenticate, assign, revoke |
| Facility | ID, name, location, capacity | Register, update |
| Refrigerator | ID, facility, limits, capacity | Assign, monitor |
| Sensor | ID, refrigerator, last seen | Register, ingest |
| Reading | ID, sensor, timestamp, temperature, source | Store, query |
| VaccineBatch | ID, type, quantity, expiry, profile | Track, quarantine |
| Shipment | ID, origin, destination, status | Dispatch, receive |
| Incident | ID, device, severity, owner, state | Route, resolve |
| Notification | ID, incident, recipient, status | Deliver, acknowledge |
| AuditEvent | Actor, action, time, target, outcome | Append, review |

Relationship cardinalities

| Link | Multiplicity and ownership |
| --- | --- |
| Facility–Refrigerator | One facility has many refrigerators. |
| Refrigerator–Sensor | One refrigerator has many sensors. |
| Sensor–Reading | One sensor produces many readings. |
| Refrigerator–Batch | One refrigerator holds many batches at a time. |
| Incident–Notification | One incident can generate many notifications. |
| Shipment–Batch | Many batches may be linked to many shipments over time. |

### 9   Business rules and constraints

### 9.1   Business rules

| Rule | Required behaviour |
| --- | --- |
| BR-01 | Use vaccine-specific approved storage profiles; demo default is 2–8°C. |
| BR-02 | Never interpret a missing reading as a safe temperature. |
| BR-03 | Reject duplicate sensor message IDs without duplicating incidents. |
| BR-04 | Route alerts to assigned staff and escalate on timeout. |
| BR-05 | Quarantine exposed batches pending quality officer assessment. |
| BR-06 | Require human approval before relocation or release. |
| BR-07 | Label simulated and imported data; preserve original timestamps and provenance. |

### 9.2   Incident states and permitted transitions

| Current state | Event or condition | Resulting state |
| --- | --- | --- |
| None | Excursion, predicted breach or stale data | Open |
| Open | Assigned officer acknowledges | Acknowledged |
| Open | Acknowledgement timeout | Escalated |
| Escalated | Responsible officer acknowledges | Acknowledged |
| Acknowledged | Corrective action starts | InProgress |
| InProgress | Recovery evidence and authorised review | Resolved |
| Resolved | New excursion occurs | New Open incident |

Acknowledgement does not resolve an excursion. Resolution requires recovery evidence and an authorised review. Affected batches remain quarantined until separately assessed.

### 9.3   Assumptions and constraints

The prototype assumes existing sensors, local execution and fictional facilities. Demo limits of 2–8°C apply only to configured example vaccines. Public raw sensor datasets have not been verified; imported data must retain provenance. No paid APIs or physical hardware are required.

### 10   Conclusion

VaxGuard AI demonstrates end-to-end cold chain monitoring and early warning. Specify requirements in PRD.md and AGENTS.md, generate code with an AI agent, verify with automated and manual tests, and obtain human approval before release. This prototype is not validated for clinical deployment.

## 11 Proposed operational extensions

**FR-16 Settings** — Admin versions temperature bands, exposure duration, reporting and heartbeat periods, escalation, reminders, notification channels, facility hours, capacity, inventory warnings, forecast windows and retention. Reject inverted limits, timeout shorter than cadence, nonpositive durations or capacity below committed use. Audit old and new values.

**FR-17 Worker** — With UI closed, persist readings, forecasts, incident deadlines and delivery attempts. Restart after deadline produces one escalation and retains the original owner history.

**FR-18 Diagnostics** — Only admin sees service, DB connectivity and size, ingestion and worker heartbeat, socket connection, last successful sample, pending alerts, job failures and redacted recent errors. Show unavailable if probes fail.

**FR-19 Simulation** — Replay normal, forecast, outage, disconnected sensor, escalation, transit excursion, quarantine and relocation drills at 1x or 60x with pause, resume and stop. Show simulated and actual time. Confirm named demo reset and prove operational DB unchanged.

**FR-20 Lifecycle** — Compact expired telemetry into hourly summaries after archival verification. Preserve incident evidence, stock and custody history. Stop pruning on archive failure and surface storage pressure.

**FR-21 Inventory** — Track manufacturer, production date, lot, expiry and movements. Recommend earliest eligible expiry first, warn on expiry and low available balance, reconcile by signed adjustment with reason. Concurrent allocations cannot oversell.

**FR-22 Transport** — Track vehicle readings against dispatched manifest through receipt. A transit breach identifies exactly the affected consignments and retains their holds after receipt.

**FR-23 Response** — Outage links warning, forecast state, officer, repair task, stock review, approved relocation, receipt, quality decision and audit in one timeline. Missing capacity blocks dispatch.

**FR-24 Reports** — Filter by facility and dates across compliance, excursions, equipment, stock, expiry, shipment, facility, response, repair, exposure and forecast reports. CSV matches scoped results.

**FR-25 Monitoring** — Show humidity where supported, power, battery, door, freshness, health and chart history. Filter network counts by region, facility, severity and time. Reconnect refreshes scoped records.

**BR-08** — A suspected exposure immediately blocks ordinary allocation. QC confirms quarantine and alone records disposition. Protective transfer preserves the hold.

**BR-09** — Preserve dispatching custody responsibility until destination acceptance. Record the carrier separately. Facility manager approves relocation and QC co-signs held stock.

**BR-10** — A single outside reading triggers a warning. Sustained exposure requires consecutive valid samples outside the same bound for the configured duration. A gap interrupts proof of continuity and opens a separate unknown interval for review. Never clear a hold on recovery alone.

## 12 Approved public and customer requirements

The original SRS and §11 continue to apply. UC-11 to UC-14 are defined in [the customer experience specification](CUSTOMER_EXPERIENCE.md). D17 records scope approval.

|ID|Area|Required behavior and acceptance|
|---|---|---|
|FR-26|Public home|Open / without authentication. All twelve homepage tasks and topics in CUSTOMER_EXPERIENCE.md are reachable, including both portal entries. Refresh preserves each route.|
|FR-27|Service discovery|Open each service detail and carry the selected service into a quote or booking. No decorative action is clickable without a working destination.|
|FR-28|Public tracking|Use one six-digit number per shipment. Require a four-digit owner inbox OTP per lookup. Return only the latest masked milestone. The number alone reveals no shipment existence.|
|FR-29|Quotes|Submit a validated guest or customer request. Staff issue a priced, expiring simulated revision. Only its verified owner can accept the current version once.|
|FR-30|Bookings|Submit directly or convert accepted terms. One confirmed request creates one pending booking. Withdrawal before allocation leaves stock unchanged.|
|FR-31|Customer identity|Authenticate a staff-provisioned customer and scope lists, details, messages, exports and actions to active membership. Revocation takes effect on the next request.|
|FR-32|Operational fulfillment|Route to the responsible manager. Confirm one linked shipment only after compatibility, inventory, vehicle and capacity checks. Duplicate approval leaves one reservation.|
|FR-33|Shipment evidence|Show authorized dispatch-to-receipt temperature history, profile, data gaps and milestones. An excursion identifies affected slices and prompts a neutral customer update. Receipt preserves unresolved holds.|
|FR-34|Notifications|Persist unread updates for quotes, bookings, handling reviews, dispatch, receipt and support. Worker restart neither loses nor repeats a recipient event.|
|FR-35|Support|Create a referenced guest enquiry or owned case. An assigned employee can reply and close. Customer can reopen and never sees private notes.|
|FR-36|Employee entry|Move staff sign-in into Employee Portal. Preserve every M1–M11 feature, scope check, private QR lookup, simulation control and direct navigation.|
|NFR-10|Offline presentation|After setup disconnect internet. Public content, forms, local assets and both portals work without remote requests. Verify asset rights and simulation labels.|
|NFR-11|Responsive access|At 360, 768 and 1440 px complete the main tasks by keyboard, with labelled errors, visible focus, no page overflow and text alternatives for charts.|
|NFR-12|Consistency|Show committed changes in an open authorized view within five seconds under the baseline load. Refresh from persisted state after disconnect. No event reaches another organization.|
|BR-11|Commerce boundary|Quote acceptance or booking submission cannot move stock, approve relocation, release held doses, charge money or trigger a real shipment.|
|BR-12|Privacy|A tracking code is read-only and limited to masked milestones. Never grant account or lot access from a public reference or contact email alone.|
|BR-13|Truthful presentation|Identify training data, estimates and simulated services on all relevant surfaces. Prohibit fabricated commercial claims, certifications, customers, ratings, testimonials and partnerships.|
