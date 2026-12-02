# Current-state audit addendum — 2026-12-02

## Scope and evidence

This is a dated addendum to the November 26 historical audit, not a replacement for it. It was produced at `main` commit `738288a88f02c8758383dd7539ae40b5d62a3a40` after the Wokwi networking and firmware time-fallback commits. First-party source and active documentation were inspected; dependency, build and cache trees were excluded. No secret values were read or recorded, and no application, deployment, schema or cloud configuration was changed.

Evidence terms: **SOURCE** means implementation was inspected; **HISTORICAL RUNTIME** means a bounded local Wokwi run was verified in the preceding restoration work; **LOCAL TEST** means this audit executed the named command. A source feature is not a claim of production-scale validation.

## Current demonstrable architecture

```text
Wokwi ESP32-S3 simulator
  -> Wokwi VS Code extension bundled private network
  -> host.wokwi.internal:9000
  -> local PredictIQ gateway (FastAPI transport adapter)
  -> Render FastAPI backend
  -> Supabase PostgreSQL

Vercel React/Vite frontend -> Vercel API proxy -> Render backend
```

The active Wokwi configuration has no external `[net] gateway` override. The verified workflow therefore does **not** need `wokwigw.exe`, a port 9011 listener, a second gateway terminal, or a Smart App Control exception. The standalone gateway remains an optional alternative only. Firmware uses a gateway bearer token locally; the local gateway keeps the Render device key out of firmware and forwards only allowed requests upstream. Direct HTTPS support exists in firmware but is not the selected demonstration path because of prior TLS connectivity evidence.

Historical runtime evidence from the restoration work: Wokwi connected to `Wokwi-GUEST`; the bundled private route reached the local gateway; authenticated heartbeat returned HTTP 200; telemetry returned HTTP 201 from the Render path. The simulator run was bounded and stopped. Source shows successful ingestion persists a reading, evaluates health, and returns 201; this audit did not independently query Supabase or visually verify the deployed dashboard.

## Feature status matrix

| Area | Status | Evidence and presentation boundary |
|---|---|---|
| Wokwi simulated sensing and Wi-Fi | RUNTIME-VERIFIED (historical) | DS18B20, MPU6050, simulated ADC current and pulse RPM booted; simulation values are not physical calibration. |
| Bundled private gateway path | RUNTIME-VERIFIED (historical) | VS Code extension route to `host.wokwi.internal:9000`; no port 9011 requirement. |
| Local gateway authentication/forwarding | RUNTIME-VERIFIED (historical) | Valid gateway credential accepted, invalid credential rejected, health 200 and upstream telemetry 201 observed without exposing values. |
| Telemetry ingestion, persistence call and deterministic health trigger | IMPLEMENTED; partial runtime evidence | `/api/sensor-data` validates device/machine, writes `SensorReading`, calls `evaluate_reading`, commits and returns 201. Database contents were not independently inspected in this audit. |
| Multi-tenant user workflow | IMPLEMENTED_UNVERIFIED | Supabase/JWKS membership and organization-scoped query paths are present; no controlled user-session test was run. |
| Alerts and maintenance | IMPLEMENTED_UNVERIFIED | Alert lifecycle and maintenance APIs/UI exist; concurrent idempotency is not demonstrated. |
| Prototype risk prediction | IMPLEMENTED_UNVERIFIED | `physics-rule-v1`, `is_prototype=true`; deterministic heuristic, not calibrated probability and not RUL. |
| XAI | PARTIAL | Rule-derived normalized attribution is the normal path. Genuine SHAP requires a supplied model and optional package; do not describe all explanations as SHAP. |
| Governed ML training | IMPLEMENTED_UNVERIFIED | RandomForest training is gated by sufficient real feedback; no committed trained artifact or evaluation record. |
| Gemini assistant | IMPLEMENTED_UNVERIFIED | Backend provider and text assistant route exist; external credentials/service behavior was not exercised. |
| Physical ESP32 sensing | PARTIAL / NOT RUNTIME-VERIFIED | ESP32-S3 scaffold and API client exist, but sensor pins/acquisition remain intentionally unconfigured pending hardware wiring/calibration. |
| Offline durable telemetry | NOT IMPLEMENTED | Samples are skipped/dropped on invalid time, sensor or network failure; no persistent queue/retry. |
| Voice / voice-to-report | NOT IMPLEMENTED | Documentation plans it; no implementation found. |
| MEYPPORUL, MEGDA, CEA, AER, case-based reasoning, machine passports | NOT IMPLEMENTED | No implementation found under those names or equivalent dedicated subsystem. |
| RUL, accuracy, industrial certification | NOT IMPLEMENTED / UNVALIDATED | No validated RUL, calibrated probability or accuracy claim is supportable. |

## Subsystem reconstruction

