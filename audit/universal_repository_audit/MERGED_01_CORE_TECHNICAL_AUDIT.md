# Consolidated PredictIQ audit artifact

This file mechanically combines the source files listed below. Each source begins with a SOURCE FILE: marker.


---
SOURCE FILE: 00_MASTER_AUDIT_REPORT.md
---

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

The API is mounted from `backend/app/main.py`; its `lifespan` deliberately does not create or migrate schema. Data persistence is PostgreSQL in production and Alembic owns migrations `001`â€“`010`. Tenant enforcement combines Supabase JWT verification/membership resolution for user operations, registered device context for telemetry, and a device API-key write gate. The browser also retains a separate HMAC-signed operator cookie flow.

## Verified core behavior from source

* Ingestion is `POST /api/sensor-data`; schemas bound temperature to -50..300 C, vibration to 0..100, current to 0..1000, and RPM to 0..60000 in `core/config.py:93-102` and schema/API code. E1.
* Health state is a max-severity rule: values at >=100% of temp/vibration/current limit are WARNING; >=120% are CRITICAL. RPM deviation is >=10% WARNING and >=20% CRITICAL. Defaults are 1450 RPM, 10 A, 75 C, 4.5 mm/s. See `services/health_engine.py:30-130`. E1.
* Non-normal readings create de-duplicated alerts (five-minute telemetry-time cooldown). Complete degraded readings may create deterministic prototype predictions (ten-minute telemetry-time cooldown). E1.
* The default prediction is not a trained model: weighted vibration/temperature/current stress is fed to a logistic transform, clamped to 0.04..0.96 and labelled `physics-rule-v1`, `is_prototype=true`; RPM does not enter that risk formula. `ml/prediction.py:25-113`. E1.
* A governed RandomForest pathway exists in `ml/train.py`, but it requires real feedback labels and gates data sufficiency. No committed trained model artifact was found. **IMPLEMENTED_UNVERIFIED**, E1/E2.
* Wokwi implements DS18B20, MPU6050, ADC current and interrupt pulse RPM collection. Its acceleration-to-velocity conversion is explicitly simulation calibration, not physical validation. `firmware/wokwi/src/sensors.cpp:33-130`. E1.
* The physical ESP32 firmware marks all four sensor channels NOT_CONFIGURED unless wiring/pins are supplied. It is a scaffold for real sensor acquisition, not evidence of physical hardware validation. E1.

## Key findings

### FIND-001 â€” Default development write gate permits anonymous mutations

**Subsystem:** Security; **Severity:** HIGH; **Priority:** P1; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1.  
**Source:** `backend/app/core/auth.py:70-103`, `backend/app/core/config.py:29-32,50-53`.  
**Observed:** missing `DEVICE_API_KEY` opens device writes when `environment != production`; only production fails closed.  
**Impact:** an accidentally development-configured deployed environment can accept arbitrary device/mutating calls.  
**Remediation:** fail closed in every deployed environment, provide explicit local-test override, and add deployment configuration validation.  
**Verification:** unauthenticated write returns 503/401 in every non-test deployment profile.  
**Confidence:** high.

### FIND-002 â€” â€œFailure probabilityâ€ is a calibrated-looking heuristic, not validated probability

**Subsystem:** Prediction/research; **Severity:** HIGH; **Priority:** P1; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1.  
**Source:** `ml/prediction.py:100-113`.  
**Observed:** fixed weights and logistic parameters yield a clipped 0.04â€“0.96 value with no calibration/training evidence.  
**Impact:** users/reviewers could interpret risk output as a measured probability.  
**Remediation:** label as prototype risk score until calibration against held-out labelled faults; persist calibration/evaluation evidence.  
**Confidence:** high.

### FIND-003 â€” Physical hardware data path is not implemented end-to-end

**Subsystem:** Firmware; **Severity:** HIGH; **Priority:** P1; **Status:** PARTIALLY_IMPLEMENTED; **Evidence:** E1/E7.  
**Source:** `firmware/esp32/config.h:83-89`, `firmware/esp32/sensors.cpp:26-172`.  
**Observed:** actual sensor GPIO definitions and several acquisition blocks are commented placeholders; readings are intentionally NOT_CONFIGURED.  
**Impact:** physical monitoring claims are unsupported.  
**Remediation:** wire/calibrate actual sensors, implement acquisition paths, record field validation.  
**Confidence:** high.

### FIND-004 â€” Alert/prediction deduplication has no database uniqueness guarantee

