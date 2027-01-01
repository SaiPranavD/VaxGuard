# Decision log

- D01 — User requires Phase 1 only. Publication of planning changes to develop by PR is authorised. Application work, main integration and release remain gated.
- D02 — Proposed modular monolith and one scheduler. This keeps setup local and prevents multiple simulator owners. SQLite write contention and backend downtime remain risks.
- D03 — Proposed BR-08 reconciles immediate quarantine in the baseline with authorised quality decisions by blocking allocation immediately and reserving formal disposition for QC.
- D04 — Proposed BR-09 distinguishes carrier possession from destination acceptance. Require QC co-signature for held transfers. Confirm approval policy before implementation.
- D05 — Proposed profile-specific duration and gap handling in BR-10. Store approved versions. Operating thresholds, escalation cadence and retention budgets remain configurable demo choices.
- D06 — Local inbox plus labelled delivery simulation preserves the baseline local boundary. Delivery to unattended staff requires future external infrastructure.
- D07 — Proposed essential scope and two enhancements in IMPLEMENTATION_PLAN.md. Full predictive maintenance deferred for lack of representative labels. No scope approved yet.

- D08 — User approved Phase 2, D02–D07, essentials plus QR passport and paired replay. Verify and merge each milestone by PR into develop. Main and release remain gated.
D09 — Serve static Next.js export on the loopback API origin. Rotate signing key on every restart and require same-origin custom headers for writes.

- D10 — M11 uses a local least-squares forecast in Python with a configurable noise floor. Retain direct trend and residual values. The synthetic evaluation in VERIFICATION.md documents misses and false alarms.
- D11 — Benchmark results motivated one selected history chart plus one snapshot per other sensor. WebSocket refresh and fallback polling fetch authorized snapshots.
- D12 — The implementation and validation boundaries are recorded in API.md, DATABASE.md, SECURITY.md and VERIFICATION.md. Keep the SRS targets visible for future review.

- D13 — Pending approval. Public root, separate customer and staff experiences, shared operational records and one database per environment. No external deployment.
- D14 — Pending approval. Accept guest enquiries and tracking, require verified customer access to submit bookings, and use manager-issued simulated quotes. An approved booking links to the existing transport workflow. Keep all safety approvals independent.
- D15 — Pending approval. Use original local photography or licensed assets with documented provenance. No fabricated performance, credentials or business relationships.

- D16 — The follow-up request for the full Polarline UI authorizes a visual implementation preview. Serve /preview/ alongside the current staff entry. Keep the new public root, real customer accounts and commercial transactions under the existing scope gate. Use the supplied recording as a reference only.
D17 — User explicitly approved M12–M16 with Polarline-inspired homepage, all three experiences and verified PR merges into develop. No release or main integration.

D18 — Treat the recording montage as presentation footage. Keep scrolling under visitor control and preserve accessible reduced motion and simulated identity labels.

## D19 · Owner verification and demo sign-in

FR-28, BR-12 and FR-36. Migration 0016 backfills unique shipment numbers and derives booking owners from the original authenticated commands. Retire legacy shares. Public status requires a fresh challenge plus an inbox OTP. Internal transfers have no customer access. OTPs are transient local demo data in SQLite, never SMS or email. Limit verification to three attempts, five minutes and one success. The owner can dismiss a request. Demo operations use task and facility selectors over existing scoped identities. Separate staff approvals remain in force. Shared training credentials are unsuitable for production.

D20 — User approved employee-only M17–M21 design, simulated sensors, opt-in Telegram integration and milestone PR merges to develop. Preserve public site and scoped identities.
