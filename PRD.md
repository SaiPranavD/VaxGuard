# Product decision

“Guardians of the Cold Chain: Protecting Every Vaccine from Factory to Village.”

Build and test a system that monitors refrigerator temperatures and warns the right person before vaccines are damaged.

The central question for the duty officer is which unit needs attention, who owns the response and which lots were there during the risk window. The manager needs a feasible transfer. Quality staff need evidence that remains available after stock moves.

## Acceptance walk-through

Seed a fictional manufacturer, central and regional stores, district, hospital and village clinic with linked partial lots and one vehicle. Show normal readings, then gradual warming, estimated crossing and an officer warning. Cut power and allow escalation while the browser is closed. Reopen, acknowledge and assign repair. Cross the configured duration, inspect affected quantities and have QC confirm quarantine. Reject a full destination, reserve a compatible one, obtain approval, dispatch and accept once. Preserve holds, record recovery evidence, resolve and inspect the complete lot history. QC records a separate reasoned decision. Every step reads persisted records.

## Interaction design

Start with a keyboard-accessible work queue sorted by severity and overdue time. Show active facilities, units, sensors, connectivity, stock at risk, shipments, incidents and predictions with denominators and freshness. Selecting a count opens the contributing rows under identical filters. Unit details align readings, limits, gaps, power and actions on one time axis. A side panel identifies recipients and the next deadline. Use local time with offset and UTC details.

Use responsive sidebar navigation, labelled search and sortable paginated tables, text plus icons for severity, visible focus, confirmation summaries for sensitive actions and accessible form errors. Distinguish loading, empty, stale and failed states. Show source and demo banners throughout. Never display missing data as zero.

Success requires the SRS targets and the entire walk-through with no unintended stock changes. External messaging, government integration, hardware installation, patient data and clinical certification are outside this academic project. See IMPLEMENTATION_PLAN.md for effort and scope.

## Approved expansion · public logistics and customer access

[Customer experience specification](CUSTOMER_EXPERIENCE.md) defines the new first screen, navigation and UC-11 through UC-14. The original officer walkthrough remains mandatory. Add a second demonstration that begins with a public enquiry, creates an authenticated booking, reaches the existing staff allocation and transport flow, and ends with scoped customer tracking, notification and receipt. A support case must refer to that same transaction.

Success means the public page works without login, a customer can understand progress without seeing internal records, and staff never re-key an accepted quote or maintain a second shipment ledger. Commercial styling must preserve academic, local-only positioning. This addition awaits approval.
