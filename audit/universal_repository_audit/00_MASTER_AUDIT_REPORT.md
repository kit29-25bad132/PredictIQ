# PredictIQ universal repository audit

**Audit timestamp:** 2026-11-26 (Asia/Kolkata)  
**Repository snapshot:** `main` at `3688d72c4dd016ca3381b0d96af8532e4c6ca34f`  
**Status:** PARTIAL, evidence-driven static audit with limited safe local verification.

## Scope and method

This report is a read-only reconstruction of the tracked repository. Source, configuration, migrations, tests, firmware, frontend, ML, deployment files and documentation were inventoried. Dependency/vendor trees (`.venv`, `frontend/node_modules`, PlatformIO `.pio`) are accounted for but excluded from line-by-line review. Secrets were not read or reproduced. Existing user changes were preserved.

The tracked working tree was already dirty at audit start: deleted metadata files under `backend/.pytest-basetemp-*`. Those files are test artifacts, not application edits, and were not changed by this audit.

Evidence terms: E1 source, E2 static analysis, E3 executed test, E4 local runtime, E7 documentation, E8 inference. A source-supported feature without an independently captured execution trace is **IMPLEMENTED_UNVERIFIED**.

## Identity and actual architecture

PredictIQ is a condition-monitoring and maintenance-management prototype. It contains:

```mermaid
flowchart LR
  ESP[ESP32 / Wokwi firmware] -->|HTTP JSON; API key or gateway bearer token| API[FastAPI /api]
  UI[React/Vite SPA] -->|Supabase JWT + REST| API
  API --> DB[(PostgreSQL via SQLAlchemy/Alembic)]
  API --> HE[Deterministic health engine]
  HE --> AL[Alerts]
  HE --> PR[Physics-rule prototype predictions]
  PR --> FB[Technician feedback / ground truth]
  FB --> ML[Governed RandomForest training when adequate labels exist]
```

The API is mounted from `backend/app/main.py`; its `lifespan` deliberately does not create or migrate schema. Data persistence is PostgreSQL in production and Alembic owns migrations `001`–`010`. Tenant enforcement combines Supabase JWT verification/membership resolution for user operations, registered device context for telemetry, and a device API-key write gate. The browser also retains a separate HMAC-signed operator cookie flow.

## Verified core behavior from source

* Ingestion is `POST /api/sensor-data`; schemas bound temperature to -50..300 C, vibration to 0..100, current to 0..1000, and RPM to 0..60000 in `core/config.py:93-102` and schema/API code. E1.
* Health state is a max-severity rule: values at >=100% of temp/vibration/current limit are WARNING; >=120% are CRITICAL. RPM deviation is >=10% WARNING and >=20% CRITICAL. Defaults are 1450 RPM, 10 A, 75 C, 4.5 mm/s. See `services/health_engine.py:30-130`. E1.
* Non-normal readings create de-duplicated alerts (five-minute telemetry-time cooldown). Complete degraded readings may create deterministic prototype predictions (ten-minute telemetry-time cooldown). E1.
* The default prediction is not a trained model: weighted vibration/temperature/current stress is fed to a logistic transform, clamped to 0.04..0.96 and labelled `physics-rule-v1`, `is_prototype=true`; RPM does not enter that risk formula. `ml/prediction.py:25-113`. E1.
* A governed RandomForest pathway exists in `ml/train.py`, but it requires real feedback labels and gates data sufficiency. No committed trained model artifact was found. **IMPLEMENTED_UNVERIFIED**, E1/E2.
* Wokwi implements DS18B20, MPU6050, ADC current and interrupt pulse RPM collection. Its acceleration-to-velocity conversion is explicitly simulation calibration, not physical validation. `firmware/wokwi/src/sensors.cpp:33-130`. E1.
* The physical ESP32 firmware marks all four sensor channels NOT_CONFIGURED unless wiring/pins are supplied. It is a scaffold for real sensor acquisition, not evidence of physical hardware validation. E1.

