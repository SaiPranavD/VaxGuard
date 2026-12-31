# Security and safety plan

Bind locally. Use Argon2id password hashes, short-lived signed JWTs in HttpOnly SameSite cookies with server-side revocable session IDs, expiry and active grant checks. Require CSRF token and origin validation for browser changes, explicit CORS allowlist and WebSocket origin checks. Use TLS and Secure cookies before any network deployment. Rate-limit login, device ingestion and uploads separately. Generate local secrets per environment and rotate device tokens. Keep demo credentials separate.

Validate schema, finite values, units, timestamp tolerance and membership server-side. Use parameterised ORM queries, allowlisted sort keys, escaped rendering and restrictive content policy. Bound CSV bytes, rows and field lengths before parsing, reject binary content and unsafe paths, neutralise spreadsheet formula prefixes including leading whitespace in text exports. Stage previews separately. Never execute imported content.

Restrict file access via Windows permissions. Exclude credentials, raw imports and patient information from logs. Record authentication, grants, configuration, assignments, stock, custody, approvals, repairs, incidents, imports and exports. Provide no audit edit API. Local machine administrators can alter files. Offline backup confidentiality, device identity assurance, independent audit retention, real delivery, regulatory review and clinical validation remain deployment gaps.

Apply vaccine-specific approved profiles. Demonstration thresholds are illustrative. Uncertain history remains visible for human review. Predictions cannot override deterministic alarms or authorise use, destruction or movement.

## Local implementation boundary

Actual loopback controls include a host allowlist, strict HttpOnly cookies, mandatory custom header plus origin verification on writes, no cross-origin permission, Argon2id, server-checked session expiry, IP login throttling, signed tokens and scope checks. Separate cookie names and random keys isolate training sessions. This prototype does not supply network TLS, distributed rate limiting, independent audit retention, per-device request quotas or full Content Security Policy enforcement. Admin is responsible for physical access, backup storage and protection of local credentials.
