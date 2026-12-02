# OAuth correction and MEYPPORUL deployment readiness

## Root cause and evidence

The inspected Google sign-in implementation already used `window.location.origin + /auth/callback`. No hardcoded production OAuth redirect was found in application source. The reported localhost-to-production redirect is consistent with Supabase rejecting an unlisted localhost redirect and falling back to its production Site URL. The remote Auth URL configuration and the browser's original authorize request were not accessible in this run, so this configuration diagnosis is an inference, not a verified dashboard observation. An older deployed bundle could also differ from this workspace.

Two confirmed application defects amplified the failure: the Google flow dropped the requested protected destination (`next`), and a root `/?code=...` callback selected the landing page. PKCE verifiers and sessions are origin-scoped; a localhost verifier cannot complete a production-origin exchange. Never move a code/verifier between origins. Correct the allow-list and start a NEW login at the intended origin.

## Changes

- Fixed exact callback URL on the current origin; store sanitized return destination in same-tab, same-origin sessionStorage. `/meypporul` is retained; absent/unsafe/auth-loop targets return to `/dashboard`. No wildcard/query callback allow-list needed.
- Recognize legacy root code/error callbacks before constructing the Supabase client, routing them to `/auth/callback` without forwarding them elsewhere.
- Preserve the existing shared Supabase PKCE client, persistent session storage and automatic refresh. Await client initialization before any fallback exchange; do not exchange an automatically consumed code again.
- Callback navigation waits for completed callback processing AND authenticated state. Provider/initialization errors cannot be hidden by an already-existing session. Clean callback codes/errors/fragments from browser history after processing. Unknown authentication error payloads are not reflected/logged.
- Existing backend JWT verification, tenant membership and frontend protected-route guard remain authoritative/unchanged. No service-role key, bypass or new middleware was introduced. This is a Vite SPA, not a Next.js cookie-middleware application.
- Added environment/return-route regressions and actual Supabase SDK storage/reload/logout tests with mocked HTTP.

Changed this task: `frontend/src/lib/authGuard.ts`, `frontend/src/context/AuthContext.tsx`, `frontend/src/App.tsx`, `frontend/src/pages/auth/AuthCallbackPage.tsx`, `frontend/src/lib/authSession.ts`, `frontend/src/tests/authSystem.test.ts`, new `frontend/src/tests/authPersistence.test.ts`, `frontend/package.json`, `frontend/.env.example`, this report. Prior MEYPPORUL changes remain unstaged and preserved.

## Manual Supabase configuration (required)

Authentication > URL Configuration:

Site URL:
```
https://predictiq-neon.vercel.app
```

Redirect URLs, one exact entry each:
```
http://localhost:3000/auth/callback
https://predictiq-neon.vercel.app/auth/callback
http://localhost:3000/reset-password
https://predictiq-neon.vercel.app/reset-password
```

Do not switch Site URL back and forth for local development. Do not add broad production wildcards. If using 127.0.0.1, a different port, a preview hostname or a custom domain, add its exact callback/recovery URL separately and initiate/complete login on that same origin. The requested route is stored locally, so `/meypporul` does not need an OAuth redirect entry.

Authentication > Providers > Google: retain the enabled provider and its existing client credentials. In Google Cloud's OAuth Web client, the authorized redirect URI is the Supabase project's displayed callback (`https://<project-ref>.supabase.co/auth/v1/callback`), NOT the frontend callback. If configuring authorized JavaScript origins, use `http://localhost:3000` and `https://predictiq-neon.vercel.app`. Google client secret stays in Supabase. Provider consent-screen restrictions/test-user access must permit the intended account.

