# Dual environment readiness — 2026-12-03

## Confirmed local telemetry diagnosis

The authoritative backend liveness endpoint is `GET /api/health`; strict database readiness is `GET /api/ready`. The frontend's default same-origin proxy targets `http://localhost:8000`, while the earlier MEYPPORUL-only script started Uvicorn on port 8001. Running that script with the frontend's default proxy therefore leaves the dashboard pointed at the wrong backend. A second failure mode is starting without the root `.env`: the database layer then has no configured PostgreSQL URL and cannot load registered machines/readings. The old script did not intentionally override `DATABASE_URL` to SQLite, but it also did not verify that the configured cloud database was present.

The new connected startup script fails closed unless root `.env` contains a non-empty `DATABASE_URL`; it does not create assets, seed data, substitute telemetry, or select SQLite. It starts the existing backend on 8000, matching the frontend dev proxy. The UI's existing data contracts remain authoritative: NULL/empty values mean the selected organization has no returned readings/assets or the backend/database request did not complete, not that data should be fabricated.

## Environment modes

There remains one application codebase. `VITE_APP_MODE` controls only a visible operating-mode badge: `connected` (local PostgreSQL and Wokwi), `production` (Vercel/Render), or `offline` (explicit fallback). It does not grant access, bypass Supabase, or alter backend authorization.

### Local connected demonstration

Terminal 1, repository root:

```powershell
.\scripts\start-local-connected.ps1 -Python "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
```

Terminal 2:

```powershell
Set-Location frontend
$env:BACKEND_ORIGIN = 'http://127.0.0.1:8000'
$env:VITE_APP_MODE = 'connected'
npm run dev
```

Then check `http://127.0.0.1:8000/api/health`, `http://127.0.0.1:8000/api/ready`, and open `http://localhost:3000`. Sign in using the configured Supabase project. Wokwi continues to use the existing gateway on 9000; the backend receives device telemetry through the existing device-authenticated ingestion path. No duplicate machines or readings are created by these commands.

MEYPPORUL model and local JSONL persistence use the separate previously reviewed script when needed:

```powershell
.\scripts\start-meypporul-local.ps1 -Python "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
```

That script is research-only and uses port 8001. Use it with a frontend `BACKEND_ORIGIN=http://127.0.0.1:8001` when running the MEYPPORUL-only local workflow; do not run both backends on one port.

### Online deployment

Vercel project root `frontend`; install `npm ci`; build `npm run build`; output `dist`. Set build-time `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, and `VITE_APP_MODE=production`. Set runtime `BACKEND_ORIGIN=https://predictiq-backend-771t.onrender.com`; leave `VITE_API_URL` unset. The existing `/api` proxy is same-origin and forwards authorization and tenant headers.

Render must retain the existing PostgreSQL `DATABASE_URL`, Supabase JWT settings, device credentials, and CORS configuration. For MEYPPORUL, install `scikit-learn==1.8.0`, provision the checksum-verified model (`263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b`), set `MEYPPORUL_MODEL_PATH`, and use an explicitly durable store path. Render's default filesystem is ephemeral; the JSONL store is suitable only for local/single-instance research or a service backed by an approved persistent disk. It is not a durable production record store on an ordinary Render service. A managed PostgreSQL table or approved persistent disk requires a separate review; no schema or cloud change was made.

### Offline fallback

The complete authenticated production dashboard cannot honestly be called offline-ready: it depends on Supabase authentication, organization membership, PostgreSQL telemetry and the API proxy. The preserved standalone research demonstration is the safe fallback:

```powershell
.\scripts\start-offline-research.ps1 -Python "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
```

It verifies the trusted external model and runs `local_demo.py --self-test` for all five synthetic scenarios. It performs no Supabase request, telemetry write, cloud call or production database operation. Recorded telemetry replay or local dashboard authentication requires an additional isolated design and has not been introduced. Do not label synthetic cases or replay as live physical readings.

## Verification status

Completed: frontend authentication suite 114/114, real Supabase SDK persistence/refresh/logout test 8 assertions, lint, 13 proxy tests, production build, public Vercel/Render health and route checks, and focused MEYPPORUL tests. Not completed: signed-in browser walkthrough, local cloud-database asset count, live Wokwi-to-dashboard observation in this run, Render model provisioning, Render restart persistence, and internet-disconnected full website operation. No online/offline readiness claim is made for those items.

## Changed files

Added `scripts/start-local-connected.ps1`, `scripts/start-offline-research.ps1`, and `frontend/.env.offline.example`; added the mode badge and `VITE_APP_MODE` template; added this audit. Existing OAuth, MEYPPORUL, telemetry, database and deployment architecture remains unchanged. No credentials are included. Nothing is staged, committed, pushed, deployed or deleted.

Suggested commit message: `chore(runtime): document connected and offline demonstration modes`