## Key findings

### FIND-001 — Default development write gate permits anonymous mutations

**Subsystem:** Security; **Severity:** HIGH; **Priority:** P1; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1.  
**Source:** `backend/app/core/auth.py:70-103`, `backend/app/core/config.py:29-32,50-53`.  
**Observed:** missing `DEVICE_API_KEY` opens device writes when `environment != production`; only production fails closed.  
**Impact:** an accidentally development-configured deployed environment can accept arbitrary device/mutating calls.  
**Remediation:** fail closed in every deployed environment, provide explicit local-test override, and add deployment configuration validation.  
**Verification:** unauthenticated write returns 503/401 in every non-test deployment profile.  
**Confidence:** high.

### FIND-002 — “Failure probability” is a calibrated-looking heuristic, not validated probability

**Subsystem:** Prediction/research; **Severity:** HIGH; **Priority:** P1; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1.  
**Source:** `ml/prediction.py:100-113`.  
**Observed:** fixed weights and logistic parameters yield a clipped 0.04–0.96 value with no calibration/training evidence.  
**Impact:** users/reviewers could interpret risk output as a measured probability.  
**Remediation:** label as prototype risk score until calibration against held-out labelled faults; persist calibration/evaluation evidence.  
**Confidence:** high.

### FIND-003 — Physical hardware data path is not implemented end-to-end

**Subsystem:** Firmware; **Severity:** HIGH; **Priority:** P1; **Status:** PARTIALLY_IMPLEMENTED; **Evidence:** E1/E7.  
**Source:** `firmware/esp32/config.h:83-89`, `firmware/esp32/sensors.cpp:26-172`.  
**Observed:** actual sensor GPIO definitions and several acquisition blocks are commented placeholders; readings are intentionally NOT_CONFIGURED.  
**Impact:** physical monitoring claims are unsupported.  
**Remediation:** wire/calibrate actual sensors, implement acquisition paths, record field validation.  
**Confidence:** high.

### FIND-004 — Alert/prediction deduplication has no database uniqueness guarantee

**Subsystem:** Data integrity; **Severity:** MEDIUM; **Priority:** P2; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1/E8.  
**Source:** `services/health_engine.py:97-125,149-160`; migrations `001`, `005`, `007`.  
**Observed:** cooldown is query-then-insert without a unique constraint/transactional serialization.  
**Impact:** concurrent telemetry can create duplicate alerts or predictions.  
**Remediation:** add suitable idempotency key/unique constraint and handle conflicts.  
**Confidence:** medium.

### FIND-005 — Firmware does not persist telemetry offline or retry failed posts

**Subsystem:** Firmware reliability; **Severity:** MEDIUM; **Priority:** P2; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1.  
**Source:** `firmware/wokwi/src/api_client.cpp:102-174`, `firmware/esp32/api_client.cpp`.  
**Observed:** invalid time/sensor/network conditions skip/drop a sample after one POST; no durable queue is present.  
**Impact:** outage telemetry gaps and no delivery guarantee.  
**Remediation:** bounded durable queue with idempotency identity and retry/backoff.  
**Confidence:** high.

## Scientific classification

Most accurate present description: a multi-tenant IoT-oriented condition-monitoring and condition-based-maintenance prototype with deterministic health rules, prototype risk estimation, explainability heuristics, and a data-governed route toward supervised classification. It is **not** a validated prognostic/RUL system; no committed trained artifact, calibration dataset, experimental metrics, or physical validation establishes those claims.

## Audit limitations

* No Postgres database URL designated as disposable; migration integration was not run.
* No physical ESP32, sensor rig, Wokwi session, Supabase credentials, or external Gemini access was used.
* Test-process output could not be persisted to the protected temporary location; execution result is therefore not promoted to E3 in this report.
* A full source-line ledger and compact static inventories are supplied in companion reports/JSON. Dependency bundles are excluded from manual review.

See `40_FINAL_AUDIT_VERDICT.md` for the completion assessment.
