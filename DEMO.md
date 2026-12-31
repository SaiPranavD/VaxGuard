# Windows demonstration guide

This is an academic simulator. Use fictional records only. No messages leave the laptop.

## Start a session

From the project root run .\setup.ps1 once with internet access. On this workstation dependencies have already been installed. Run .\demo.ps1 and open [the training console](http://127.0.0.1:8010/). Stop with Ctrl+C. The separate ordinary backend starts with .\start.ps1 on port 8000.

Training accounts share the password **Training-only-01**. Sign out and sign back in to change staff. Tabs in the same browser profile share a session. Use separate profiles for simultaneous roles.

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