**Subsystem:** Data integrity; **Severity:** MEDIUM; **Priority:** P2; **Status:** IMPLEMENTED_UNVERIFIED; **Evidence:** E1/E8.  
**Source:** `services/health_engine.py:97-125,149-160`; migrations `001`, `005`, `007`.  
**Observed:** cooldown is query-then-insert without a unique constraint/transactional serialization.  
**Impact:** concurrent telemetry can create duplicate alerts or predictions.  
**Remediation:** add suitable idempotency key/unique constraint and handle conflicts.  
**Confidence:** medium.

### FIND-005 â€” Firmware does not persist telemetry offline or retry failed posts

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


---
SOURCE FILE: 01_EXECUTIVE_SUMMARY.md
---

# Executive summary

PredictIQ is a FastAPI/PostgreSQL + React condition-monitoring prototype. It has deterministic health rules, rule-based prototype risk output, feedback storage, and a guarded supervised-training route; it has not demonstrated calibrated predictive maintenance or physical-hardware validation. See `00_MASTER_AUDIT_REPORT.md`.


---
SOURCE FILE: 02_PROJECT_IDENTITY_AND_OBJECTIVES.md
---

# Identity

Tracked repository: PredictIQ publication, branch `main`, commit `3688d72c4dd016ca3381b0d96af8532e4c6ca34f`. Stack: Python/FastAPI/SQLAlchemy/Alembic/PostgreSQL, TypeScript/React/Vite, ESP32 Arduino/PlatformIO and Wokwi. Objectives in docs are not treated as implementation proof.


---
SOURCE FILE: 03_COMPLETE_REPOSITORY_INVENTORY.md
---

# Inventory

234 tracked files at snapshot. Top-level tracked allocation: backend 87, frontend 70, firmware 23, deploy 21, docs 18, ML 10, GitHub 2, root/config 3. Full machine-readable inventory is `repository_inventory.json`. Vendor/build trees present but excluded: `.venv`, `frontend/node_modules`, firmware `.pio`; they are not first-party source.


---
SOURCE FILE: 04_LINE_BY_LINE_SOURCE_AUDIT.md
---

# Source audit

Audit focus covered application entrypoints, ORM, migrations, all API route declarations, service/ML modules, firmware implementation, manifests and CI. `source_coverage.json` records scope exclusions. Long frontend component bodies and several test bodies remain PARTIALLY_INSPECTED; audit completion is therefore PARTIAL.


---
SOURCE FILE: 05_SYSTEM_ARCHITECTURE.md
---

# Architecture

Actual flow is firmware or SPA â†’ FastAPI routers â†’ SQLAlchemy/PostgreSQL; telemetry invokes health rules and may create alerts/prototype predictions; feedback supplies labelled cases for gated model training. Refer to master architecture diagram and `07_COMPLETE_DATA_FLOW.md`.


---
SOURCE FILE: 06_DEPENDENCY_AND_SYMBOL_MAP.md
---

# Dependencies and symbols

Main symbols: `app` (`backend/app/main.py`); `Settings`; SQLAlchemy models `Organization`, `Machine`, `Device`, `SensorReading`, `Prediction`, `Alert`, `FeedbackRecord`; `evaluate_reading`; `AIPredictionService`; `train_governed_model`. See `symbol_inventory.json` and `dependency_graph.json`.


---
SOURCE FILE: 07_COMPLETE_DATA_FLOW.md
---

# Data flow

`POST /api/sensor-data` validates telemetry, resolves device/machine tenant, persists reading, evaluates health, may persist alerts and a cooldown-limited prototype prediction, then commits. Feedback links prediction/alert/maintenance only within the same organization; eligible feedback can form ML labels. No offline firmware buffer exists.


---
SOURCE FILE: 08_HARDWARE_AND_FIRMWARE_AUDIT.md
---

# Firmware

Wokwi uses DS18B20 GPIO4; MPU6050 I2C GPIO8/9; ADC current GPIO1 mapped 0â€“4095 to 0â€“20 A; RPM GPIO18 with 1 pulse/revolution. It samples every 5 seconds, heartbeat 30 seconds. ESP32 physical config has commented pin placeholders and emits NOT_CONFIGURED without sensors. HTTP sends full valid readings only and drops failures; no queue/retry. E1.


---
SOURCE FILE: 09_BACKEND_AUDIT.md
---

# Backend

`main.py` registers routers under `/api`, CORS and lifespan without DDL. DB sessions are created only when a DB URL is configured. Multi-tenancy is enforced through membership/device context in router/service paths. Startup does not run migrations. See API and database reports.


---
SOURCE FILE: 10_COMPLETE_API_REFERENCE.md
---

