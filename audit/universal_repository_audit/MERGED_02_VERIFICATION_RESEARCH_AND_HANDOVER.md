# Consolidated PredictIQ audit artifact

This file mechanically combines the source files listed below. Each source begins with a SOURCE FILE: marker.


---
SOURCE FILE: 21_TEST_INVENTORY_AND_RESULTS.md
---

# Tests

24 backend test modules and gateway tests were discovered. The declared CI command is `python -m pytest backend/tests -q -p no:cacheprovider`; Postgres migration suites skip without `MIGRATION_TEST_DATABASE_URL`.

E3 result: `backend/tests/test_health_engine.py` was executed with cache disabled and isolated temporary artifacts: **11 passed**, **0 failed**, 1 dependency deprecation warning, 5.05 seconds. This verifies only health-engine test coverage, not a database, frontend, firmware or end-to-end workflow.


---
SOURCE FILE: 22_STATIC_ANALYSIS_RESULTS.md
---

# Static analysis

Static route, model, migration, firmware and symbol inspection completed. `frontend/package.json` provides `npm run lint` (`tsc --noEmit`), but it was not rerun in this audit. No dependency installation occurred.


---
SOURCE FILE: 23_RUNTIME_VERIFICATION.md
---

# Runtime verification

No runtime workflow is VERIFIED_RUNTIME. E3 test evidence exists for `backend/tests/test_health_engine.py`: 11 tests passed locally. No external service, configured database, physical board or browser workflow was exercised.


---
SOURCE FILE: 24_END_TO_END_VERIFICATION.md
---

# End-to-end verification

NOT VERIFIED. Required evidence: configured PostgreSQL schema, authenticated tenant/device, firmware or simulator, API response persistence and SPA rendering. Physical and external-service testing require controlled credentials/hardware approval.


---
SOURCE FILE: 25_PERFORMANCE_AND_RELIABILITY.md
---

# Performance and reliability

No measurements were made. Likely constraints from E1: synchronous request-time health/prediction work, per-reading writes, unbounded list/query paths in some routes, process-local rate limiting, frontend polling, and no firmware offline buffering. These are assessments, not benchmarks.


---
SOURCE FILE: 26_DEFECTS_AND_TECHNICAL_DEBT.md
---

# Defects and technical debt

FIND-001 through FIND-005 are defined in `00_MASTER_AUDIT_REPORT.md`: unsafe development deployment posture, uncalibrated probability semantics, unfinished physical firmware, race-prone dedupe and dropped offline telemetry.


---
SOURCE FILE: 27_RESEARCH_AND_SCIENTIFIC_VALIDITY.md
---

# Research validity

The repository supports a prototype condition-monitoring demonstration, not claims of predictive accuracy, RUL accuracy, industrial certification or validated ML. Thresholds/calibrations need machine-specific engineering evidence; Wokwi conversion is explicitly simulation-only. Metrics require labelled outcomes and held-out evaluation.


---
SOURCE FILE: 28_ADAPTIVE_INTELLIGENCE_READINESS.md
---

# Adaptive readiness

Useful foundations exist: tenant-scoped prediction, alert, maintenance and feedback links; feedback correctness/outcome fields; eligibility gates in `ml/train.py`. Missing proof: adequate labelled data, provenance review, sustained model registry, calibration and production inference integration evidence.


---
SOURCE FILE: 29_CBR_AND_ML_IMPLEMENTATION_PLAN.md
---

# CBR/ML plan

Phase 1: verify feedback-to-telemetry linkage and immutable label provenance. Phase 2: define asset-normalized feature vector and eligibility. Phase 3: add versioned case retrieval/distance/unknown rejection. Phase 4: compare prototype baseline to held-out classifier. Proposed paths must be designed after schema review; no nonexistent current path is asserted.


---
SOURCE FILE: 30_DRDO_REVIEW_READINESS.md
---

# Independent review readiness

Architecture 6/10; software engineering 6/10; data/tenancy 6/10; embedded physical readiness 2/10; AI depth 3/10; explainability 4/10; research validation 2/10; deployment readiness 4/10. These are informal source-based scores, not DRDO scores. Strongest defensible demo is simulated/manual telemetry through deterministic health/alert/prototype flow.


---
SOURCE FILE: 31_DEFENSIBLE_CLAIMS_MATRIX.md
---

# Claims matrix

| Claim | Status | Presentation wording |
|---|---|---|
| Real-time monitoring | IMPLEMENTED_UNVERIFIED | â€œSupports near-real-time telemetry ingestion in source.â€ |
| Predictive maintenance | PARTIAL | â€œPrototype risk-assisted maintenance workflow.â€ |
| ML | PARTIAL | â€œGoverned training code exists; no trained-model evidence.â€ |
| Explainable AI | PARTIAL | â€œRule-derived attributions; SHAP only if model/package exist.â€ |
| RUL/accuracy | NOT IMPLEMENTED/UNVERIFIED | Do not claim. |
| Physical integration | PARTIAL | â€œWokwi and ESP32 scaffold; physical validation pending.â€ |


---
SOURCE FILE: 32_DEMONSTRATION_PLAYBOOK.md
---

# Demonstration playbook

