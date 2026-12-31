# VaxGuard AI

Intelligent Vaccine Cold Chain Management System · Academic demonstration · Phase 1 proposal

Start with the [product walkthrough](PRD.md) and [scope, effort and roadmap](IMPLEMENTATION_PLAN.md). The proposed release candidate covers the baseline and operational extensions plus a QR passport and paired scenario replay. Approval is pending.

## Review guide

- [SRS and additions](SRS.md), [coverage](REQUIREMENTS_TRACEABILITY.md), [comparison](FEATURE_MATRIX.md), [research](RESEARCH.md) and [data provenance](DATASETS.md)
- [Architecture and analytics](ARCHITECTURE.md), [storage](DATABASE.md), [API](API.md), [permissions](RBAC.md) and [security](SECURITY.md)
- [Test plan](TEST_PLAN.md), [release gate](RELEASE_CHECKLIST.md), [status](PROJECT_STATUS.md), [decisions](DECISIONS.md) and [agent instructions](AGENTS.md)

## Windows execution plan

There is no runnable application yet. To review the plans locally, switch to develop and open these Markdown files. Phase 2 will pin Python and Node versions, install local dependencies and browser assets, create environment settings and keys, initialise and migrate SQLite, then seed fictional demo accounts separately. Start the backend with its embedded simulator and the frontend on loopback. Check diagnostics before starting the PRD drill.

Verified PowerShell setup, startup, shutdown, tests, backup and troubleshooting commands will accompany the corresponding milestones. Preserve existing databases on setup. If telemetry stalls, check worker heartbeat, clock mode, device assignment and disk space before attempting a restart. Never reset operational data to fix a demo.
