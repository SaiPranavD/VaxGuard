# Windows demonstration guide

This is an academic simulator. Use fictional records only. No messages leave the laptop.

## Start a session

From the project root run .\setup.ps1 once with internet access. On this workstation dependencies have already been installed. Run .\demo.ps1 and open [the training console](http://127.0.0.1:8010/). Stop with Ctrl+C. The separate ordinary backend starts with .\start.ps1 on port 8000.

Training accounts share the password **Training-only-01**. Sign out and sign back in to change staff. Tabs in the same browser profile share a session. Use separate profiles for simultaneous roles.

Choose **Operations** and pick a task and facility in the employee portal, or **Admin** for settings. The account IDs below are retained for older drills. Use Manage bookings and deliveries for FM, Drive and dispatch for TO, Review quality and quarantine for QC, Monitor cold storage for CO, and Repair equipment for MT. The customer portal defaults to **customer** (the original clinic account).

|Login|Task|
|---|---|
|admin|System, Registry, Access, Monitor, Reports, Comparison|
|COEast|Officer for units A and Van|
|FMEast|East approval, dispatch oversight and incident resolution|
|MTEast|Assigned technical repairs|
|QCEast|East exposure review and transfer co-signature|
|TOEast|Vehicle custody|
|FMWest|Destination acceptance|
|QCWest|Quality decision after arrival|

## Run the power failure drill

1. Sign in as admin. Inventory includes TRAIN-01, 100 training doses in East unit A. If there is an existing drill, continue it or explicitly choose Reset under System. Reset requires typing RESET-DEMO and accepting the dialog. It replaces demo history and stock, including any other demo batches. Accounts, configuration and audit history remain.
2. In System choose Start, Power loss and 60×. Save once. At default five-second sampling the fault starts after eight samples. Monitor shows the warning, power condition and chart. Choose speed 1× for a slower presentation. System shows simulation time. Audit timestamps remain actual UTC.
3. Leave the service running for about ten seconds at 60×, even with the browser closed. Pause from System. Check the incident ID and owner. Review Comparison using sensor SA and delays 30 and 120. The two results apply alternative response times to the same recorded synthetic trace. They assume immediate transfer at each chosen time.
4. For the escalated incident use FMEast in Incidents. Enter the actual ID, a brief note and choose Acknowledge, then Investigate, then Assign to MTEast. Submit each separately. If the case is still Open, the listed owner acknowledges it. A new critical reason can reopen acknowledgement.
5. Sign in as MTEast and record Repair with evidence in the note. As QCEast select Inventory and Quarantine the affected slice using its numeric ID.
6. As COEast inspect Transport recommendations. Enter the slice ID, quantity 100, destination B, vehicle Van and carrier TOEast. The plan reserves capacity. Read the shipment ID from the manifest.
7. In Transport record Approve as FMEast, Co-sign as QCEast, Dispatch as TOEast, and Receive as FMWest. Each transition needs confirmation. The shipment must keep its hold. Van and B need fresh, powered and compatible readings.
8. Once the trace has recovered, record Review as QCEast and Resolve as FMEast in Incidents. If necessary resume the demo until A has returned to range. QCWest then records a separate training disposition using evidence. The simulator never determines usability.
9. As admin open Passport and look up TRAIN-01. Inspect custody and quality evidence, then use Reports to download CSV. The QR links to the local machine and still requires sign-in. It is for local lookup, not phone access over a network.

## Additional checks

- For a transit drill use 1× and pause after fresh normal readings, before step 8. Prepare and dispatch a shipment as above, then resume. A vehicle breach places only its cargo on hold. Use a new run for each independent drill.
- To replay historical data, reset the demo, then open Reports as admin. Upload UTF-8 CSV with headers sensor_id,message_id,observed_at,temperature_c. Use sensor SA, unique message IDs and Unix seconds. Preview and confirm. Invalid rows block replay. Source remains imported.
- If a control is denied check the session, facility and current state. Ordinary operation has no training credentials. Register staff in Access before assigning the officer in Registry. Record the device key when it is shown.
- A stale device is a data gap. Never use this software to make medical decisions.

## Customer and employee journey

Use the demo on port 8010. Open /customer as clinic and /employee as the indicated staff member. The shared training password is Training-only-01. Use fictional details only.

1. Check inventory before booking. A normal drill starts with 100 units of Practice vaccine in East, lot TRAIN-01. A previous drill may have placed it on hold. Use available matching stock and fresh simulated readings. Never bypass a hold. Starting over with RESET-DEMO deletes demo history, including customer activity, and requires explicit confirmation.
2. From the homepage choose a service and request a quote for East to West, Practice vaccine, 2 to 8 °C, 10 units and a future pickup window. Save the guest reference and claim secret privately. Have FMEast verify ownership for Training Clinic, then enter the reference and claim code in the customer portal.
3. In employee requests, issue a simulated offer in minor currency units with a validity period. Accept the current offer as clinic and convert it once. Alternatively use Book a Shipment directly. A pending booking can be withdrawn before allocation.
4. As FMEast allocate matching available stock to Van with destination B and carrier TOEast. Approve transport. Dispatch as TOEast and receive as FMWest when checks permit. Any exception follows the existing safety review process.
5. In the customer portal, find the six-digit number on an allocated booking. Enter it in Track your shipment and choose Send OTP. Open the owner inbox in another tab and match the request ID. Enter the four-digit code in the original tab within five minutes. Dismiss unexpected requests. A successful check consumes the code. Three mistakes invalidate it. At most three requests per shipment can be pending. A private staff transfer has a number but no public lookup. Use support for changes after allocation.

## Employee operations and Telegram

Start the offline training portal with .\demo.ps1. Choose Operations, then a task and facility. Use the six-digit tracking ID in Dashboard or Shipments. The route is a schematic. Readings come from simulated sensors. The clock and escalation pause during a paused drill. Select Alerts & Incidents for shipment notifications, acknowledgement and actions. Equipment incidents retain their own investigation process. Use Inventory for quality decisions and Transport for a relocation with a manager and QC co-signature. Reports includes the shipment journal.

### Optional real Telegram delivery

Rotate any exposed credential with the verified @BotFather first. Do not paste credentials into chat or Git. Stop the ordinary training server and run .\demo-telegram.ps1 from an interactive Windows terminal. Enter the replacement @VaxGuardBot token at the hidden prompt. The default three identities are TOEast (driver), COEast (caretaker) and FMEast (supervisor). Enter alternate actual staff IDs for other assignments. Open each unique link only in the intended recipient’s private Telegram chat and press Start within three minutes. A single tester can opt in separately as each example role. Each connection sends a real confirmation. The server starts after pairing. Pairings and token are session-only. Use the offline launcher to disable Telegram.

Only training-mode shipment alerts can use Telegram. Real messages contain simulated shipment data. The recipient must acknowledge and document actions in the portal. Telegram acceptance means the API accepted a message, not that a person read it. An ambiguous send is marked unconfirmed without automatic retries to avoid duplicate messages. Unpaired roles receive in-app notices only. Do not rely on this demonstration for clinical or operational safety.
