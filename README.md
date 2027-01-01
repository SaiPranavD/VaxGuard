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

Install Node with npm (tested with Node 26) before setup. After setup run .\.venv\Scripts\python -m vaxguard.admin once to choose the initial admin password. Start the service and visit http://127.0.0.1:8000/employee with login admin. Sessions expire after an hour or on restart. Rebuild UI edits with npm run build before restarting. Browser tests use locally installed Edge.

## Training

Run .\demo.ps1 on port 8010 for a separate demo database. Choose Operations and a task and facility, or choose Admin for settings. Training password is Training-only-01. Never use this password for normal accounts. In System select a drill and speed. Reset requires RESET-DEMO and clears simulated history. Reading ingestion on port 8000 requires device credentials. Use Unix seconds for observed_at and include X-VaxGuard: 1 and X-Device-Key on POST /api/v1/readings.

## Healthcare logistics website

The main page now serves the full logistics design at /. Sign in through the [customer portal](http://127.0.0.1:8010/customer) or [employee portal](http://127.0.0.1:8010/employee). Use the [demo](http://127.0.0.1:8010/) after starting demo.ps1. The training customer username is customer. The employee form offers an Operations or Admin workspace. Training-only-01 is the demo password for both. The ordinary service uses port 8000 with separate credentials.

The public quote and support forms issue real local request references. Bookings require customer access. Public tracking requires a six-digit shipment number and a single-use four-digit OTP from the booking owner's private inbox. Pricing, transport and notifications are local simulations. See [the walkthrough](DEMO.md#customer-and-employee-journey) and [asset credits](DESIGN_PREVIEW.md).

## Employee control portal

See [operations and optional Telegram pairing](DEMO.md#employee-operations-and-telegram). The default demo stays offline. The optional Telegram launcher connects only consenting private chats and requires a secret at runtime.
