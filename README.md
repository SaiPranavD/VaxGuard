# VaxGuard AI

Intelligent Vaccine Cold Chain Management System · Academic demonstration · Local academic prototype

For a guided run see [the demonstration guide](DEMO.md). For test results and limitations see [verification](VERIFICATION.md).

Start with the [product walkthrough](PRD.md) and [scope, effort and roadmap](IMPLEMENTATION_PLAN.md). The proposed release candidate covers the baseline and operational extensions plus a QR passport and paired scenario replay. Scope approved. Release remains gated.

## Review guide

- [SRS and additions](SRS.md), [coverage](REQUIREMENTS_TRACEABILITY.md), [comparison](FEATURE_MATRIX.md), [research](RESEARCH.md) and [data provenance](DATASETS.md)
- [Architecture and analytics](ARCHITECTURE.md), [storage](DATABASE.md), [API](API.md), [permissions](RBAC.md) and [security](SECURITY.md)
- [Test plan](TEST_PLAN.md), [release gate](RELEASE_CHECKLIST.md), [status](PROJECT_STATUS.md), [decisions](DECISIONS.md) and [agent instructions](AGENTS.md)

## Windows foundation

Use Python 3.12.10 and PowerShell from the repository root on NTFS. The first setup downloads pinned dependencies. Rerun with -Offline once installed. Setup applies forward migrations and preserves existing records. Back up before upgrades.

~~~powershell
.\setup.ps1
.\start.ps1
~~~

Check http://127.0.0.1:8000/api/v1/health and stop with Ctrl+C. A 503 means the database is absent, inaccessible or out of date. Check file access and migration output. Health checks storage readiness. The backend serves the built UI and runs the worker. Administrative diagnostics are under System.

~~~powershell
$python = '.\.venv\Scripts\python.exe'
& $python -m pytest -q
& $python -m vaxguard backup --snapshot backups\first.sqlite
& $python -m vaxguard restore --snapshot backups\first.sqlite --database data\review\first.sqlite
~~~

Choose fresh names for each run. Keep the SHA-256 sidecar with the snapshot. Restore checks the current schema version, integrity, foreign keys and checksum before publishing a separate database. A checksum detects accidental damage only. Keep backups access-controlled. The service continues using data/local.sqlite. No automatic switch or overwrite occurs.

## Access

Install Node with npm (tested with Node 26) before setup. After setup run .\.venv\Scripts\python -m vaxguard.admin once to choose the initial admin password. Start the service and visit http://127.0.0.1:8000/ with login admin. Sessions expire after an hour or on restart. Rebuild UI edits with npm run build before restarting. Browser tests use locally installed Edge.

## Training

Run .\demo.ps1 on port 8010 for a separate demo database. Sign in as admin or a role followed by East or West (for example COEast). Training password is Training-only-01. Never use this password for normal accounts. In System select a drill and speed. Reset requires RESET-DEMO and clears simulated history. Normal service on port 8000 only accepts device credentials. Use Unix seconds for observed_at and include X-VaxGuard: 1 and X-Device-Key on POST /api/v1/readings.

## Proposed next phase

[Public website and customer experience](CUSTOMER_EXPERIENCE.md) describes the proposed visitor, customer and employee journeys. The current M11 build still opens to staff sign-in. The expansion is pending approval.

## Public design preview

Open [the full-page preview](http://127.0.0.1:8010/preview/) while the demo runs. This design study uses fictional tracker VG-001, tab-local quote and booking drafts and a link back to the existing staff portal. It does not submit commercial requests. See [the design notes](DESIGN_PREVIEW.md).