**Frontend.** React/Vite pages cover dashboard, live monitoring, machines, sensor data, predictions, alerts, maintenance, feedback, settings, authentication and an assistant. The Vercel proxy forwards API traffic and preserves relevant headers. `npm run lint` passed; the proxy suite passed 13/13. Browser-rendered, Supabase-authenticated and deployed-dashboard checks remain unverified.

**Backend and data.** FastAPI mounts sensor, machine/device, alert, maintenance, prediction, feedback, health, user, assistant, simulation, organization, demo-session and public-demo routers. SQLAlchemy models cover organizations/memberships, machines, demo sessions, devices, readings, maintenance, predictions, alerts, feedback and simulation configuration. Alembic has revisions 001–011; migrations remain explicit and are not run at application startup. Device ingestion is distinct from user authentication. The development missing-device-key posture remains a deployment risk; production is intended to fail closed.

**Health, prediction, XAI and feedback.** Health is a deterministic maximum-severity threshold engine. Temperature, vibration and current warn at limit and critical at 120% of limit; RPM deviation warns at 10% and critical at 20%. Degraded readings can create cooldown-limited alerts and prototype predictions. The prediction combines vibration/temperature/current stress and a logistic transform; it does not produce RUL. Feedback is organization scoped and protected against demo-data training contamination. Training requires real labels and is not evidence that a usable model exists.

**Firmware and Wokwi.** Wokwi uses an ESP32-S3 with the documented simulated sensors and sends full valid readings only. It attempts SNTP and can set UTC from the authenticated heartbeat response `Date` header when SNTP fails. The physical target deliberately reports sensors as unconfigured until real hardware is wired and calibrated. Secure HTTPS behavior is source-supported; insecure TLS is a test-only compile flag and is not part of the current bundled-gateway workflow.

## Verification executed in this audit

| Command | Result | Interpretation |
|---|---|---|
| `npm run lint` in `frontend` | PASS | TypeScript check completed. |
| `npm run test:proxy` in `frontend` | PASS, 13/13 | Vercel proxy behavior covered by its local suite. |
| `npm run build` in `frontend` | BLOCKED | `esbuild` spawn returned Windows `EPERM`; no source build failure was established. |
| `python -m pytest backend/tests -q -p no:cacheprovider` | BLOCKED at collection | Python 3.14 environment lacked `jwt` (`PyJWT`); 19 collection errors, so no backend pass/fail result is claimed. CI specifies Python 3.12 and installs `backend/requirements.txt`. |

## Security, configuration and deployment boundaries

Environment files and certificate/key patterns are ignored by `.gitignore`; only `.env.example` templates are tracked. Gateway and device credentials were not printed. The architecture relies on local gateway secrets, Render backend configuration, Supabase configuration/authentication, Vercel frontend configuration and, optionally, Gemini configuration. Current cloud status is user-reported and historical runtime evidence; this audit made no cloud calls or changes.

Security strengths visible in source include server-side gateway forwarding, token comparison, tenant-scoped data paths, Supabase-oriented user authentication, and default TLS verification. Remaining risks include development-mode write gating, process-local rate limiting, application-level cooldown deduplication under concurrency, dropped offline telemetry, and the absence of production-scale operational testing.

## DRDO-conclave readiness — 2026-12-05

**Conditional demonstration readiness: READY for a bounded Wokwi simulation demonstration.** The strongest defensible story is simulated machine telemetry through the bundled Wokwi private network, local gateway, deployed backend, deterministic health state, alert/prediction prototype and dashboard. It must be described as a prototype simulation, not as physical sensing, trained predictive maintenance, validated XAI, RUL, or certified deployment.

Pre-demo gates: start the local gateway from its configured directory; confirm `/health` is 200; open the Wokwi project in VS Code; start the simulator; confirm Wi-Fi, authenticated heartbeat 200, UTC synchronization (SNTP or HTTP-date fallback), and telemetry 201; then show the intended bounded readings. Retain a known-good firmware build and do not disclose credentials. A backup visual or recorded trace is prudent because the laptop-local gateway remains part of this demo path.

## Priority blockers and next evidence

1. Use the CI-aligned Python 3.12 environment with declared backend requirements, then rerun the backend suite without changing application code.
2. Perform a controlled browser/deployed-dashboard check and a read-only confirmation of persisted TEST-001 telemetry with authorized access.
3. Run migrations and ingestion/concurrency checks only against a disposable database.
4. Complete physical sensor integration, calibration and field evidence before any physical-monitoring claim.
5. Collect labelled, governed feedback and held-out evaluation before claiming ML accuracy, calibrated failure probability, SHAP availability or RUL.
6. Add a designed, bounded offline queue/idempotency solution only as future engineering work; it is not present today.

## Audit verdict

The repository is a coherent condition-monitoring prototype with a now-demonstrated Wokwi-to-Render telemetry route. It is suitable for a carefully bounded simulation demonstration. It is not yet supported as a physically validated, offline-capable, trained-ML, RUL, or scientifically calibrated predictive-maintenance system.