Use a disposable PostgreSQL database, apply Alembic manually, configure allowed CORS/auth and create organization/device/machine. Submit a valid complete abnormal telemetry payload, observe persisted sensor row, health state, alert and prototype prediction; then add same-tenant feedback. Do not present this as ML accuracy or physical validation. Recovery: use isolated demo data/session, not production records.


---
SOURCE FILE: 33_TECHNICAL_VIVA_QUESTIONS.md
---

# Viva prompts

1. What makes the health status deterministic? Maximum threshold severity. 2. Is the default risk output trained? No; physics-rule prototype. 3. What triggers prototype prediction? Complete WARNING/CRITICAL reading. 4. What is feedback for? Technician-provided ground truth and eventual gated training. 5. Is physical sensing validated? No; ESP32 pins/acquisition are placeholders. 6. How is tenant isolation modeled? organization IDs plus database constraints and scoped queries. 7. Does startup mutate schema? No. 8. Does firmware queue outages? No. 9. Does SHAP always run? No. 10. Does the system estimate RUL? No. See master report for detailed source-backed answers.


---
SOURCE FILE: 34_PRIORITIZED_DEVELOPMENT_ROADMAP.md
---

# Roadmap

P0: establish disposable integration environment and evidence. P1: enforce fail-closed deployment auth; calibrate/rename probability semantics; complete physical sensor wiring/calibration. P2: DB-backed ingest idempotency and firmware queue; bound high-volume queries. P3: CBR and governed ML evaluation after ground truth volume is adequate.


---
SOURCE FILE: 35_COMPLETE_AI_KNOWLEDGE_TRANSFER.md
---

# AI handover

PredictIQ ingests machine telemetry, persists tenant-scoped records, evaluates four rule channels, produces alerts and a clearly labelled prototype risk prediction, and records technician feedback. Its primary limitation is validation: it has no demonstrated model accuracy, RUL capability or physical-hardware evidence. Details and formulae are in reports 00, 08, 11â€“17.


---
SOURCE FILE: 36_UNIVERSAL_PROJECT_CONTEXT.txt
---

PredictIQ is a Python FastAPI backend, PostgreSQL/Alembic schema, React/Vite frontend and ESP32/Wokwi firmware repository for machine condition monitoring. FastAPI is in backend/app/main.py and mounts API routers at /api. Database models cover organizations, memberships, machines, demo sessions, devices, sensor readings, maintenance, predictions, alerts, feedback and simulation config. A user request is tenant-scoped through Supabase membership; device ingestion uses device identity/API key. Telemetry has temperature, vibration, current, RPM, timestamp and source. Health defaults: max temperature 75 C, max vibration 4.5 mm/s, rated current 10 A, rated RPM 1450. Ratios >=1.0 warn and >=1.2 are critical; RPM deviation >=10% warns and >=20% is critical. Overall state is max severity. Warnings and criticals create cooldown-limited alerts and complete readings create prototype predictions. Prediction score weights vibration .45, temperature .35, current .20 and uses a logistic transform; it is labelled physics-rule-v1/is_prototype and is not trained probability or RUL. Feedback links technician facts to records within same tenant and feeds a gated RandomForest route if sufficient real labels exist. Wokwi has simulated sensors; physical ESP32 sensor pins are placeholders. No physical/runtime validation or ML accuracy evidence was obtained. Main risks: permissive development key absence, non-transactional dedupe, offline telemetry loss and unvalidated scientific thresholds.


---
SOURCE FILE: 37_MACHINE_READABLE_PROJECT_MANIFEST.json
---

{"audit":{"timestamp":"2026-11-26","status":"PARTIAL","snapshot":"3688d72c4dd016ca3381b0d96af8532e4c6ca34f"},"repository":{"branch":"main","tracked_files":234},"stack":{"backend":["FastAPI","SQLAlchemy","Alembic","PostgreSQL"],"frontend":["React","Vite","TypeScript"],"firmware":["ESP32","PlatformIO","Wokwi"]},"algorithms":{"health":"deterministic threshold maximum","prediction":"physics-rule-v1 prototype","rul":null,"trained_model":"no committed artifact found"},"limitations":["No runtime evidence","No physical validation","No calibrated probability evidence"]}


---
SOURCE FILE: 38_AUDIT_COVERAGE_AND_EXCLUSIONS.md
---

# Coverage

Tracked files: 234. First-party source declaration/symbol coverage is broad but not a complete per-line ledger; status PARTIAL. Excluded from manual review: `.git`, virtual environment, node modules, PlatformIO dependencies, cache/bytecode, generated diagnostics. Their manifests/interfaces were considered where relevant. No secrecy-sensitive environment values were recorded.


---
SOURCE FILE: 39_UNRESOLVED_QUESTIONS_AND_BLOCKERS.md
---

# Blockers

Need a disposable PostgreSQL database for migration/transaction tests; a hardware rig for sensor verification; controlled Supabase/Gemini access for external flows; and captured CI output/browser test runs. Need engineering evidence for thresholds, calibration and machine-specific baselines.


---
SOURCE FILE: 40_FINAL_AUDIT_VERDICT.md
---

# Verdict

**PARTIAL.** The audit generated a repository-grounded static reconstruction and accounted for tracked repository categories, but cannot claim full line-by-line completion, test pass counts, end-to-end execution, physical hardware proof, or production deployment verification. Application source was not modified; only this audit directory was added. No Git commit/push was performed.
