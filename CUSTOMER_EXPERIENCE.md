# VaxGuard AI · Healthcare logistics

Phase 1 extension for approval. The existing operations application remains the implementation baseline. The proposed site runs locally in each environment. “Public” describes access without a session and does not authorize internet deployment.

## The home page

The first screen should help a visitor locate an existing consignment or start a new one. Even signed-in users can return to / without losing their current work.

|Placement|Content and interaction|
|---|---|
|Header|Original VaxGuard wordmark and insulated vial symbol, Services, Technology and Innovation, Customer Support, Customer Portal and Employee Portal. Keep both portal names visible in the mobile menu.|
|Hero|Headline “Follow the cold chain from dispatch to delivery.” Use a locally stored documentary photograph of an insulated shipper at a healthcare loading bay. Overlay no text on busy areas. Pair a high-contrast Track Your Shipment form with Request a Quote and Book a Shipment.|
|Explore Our Services|Four links to Cold Chain Solutions, Healthcare and Pharmaceutical Logistics, Transportation and Warehousing, and AI-Powered Temperature Monitoring. Each opens a detail route with the handling process, supported conditions, limits of the demo and a prefilled enquiry action.|
|Technology and Innovation|Walk through sensing, warning, staff response and receipt. A labelled demo example reads a designated fictional shipment only in training. Without a record show an explanatory diagram. Clearly separate forecasts from actual readings.|
|Customer Support|Offer searchable answers for lost tracking access, missing readings, delays and quote changes. Provide an enquiry form, confirmation reference and a link to authenticated follow-up.|
|Footer|Repeat portal entries, services, privacy information, accessibility help and simulation disclosure. No fictional addresses, partner marks, staff photos presented as employees or unsupported claims.|

Use an ink blue masthead, white space, teal actions, pale ice backgrounds and a restrained amber warning treatment. Carry the same type scale, buttons, fields, focus outlines, timeline and status vocabulary across experiences. Give the public site spacious editorial layouts, the customer area a shipment list and inspector, and staff a denser exception queue. Use original or licensed imagery for warehouse, refrigerated transport and packing scenes. Keep source, rights, attribution and alt text in an asset register. Bundle responsive image sizes and local fonts. Do not copy reference assets or layouts.

At 360 px stack tracking above the two actions. At desktop widths pair the task panel with photography. Use a single-column timeline on phones, tabular summaries for charts and visible labels beside icons. Support keyboard-only navigation, reduced motion, visible focus, inline errors and an announced confirmation. Keep simulation labels on every form, receipt, timeline and export. Distinguish the simulated event clock from submission and audit time.

## Connected journeys

### UC-11 · Find a shipment

A visitor enters a high-entropy share code in a POST form. Return only a coarse phase, latest public event time and demonstration label. Invalid, expired, revoked and unknown codes share one neutral response. Offer support and customer sign-in for more detail. Never expose a customer list or accept a sequential staff shipment ID. Before dispatch, customers can check booking progress in their portal.

### UC-12 · Request and accept a quote

Collect organization, business contact, origin and destination area, pickup window with timezone, service, package count and requested storage conditions. Prohibit patient information. Validate dates, known service choices and positive counts. A guest receives a reference and a one-time private claim secret. Staff verify the organization before account linking. A reference or matching email alone never grants access.

The responsible manager receives an inbox item. Staff can request clarification, decline with a public reason or issue a versioned proposal with currency, amount, validity, assumptions and service terms. Mark all prices as simulated. A customer may accept only the current unexpired version. Carry the accepted fields into a draft booking, retain a link to that revision and send material changes back for review. No payment or contract is executed.

### UC-13 · Book, fulfill and receive

Book a Shipment also works without a quote. Guests can prepare a draft and sign in before submission. Preserve service selection without putting personal data in a URL. Show a summary and explicitly confirm before creating one pending request. Display the next action and responsible team. Customers can withdraw pending requests. After allocation, changes become review requests with no automatic inventory reversal.

The manager validates requested conditions against the actual vaccine profile, checks the assigned origin and identifies eligible stock. The existing transport service checks vehicle, carrier, destination and capacity. Create a single linked planned shipment and reservation atomically. If infeasible, leave the request actionable with a safe explanation and no stock changes. Retain the original one-slice constraint and make partial fulfillment explicit. Require separate approval for each additional booking. No customer input overrides an approved storage profile.

Existing approval, dispatch, vehicle telemetry and destination acceptance drive the customer timeline. A breach produces an internal incident, protective hold and a neutral customer update such as “Handling review in progress.” Arrival may coexist with an unresolved hold. Keep receipt, QC and incident closure independent. Historical charts include only the assigned vehicle and custody interval. Gaps stay visible and forecasts are labelled advisory.

### UC-14 · Resolve an enquiry

A customer selects an owned booking or shipment, chooses a topic and adds a bounded message. A guest may open an unlinked case. The assigned team triages, responds, requests information or closes it. Limit the customer thread to explicitly public replies. Show unread status, last update and a reopen action. Never expose staff notes or use a public reference to retrieve messages.

## Portal navigation

|Customer workspace|Employee workspace|
|---|---|
|Overview, pending actions, quotes and bookings|New enquiries, quote review, booking exceptions and service cases|
|Shipments sorted by attention needed, then most recently updated|Existing Monitor, Incidents, Inventory and Transport with links back to the authorized booking|
|Shipment detail with public milestones, temperature evidence, gaps and receipt|Existing assignments, repair, quality, custody and approval actions|
|Messages, support and organization access details|Existing Reports, Passport, Comparison, Registry, Access and System under current permissions|

Use plain language for customer exceptions. Display staff identities and internal countdowns only to authorized personnel. Disable no-action links entirely. Empty lists should explain how to create the first request. Never fill them with invented operational records.

## Decisions requested

Approve the core scope in IMPLEMENTATION_PLAN.md together with manager-reviewed quotes, staff-provisioned organization membership, guest claim verification, public share codes and local inbox notification delivery. Live carrier booking, paid routing, real email, payments and internet publication remain outside this proposal.

## Visual prototype

The subsequent user-supplied video sets the visual direction for a standalone preview. See DESIGN_PREVIEW.md. This UI checkpoint does not satisfy the full end-to-end requirements of §12.
