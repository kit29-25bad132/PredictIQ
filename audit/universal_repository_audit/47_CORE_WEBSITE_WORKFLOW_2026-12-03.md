# Core MEYPPORUL website workflow — 2026-12-03

This checkpoint supersedes the incomplete-workflow/testing statements in report 46; historical reports remain unchanged. Baseline HEAD: `e005fc3bea867d6a7c99a6c45c79c1c8844717fb`. No staging, commits, deployment, cloud changes, firmware rebuilds or external dataset training.

## Implementation

The existing lab now provides six sections: scenario execution and ground truth, dual health, contextual evidence, verification, investigation review/storage, and the separate illustrative engineering comparison. Actual trusted-model inference supplies probabilities, hypothesis marginals, assurance reasons, operating context, channel statistics and AER rankings. Requests are single-flight, abortable and generation-guarded; identity/workspace changes reset the page. The direct `/meypporul` route survives reload.

Verification captures source (simulated or user supplied), provenance, observation, channel, outcome and optional normalized reference value. The backend recomputes the original scenario and preserves model probabilities: no validated observation-to-model mapping exists. Reassessment explicitly remains unresolved; disputed observations add conflict, and original envelope/ambiguity warnings remain. Engineer acknowledgement is advisory and never confirms a physical fault.

Typed requests reject unknown fields, nonfinite numbers, malformed shapes, unknown units, invalid sources and unacknowledged reviews. JSONL persistence is opt-in and isolated from telemetry. Server-derived user/org ownership protects retrieval; server recomputation prevents forged diagnoses. UUID idempotency prevents duplicate saves, differing reused requests conflict, OS file locks serialize writes, and fsync precedes success. Corrupt storage fails closed. Local file permissions remain the operator's responsibility; this is not encrypted cloud storage or a production audit database.

Model bytes are hashed before deserialization, loaded from those same bytes, and require scikit-learn 1.8.0. SHA-256: `263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b`. The artifact remains external to Git.

## Actual scenario results

Probabilities are ordered H0, H1, H2, H3 and rounded here only.

| Case | Assessment | Probabilities | Accepted | AER action |
|---|---|---|---|---|
| 0 Normal | Neither abnormal | .960854, .024157, .014890, .000099 | Yes | Independent measurement-chain check |
| 1 Measurement | Measurement only | .115874, .855212, .009568, .019347 | Yes | Independent measurement-chain check |
| 2 Machine | Machine only | .000943, .000133, .908111, .090813 | Yes | Independent measurement-chain check |
| 3 Combined | Both abnormal | .000000, .005828, .032634, .961538 | Yes | Independent measurement-chain check |
| 4 Unsupported | Unresolved / abstain | .098752, .533238, .014812, .353198 | No | Combined reference checks |

Case 4 reasons: OUTSIDE_OPERATING_ENVELOPE, LOW_CONFIDENCE, AMBIGUOUS_PREDICTION_SET. AER uses the original assumed likelihoods and costs, not physically validated probabilities. Acceptance is a synthetic research gate, not physical diagnosis. Normalized research inputs must not receive arbitrary engineering-unit telemetry.

## Executed checks

| Check | Result / scope |
|---|---|
| Focused service + authenticated API | 27 passed in 11.26s, including added process-restart test |
| Full backend suite (before final restart test/import-error guard) | 382 passed, 5 skipped in 27.48s; migration database unavailable for skipped tests |
| Frontend lint (`tsc --noEmit`) | PASS |
| Frontend proxy tests | 13/13 PASS |
| Frontend production build | PASS; existing large bundle warning (~1.82 MB JS) |
| Git whitespace check | PASS; Git reports LF/CRLF normalization warnings |
| Fresh process persistence | PASS: save process exits, new interpreter reads identical complete record with model path removed |
| Browser walkthrough/screenshots | NOT VERIFIED: browser access host returned unavailable; no screenshots captured |

API tests use FastAPI TestClient, genuine locally signed ES256 JWT verification and actual organization-membership lookup in isolated SQLite. Only JWKS retrieval and the database source are replaced by test fixtures. These are not live Supabase-login, deployed API, networked HTTP or browser end-to-end tests. All five inference scenarios, verification, save/load, 401 unauthenticated access, 404 other-user/organization reads, 422 invalid inputs, and 503 missing-model/disabled-storage failures were exercised. Service tests also cover conflicting retries, concurrent duplicate saves, corrupt storage and storage I/O failure.