# API reference

Routes include health/ready/stats, telemetry and historical readings, machines/devices/heartbeat, alerts, maintenance, predictions/model training, feedback, organizations, auth/operator, simulation, demo sessions and public demo. Declaration inventory is in `api_inventory.json`; route definitions are `backend/app/api/*.py`. Auth varies by route: Supabase membership, device key, operator cookie, or intentionally unauthenticated read-only public demo.


---
SOURCE FILE: 11_DATABASE_SCHEMA_AND_ERD.md
---

# Database and ERD

Tables: organizations, organization_memberships, machines, demo_sessions, devices, sensor_readings, maintenance_records, predictions, alerts, feedback_records, simulation_configs. PostgreSQL migration chain 001â€“010 is authoritative. Organization ownership exists on business records; migration 009 provides composite tenant FKs. See `database_schema.json`.


---
SOURCE FILE: 12_TELEMETRY_PIPELINE_AUDIT.md
---

# Telemetry pipeline

Payload fields: device_id, machine_id, temperature, vibration, current, rpm, timestamp, source. Boundaries are -50..300 C, 0..100 mm/s, 0..1000 A, 0..60000 RPM. Complete degraded readings trigger health/prediction; incomplete firmware samples are not posted. Concurrent dedupe is application query based, not DB-enforced.


---
SOURCE FILE: 13_HEALTH_ENGINE_MATHEMATICS.md
---

# Health mathematics

For temperature, vibration and current: ratio â‰¥1.0 = WARNING; â‰¥1.2 = CRITICAL. For RPM: abs(rpm-rated)/rated â‰¥0.10 = WARNING; â‰¥0.20 = CRITICAL. Overall state is maximum metric severity. Defaults: 75 C, 4.5 mm/s, 10 A, 1450 RPM. Rules are deterministic but thresholds are prototype assumptions, not experimentally substantiated in source.


---
SOURCE FILE: 14_PREDICTION_ENGINE_AUDIT.md
---

# Prediction engine

`score=.45*vibration_stress + .35*temperature_stress + .20*current_stress`; `p=sigmoid(3.5*(score-.7))`, clipped to 0.04..0.96 and rounded. It is labelled `physics-rule-v1` and `is_prototype=true`; it does not compute RUL. Component selection and recommendations are conditional heuristics. Do not present p as validated failure probability.


---
SOURCE FILE: 15_AI_ML_AND_EXPLAINABILITY_AUDIT.md
---

# AI/ML/XAI

Default explanations are normalized physics heuristic attributions, notwithstanding legacy `shap_value` naming. Genuine SHAP is attempted only when a supplied model and optional package exist. `ml/train.py` can train RandomForest only from sufficient real feedback labels and stores held-out metrics; no committed model proves it ran.


---
SOURCE FILE: 16_ALERT_AND_MAINTENANCE_AUDIT.md
---

# Alerts and maintenance

Health abnormality creates ACTIVE alert by type unless an unresolved matching alert was created in preceding five telemetry minutes. Alert acknowledgement/resolution and maintenance endpoints exist. Race-safe idempotency is not demonstrated.


---
SOURCE FILE: 17_FEEDBACK_AND_GROUND_TRUTH_AUDIT.md
---

# Feedback

Feedback is organization-scoped and validates linked prediction, alert and maintenance records are same-machine and same-organization. Demo-machine feedback is rejected to prevent training contamination. Ground truth exists only after technician entry; it is not independently validated.


---
SOURCE FILE: 18_FRONTEND_AUDIT.md
---

# Frontend

React/Vite SPA includes dashboard, live monitoring, machines, alerts, predictions, maintenance, feedback, settings, auth and demo components. It uses services/api, demo API and Supabase/session context. TypeScript type-check is configured as `npm run lint`; no evidence in this audit of a rendered browser workflow.


---
SOURCE FILE: 19_SECURITY_AUDIT.md
---

# Security

Strengths: production API key fail-closed, constant-time compare, HMAC HttpOnly operator cookie, JWT/JWKS-oriented Supabase path, tenant filters and restricted CORS defaults. Risks: development without DEVICE_API_KEY permits writes; public-demo rate limiting is process-local; credentials/config live in env and must be checked operationally. Never expose values.


---
SOURCE FILE: 20_DEVOPS_AND_DEPLOYMENT_AUDIT.md
---

# Deployment

Docker Compose, Dockerfiles, nginx template and a gateway are present. CI installs backend requirements then pytest, and frontend dependencies then TypeScript lint. Alembic migration is explicit rather than startup DDL. No deployment was executed.
