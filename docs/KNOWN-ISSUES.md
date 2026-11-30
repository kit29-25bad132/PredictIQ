# Known Issues

## Resolved

- **Operator authentication conflict:** Browser users authenticated with Supabase, while several protected write and evaluation routes required a separate operator password and signed cookie. Those operator routes, cookie/session handling, frontend prompts, and configuration have been removed. Human endpoints now use verified Supabase JWTs with server-checked organization membership/roles; device API-key authentication and the restricted public demo remain separate.
- **Predictions & AI flickering:** Auth state updates on token refresh restarted workspace initialization, causing the workspace-loading screen to replace the application. Refreshes are now deduplicated and workspace initialization is keyed to user identity. Prediction, status, and evaluation loading are handled independently; background refreshes preserve the page and previously loaded data, and stale requests are cancelled.
- **ESP32 NTP-only telemetry gate:** Firmware previously skipped telemetry if SNTP did not synchronize. Both Wokwi and physical ESP32 firmware now make a bounded 5-second NTP attempt, then use the HTTP `Date` header from the existing authenticated heartbeat. A shared parser validates the RFC 1123 date, calendar day and weekday before initializing the clock or advancing one that is behind server time; it never steps a valid clock backwards. Existing heartbeats retry without blocking sensor sampling; no gateway/backend endpoint or deployment change is required.

## Unresolved

- **Global model training authorization:** `POST /api/train-model` returns 401 without a valid Supabase token and 403 to authenticated users. Training changes a platform-global model, while current roles only authorize organization-scoped actions. Keep the route fail-closed until a reviewed platform-admin authorization policy is approved; do not grant global training to organization admins.
- **Render gateway availability:** A gateway health request returned 503 during prior checks and a later request returned 200. Investigate Render logs and cold-start/availability behavior; telemetry forwarding was not tested against production.
- **Frontend bundle size:** The production build succeeds, but Vite warns that the main minified JavaScript chunk is about 1.8 MB, above its 500 kB advisory threshold. Code splitting was not part of this fix.

## Unverified

- **Skipped tests:** Five PostgreSQL migration tests were skipped because `MIGRATION_TEST_DATABASE_URL` was not configured. They require a disposable PostgreSQL database.
- **Local backend regression run:** The focused auth tests could not be collected on this Windows machine because Application Control blocked SQLAlchemy's `_util_cy` native extension. Backend code was not changed in this firmware task; use an existing Linux test environment to rerun them.
- **Authenticated browser E2E:** Not completed because no isolated development database and Supabase project were available. Production credentials and production data were not used for testing.
- **Production deployment state:** Authenticated production smoke tests and the deployed database migration revision were not verified. No deployment or production configuration changes were made.
- **ESP32 time-fallback runtime:** Both Wokwi and physical ESP32 firmware builds succeeded. The rebuilt Wokwi simulator and physical ESP32 have not been run, so authenticated heartbeat time fallback, invalid-date runtime rejection, telemetry acceptance and dashboard visibility remain unverified.

## Recommended Actions

1. If global retraining is needed, approve and implement a narrowly scoped, server-validated platform-admin policy before enabling the endpoint.
2. Run the skipped migration tests and authenticated browser flows against isolated development services.
3. Review Render gateway logs for the observed 503 and confirm stable telemetry forwarding before relying on live hardware data.
4. Before deployment, verify the production backend/frontend versions, authentication settings, and database migration compatibility.
