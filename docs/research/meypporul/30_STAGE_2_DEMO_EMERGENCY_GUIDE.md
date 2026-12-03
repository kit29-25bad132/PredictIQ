# Stage 2 demonstration emergency guide

## Connected demonstration

Start three terminals from the repository root:

```powershell
.\scripts\start-local-connected.ps1 -Python .\.venv\Scripts\python.exe -Port 8000
```

```powershell
Set-Location frontend
$env:PORT = '3000'
npm run dev
```

```powershell
Set-Location deploy\gateway
python -m uvicorn main:app --host 0.0.0.0 --port 9000
```

Verify `http://127.0.0.1:8000/api/health`, `http://127.0.0.1:8000/api/ready`,
`http://localhost:3000` and the gateway `/health` endpoint. The connected
launcher refuses a missing or mismatched trusted model and refuses process-level
database overrides.

## Offline demonstration

```powershell
.\scripts\start-offline-research.ps1 -Python .\.venv\Scripts\python.exe
```

For the browser demonstrator:

```powershell
Set-Location ..\Dec01_Conclave_Sprint
$env:PYTHONPATH = '.runtime-py312'
..\PredictIQ\.venv\Scripts\python.exe local_demo.py --port 8765
```

Open `http://127.0.0.1:8765`. It uses only the approved local artifact and
synthetic inputs; it does not contact Supabase, Render, Vercel or the gateway.

## Shutdown

Use `Ctrl+C` in each terminal. If a temporary validation process remains, first
confirm its command line and port, then stop only that process tree. Do not stop
the active gateway or port-8000 backend by PID guess.

## Common failures

- **Model 503:** restart through the connected launcher; confirm the external
  December package exists and its SHA-256 matches the approved digest.
- **Database override refusal:** clear inherited `DATABASE_URL`/`DB_*` process
  variables and start a fresh terminal; do not paste a connection string into
  source code.
- **401/organization error:** sign in again, wait for workspace initialization,
  and discard stale browser storage only after recording the browser state.
- **No telemetry:** confirm gateway health, port 9000, and the authorized Wokwi
  device; an authorized asset with no readings must remain in the waiting state.
- **Port in use:** identify the listener with `netstat -ano`; terminate only a
  confirmed PredictIQ process. Never kill an unrelated Python/Node process.

## Deferred release features

Durable PostgreSQL investigation storage, production model artifact delivery,
voice intelligence, new models, schema migration and cloud deployment changes
remain deliberately deferred.
