# Final Stage 2 Runtime Acceptance

Date: 2026-12-03

## Executed runtime evidence

The connected backend was started with:

```powershell
.\scripts\start-local-connected.ps1 -Python '.\.venv\Scripts\python.exe' -Port 8000
```

Actual results:

- `GET http://127.0.0.1:8000/api/health`: HTTP 200.
- `GET http://127.0.0.1:8000/api/ready`: HTTP 200; database check reported healthy and verified.
- The startup script confirmed use of the configured PostgreSQL connection and did not substitute SQLite or an in-memory database.
- Frontend startup initially failed with Windows `spawn EPERM`; the same existing command started successfully with normal Windows process permissions and reported `http://localhost:3000` with `/api` proxied to `http://localhost:8000`.

## Test results

- Backend: 363 passed, 16 skipped, 9 setup errors. Every remaining error is pytest temporary-directory access (`WinError 5`) in the user's protected `AppData\Local\Temp\pytest-of-kit29` tree. A writable workspace basetemp was attempted, but pytest cleanup itself was denied. No assertion failure was observed in the completed tests.
- Frontend lint/type check: PASS.
- Authentication and persistence suites: 114/114 authentication checks plus persistence checks PASS.
- Proxy suite: 13/13 PASS.
- Production build: PASS with normal Windows process permissions.
- Compact-model reproduction: PASS; unchanged development-only selection chose 30 trees and supplied classification rows matched.

## Acceptance matrix

| Capability | Status | Evidence / blocker |
|---|---|---|
| Backend liveness | PASS | Local `/api/health` 200 |
| PostgreSQL readiness | PASS | Local `/api/ready` database healthy |
| Frontend build | PASS | Vite + esbuild build completed |
| Auth/session logic | PASS | 114/114 automated checks |
| API proxy | PASS | 13/13 automated checks |
| Five genuine research scenarios | PASS | Existing backend scenario/model tests and compact self-test |
| Investigation lifecycle | PASS | Existing authenticated workflow tests; persistence is local JSONL when configured |
| Browser dashboard/OAuth rehearsal | BLOCKED | Browser control host unavailable; manual sign-in would be required |
| Five-minute Wokwi telemetry observation | BLOCKED | No active Wokwi gateway/device session; production telemetry not started |
| Gateway interruption/recovery | BLOCKED | Requires an active authorized Wokwi session |
| Cloud deployment identity | BLOCKED | No cloud inspection or deployment authorized |
| Durable Render research persistence | BLOCKED | Local JSONL is not durable Render storage |
| Offline research CLI | PASS | Existing trusted-model self-test and startup script |
| Offline browser interface | DEFERRED | Existing script is CLI-oriented; no unsupported claim made |
| Local voice prototype | DEFERRED | No verified approved offline speech stack was introduced |

## Scientific and security boundaries

The application continues to distinguish live simulated telemetry, deterministic rule monitoring, synthetic research inference, external semi-synthetic evidence, illustrative verification examples and human-reviewed records. No fabricated posterior, telemetry, physical diagnosis or autonomous action was introduced. No credentials or authorization codes were logged.

## Remaining user-controlled actions

1. Run the local browser rehearsal and manual Google sign-in in a permitted browser session.
2. Start the already-approved Wokwi gateway/device session and observe telemetry for five minutes.
3. Re-run backend tests with an administrator-approved writable pytest temp root, or grant the current user access to the existing pytest temp tree.
4. Separately approve any online release and configure durable research persistence before deployment.

No files were staged, committed, pushed or deployed.

## Final local repair checkpoint (2026-12-04)

- The connected and offline launchers now set the approved model path and JSONL research store on every start, verify the trusted artifact SHA-256 before Uvicorn starts, and prefer the supplied scikit-learn 1.8 runtime when present. No model binary was copied into the repository.
- Trusted artifact: `Dec01_Conclave_Sprint/local_model.joblib`; SHA-256 `263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b`.
- Offline self-test: all five scenarios executed genuine inference successfully. Scenarios 0–3 were accepted as Neither abnormal, Measurement only, Machine only and Both abnormal; scenario 4 correctly abstained outside the envelope and recommended combined reference checks.
- Verification workflow returned `PENDING_ENGINEER_REVIEW` / `VERIFICATION_REQUIRED`; temporary JSONL persistence and owner-scoped retrieval round-tripped successfully. The local JSONL store remains unsuitable as durable Render storage.
- Duplicate packet logs now use machine/timestamp/index identity and suppress repeated polling of the same point; no timestamp-based random key is used.
- Assets with no latest reading now show an explicit “Waiting for telemetry” state, make no estimated values, and back off the expected 404 retry for 15 seconds. The approved Wokwi asset path is unchanged.
- Frontend lint, authentication (114/114), proxy (13/13), workspace (39/39), and production build passed. Focused backend research/startup/tenant tests completed with no assertion failures; protected Windows pytest temporary-directory cleanup remains an environment limitation.

## Deployment-readiness checkpoint (2026-12-04)

- The accumulated working-tree diff remains local-only and contains the Stage 2 authentication/workspace lifecycle repairs, packet de-duplication, no-reading UI handling, launcher model persistence, and this acceptance documentation.
- The complete backend suite was rerun with a new workspace-controlled `--basetemp`; it progressed beyond the former temporary-directory setup failures, but the Windows run did not return a final pytest summary before the runner stopped. No assertion failure was emitted. CI remains the authoritative clean Linux run until this host's long-running integration tests are isolated.
- The supplied offline browser demonstrator served HTTP 200 on loopback and returned a genuine out-of-envelope abstention for case 4 without external connectivity.
- Production model loading and PostgreSQL investigation persistence are documented as review-only designs. No artifact was uploaded and no migration was generated or executed.

## Final release freeze (2026-12-04)

- No new application feature development was added in this freeze. The final local diff was audited; credentials, `.env` files, connection strings, model binaries, JSONL records, temporary directories and caches remain outside the recommended commit set or ignored by Git.
- The trusted model remains outside the repository at the approved December package path and its SHA-256 remains unchanged.
- Confirmed stale temporary validation trees were terminated by command line and port: the temporary backend on 8002 and offline server on 8766. The active gateway on 9000 and connected backend on 8000 were preserved.
- Bounded modified-functionality regression: frontend lint, auth 114/114, proxy 13/13, workspace 39/39, and backend model/startup/simulation tests 19 passed / 11 skipped. The broad Windows backend suite remains deferred because integration workers do not return a final summary reliably on this host.
- Temporary restart checks succeeded for frontend HTTP 200, connected backend `/api/health` PostgreSQL readiness, and gateway `/health` HTTP 200. The connected launcher logged checksum verification before startup.
- Exact connected/offline startup, shutdown and emergency troubleshooting instructions are in `docs/research/meypporul/30_STAGE_2_DEMO_EMERGENCY_GUIDE.md`.
- Final readiness: READY for the controlled local DRDO demonstration after manual browser sign-in and Wokwi observation; NOT ready for production MEYPPORUL research persistence or model artifact delivery.
- Release hygiene note: `.gitignore` now excludes future pytest basetemp directories, but four historical pytest metadata files are already tracked under `backend/.pytest-*`. They should be removed from the final publication commit with the explicit `git rm --cached` commands below; no cache or temporary directory should be staged.