The initial sandbox frontend build failed `spawn EPERM`; the approved execution outside the tool sandbox passed. Sandbox access to the isolated dependency directory initially prevented normal PyJWT imports; approved execution passed. No Windows security setting was changed. Previously documented Windows limitations remain historical observations, not evidence that these commands remain blocked. The pre-existing virtual-environment launcher was not used. Declared PyJWT[crypto] dependencies were installed only under ignored `.runtime/python`; system CPython 3.14 with scikit-learn 1.8.0 executed these checks.

## Exact local startup

Run from the repository root in an ordinary approved PowerShell terminal. Preserve existing Supabase/auth/database environment configuration; the script does not rewrite it. If Windows policy denies a command, stop and obtain administrator approval rather than changing security settings.

Terminal 1:

```powershell
$approvedPython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python314\python.exe'
.\scripts\start-meypporul-local.ps1 -Python $approvedPython
```

The script verifies the model in sibling `Dec01_Conclave_Sprint`, sets process-local `MEYPPORUL_MODEL_PATH` and `MEYPPORUL_RESEARCH_STORE` (default `.runtime/meypporul/investigations.jsonl`), includes existing isolated dependencies, and starts `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001`. Alternate approved paths can be supplied with `-ModelPath` and `-StorePath`. No model or record is copied. This script's launch itself has not been exercised against live cloud authentication during this checkpoint.

Terminal 2, from the repository root:

```powershell
Set-Location frontend
$env:BACKEND_ORIGIN = 'http://127.0.0.1:8001'
$env:PORT = '3000'
npm run dev
```

Open `http://localhost:3000/meypporul` and sign in with the existing authorized account/workspace. No device credential belongs in the browser. Stop either server with Ctrl+C.

Repeat focused tests from repository root:

```powershell
$env:PYTHONPATH = Join-Path $PWD '.runtime\python'
$env:DATABASE_URL = ''
$env:DB_HOST = ''
$env:MEYPPORUL_MODEL_PATH = Join-Path (Split-Path -Parent $PWD) 'Dec01_Conclave_Sprint\local_model.joblib'
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -m pytest backend/tests/test_meypporul.py backend/tests/test_meypporul_api.py -q -p no:cacheprovider
```

Use a separate test terminal: the blank database variables are intentional test isolation, not application runtime configuration.

## Manual browser acceptance checklist (outstanding)

1. Sign in, enter MEYPPORUL Lab, and execute each of the five cases. Compare the table above; reveal ground truth only after inference. Inspect signal gaps, marginals, context, evidence and assurance.
2. For case 4 inspect abstention and combined-reference recommendation. Enter an explicitly simulated reference with honest provenance, observation and outcome. Submit; verify unchanged probabilities and an unresolved reassessment. Repeat with DISPUTES and inspect conflict.
3. Complete engineer observations and acknowledgement. Save; record the returned ID, timestamp and model version. Retrieve the ID. Restart the backend with the same store, then retrieve again. The automated separate-process storage test passed; this browser restart check remains manual.
4. Attempt an empty/invalid verification; ensure no success is shown. Stop the local backend and attempt a request; verify visible error and retry controls. Restore it and confirm a new execution works.
5. In a separate local backend session omit the model or store variable; check explicit configuration failure. Do not change the main runtime configuration or production environment for this test.
6. Switch scenarios/workspaces while requests are pending and check that no stale result appears. Try repeated clicks; ensure a single save. Review layout at narrow and desktop widths.
7. Confirm ordinary dashboard monitoring still renders without feeding its physical-unit telemetry into the research model. This visual integration check remains outstanding; backend regressions and proxy tests passed.

## Changed files and review status

Modified: `.gitignore`; `backend/app/api/meypporul.py`; `backend/app/services/meypporul.py`; `backend/tests/test_meypporul.py`; `frontend/src/App.tsx`; `frontend/src/components/Header.tsx`; `frontend/src/lib/demoMode.ts`; `frontend/src/pages/MeypporulPage.tsx`; `frontend/src/services/api.ts`.

Added: `backend/app/schemas/meypporul.py`; `backend/app/services/meypporul_store.py`; `backend/tests/test_meypporul_api.py`; `frontend/src/types/meypporul.ts`; `scripts/start-meypporul-local.ps1`; this report.

Tracked-file diff at handoff: 9 modified files, 472 insertions and 100 deletions, plus the six new files listed above (untracked files are excluded by Git's default diff statistics). Nothing staged. Existing inaccessible `backend/pytest-cache-files-*` directories generate Git status warnings; they were not deleted or migrated. Runtime records/dependencies remain ignored. No credentials are included in these changes.

Suggested commit message: `feat(meypporul): complete evidence verification and durable investigation workflow`

Implementation and local automated checks are ready for review. Signed-in browser acceptance remains outstanding. No claim of physical validation, cloud end-to-end verification, prediction improvement or validated sensor diagnosis is made.