Official references: [Supabase redirect configuration](https://supabase.com/docs/guides/auth/redirect-urls), [Google provider setup](https://supabase.com/docs/guides/auth/social-sign-in/auth-google).

## Actual checks

- `npm run test:auth`: authSystem suite 114/114 assertions passed. Additional `authPersistence.test.ts` passed 8 assertions using the real installed Supabase SDK, isolated in-memory storage and mocked refresh/logout HTTP. It verifies reconstruction of a client from persisted state, refreshed state persistence, logout removal and signed-out reload. These are not a live Google consent test or browser-localStorage end-to-end test.
- `npm run lint`: passed.
- `npm run test:proxy`: 13/13 passed.
- `npm run build`: passed, 2355 modules, existing ~1.82 MB JavaScript bundle warning. No install/upgrade required.
- Public read-only HTTP checks: Vercel `/auth/callback` and `/meypporul` 200 HTML; Vercel `/api/health` and Render `/api/health` 200 JSON; both origins' `/api/meypporul/status` 401 without credentials. This proves route reachability/proxy operation and an authentication boundary, not model availability or the latest source deployment.
- Local frontend public Supabase URL/key are SET. Root backend Supabase URL, DATABASE_URL and CORS_ORIGINS are SET. Values were not printed. Local `VITE_BACKEND_URL`/`VITE_GATEWAY_URL` exist but are not read by the inspected frontend API/auth client; neither controls OAuth. `VITE_API_URL` must remain unset for the intended same-origin proxy.
- Remote environment values, Supabase allow-list, Render disk attachment, deployed artifact hash and authenticated production inference were not verified. No cloud configuration changed.

## Deployment readiness and exact operator procedure (after approval)

Do not treat successful frontend build or public health as complete research readiness. Keep existing telemetry credentials/database/deploy architecture unchanged. No schema migration is required for this change.

### 1. Review/publication

Review the entire working tree, including prior MEYPPORUL additions and reports 47/48. User performs staging/commit/push only after approval. No staging, commit, push or deployment was performed here.

### 2. Render backend

Retain the existing service and its runtime type. For a native Python service with repository root as working directory, the concrete build/start commands are:

```sh
python -m pip install -r backend/requirements.txt 'scikit-learn==1.8.0'
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port "$PORT"
```

Use an approved supported Python runtime compatible with scikit-learn 1.8.0 (existing Dockerfile specifies Python 3.12). Current general requirements allow `scikit-learn>=1.4.0`, which does NOT guarantee model compatibility. If the existing service is Docker-based, do not switch it to native Python: its dependency installation must first be reviewed to pin 1.8.0; the native build command above does not affect Docker builds. No Dockerfile was changed during this OAuth task. Preserve existing dependency versions where possible and verify model inference in the actual Linux runtime.

Required backend settings, names only unless a public/default value is shown:

- Preserve `DATABASE_URL` (existing database and TLS), `DEVICE_API_KEY` and existing deployment-specific settings.
- `SUPABASE_URL`: same project as frontend. `SUPABASE_JWT_AUDIENCE=authenticated`. Normally leave `SUPABASE_JWKS_URL` and `SUPABASE_JWT_ISSUER` unset to derive them from SUPABASE_URL; if set, they must match that project.
- Retain/review existing `DEMO_ALLOWED_USER_ID` restriction if configured; it can intentionally deny other valid Google users. Do not disable it to disguise access errors.
- `APP_ENV=production`.
- `CORS_ORIGINS=https://predictiq-neon.vercel.app,http://localhost:3000` if both browser origins must call the backend. With same-origin `/api` proxies, direct cross-origin calls are unnecessary; explicit origins are still preferable to `*`. Do not remove other intentionally supported domains.
- After provisioning durable storage below: `MEYPPORUL_MODEL_PATH=/var/data/meypporul/local_model.joblib`; `MEYPPORUL_RESEARCH_STORE=/var/data/meypporul/investigations.jsonl`.

### 3. Artifact and persistence blocker

The trusted model is external to the repository and is NOT in the Docker build context/image. Deploying Git alone cannot install it. Required SHA-256: `263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b`. The backend verifies this before deserialization and requires scikit-learn 1.8.0.

Render's default filesystem is ephemeral. A relative `.runtime/...jsonl` path is NOT durable on Render. A paid persistent disk preserves files only beneath its mount path; it has single-instance and deployment constraints. [Official Render disk documentation](https://render.com/docs/disks).

Minimum architecture-preserving research deployment: after approval, attach a persistent disk at `/var/data` to the existing eligible backend service, use a single service instance, and provision the verified model there. In its Render Shell:

```sh
mkdir -p /var/data/meypporul
```

From the local repository root, transfer ONLY the approved model using the SSH target shown in that service's Render Connect panel (replace the placeholder with that exact target; no credentials go in Git):

```powershell
scp -s '..\Dec01_Conclave_Sprint\local_model.joblib' '<RENDER_SSH_TARGET>:/var/data/meypporul/local_model.joblib'
```

Then in Render Shell:

```sh
sha256sum /var/data/meypporul/local_model.joblib
python -c "import sklearn; print(sklearn.__version__)"
```

Compare the exact hash/version before enabling inference. Secure directory access to the service account and arrange backups. Do not copy local investigation records by default. Set the two MEYPPORUL variables above and restart/redeploy only after approval. Native build/predeploy steps cannot rely on the runtime-mounted disk. The reviewed JSONL store uses Linux flock and fsync, but Linux/Render restart durability has not been tested here. For limited single-instance research use this can preserve the existing mechanism; a shared managed database/object-store design is required before horizontal scaling or production-grade research record guarantees. That would be a separate approved persistence change, not part of this OAuth fix. Without a durable disk/approved alternative, leave research persistence disabled and report it as unavailable.

### 4. Vercel frontend

- Project Root Directory: `frontend`.
- Install command: `npm ci`.
- Build command: `npm run build`.
- Output Directory: `dist`.
- Build-time `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`: existing public configuration for the SAME Supabase project. Never use service-role material in VITE variables.
- Runtime `BACKEND_ORIGIN=https://predictiq-backend-771t.onrender.com` (origin only, no `/api`). Leave `VITE_API_URL` unset. Clear any old custom API override through application Settings if present; the API client otherwise uses same-origin `/api`.
- Keep `frontend/vercel.json`: `/api/*` goes to the existing serverless proxy and other paths go to index.html. This already supports `/auth/callback` and `/meypporul`; no new middleware is needed.
- After backend preparation and manual publication, redeploy the selected approved revision. Frontend build-time environment changes require a rebuild. Do not use a deployment with missing research backend capabilities as evidence the OAuth fix failed.

### 5. Local run and acceptance

From the repository root, in separate terminals:

```powershell
.\scripts\start-meypporul-local.ps1 -Python "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
```

```powershell
Set-Location frontend
$env:BACKEND_ORIGIN = 'http://127.0.0.1:8001'
npm run dev
```

After saving the Supabase URL configuration, begin a NEW Google login at `http://localhost:3000/meypporul`. Confirm it returns to the local callback and then `/meypporul`, workspace initialization completes, and refresh retains the session. Repeat in a separate browser profile at `https://predictiq-neon.vercel.app/meypporul` after deploying the approved revision. Root sign-in defaults to `/dashboard`. Cancel Google consent and confirm a clean error without navigating into private content. Log out, reload a protected route and confirm sign-in is required. SDK default logout revokes sessions globally; it may invalidate other-origin refresh sessions on the same account—independent origin storage does not mean independent accounts or global revocation scopes. This existing security behaviour was preserved.

Verify signed-in `/api/meypporul/status`, all five research inferences, save/read with ownership, then a controlled backend restart and re-read of the same record on the disk. A 401 means authentication/session, 403/404 may mean organization authorization, and 503 research errors mean model/store provisioning. No live Google login, authenticated deployed model inference, or Render restart was performed in this task. Those are remaining acceptance checks, not claimed successes.
