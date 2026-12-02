# Consolidated PredictIQ audit artifact

This file mechanically combines the source files listed below. Each source begins with a SOURCE FILE: marker.


---
SOURCE FILE: repository_inventory.json
---

{"snapshot":"3688d72c4dd016ca3381b0d96af8532e4c6ca34f","tracked_total":234,"groups":{"backend":87,"frontend":70,"firmware":23,"deploy":21,"docs":18,"ml":10,"github":2,"root":3},"excluded_trees":[".venv","frontend/node_modules","firmware/**/.pio",".git"]}


---
SOURCE FILE: source_coverage.json
---

{"status":"partial","scope":"tracked first-party source and configuration","excluded":["dependency/vendor/generated/cache trees"],"limitations":["complete per-line ledger not produced","some frontend/test bodies only partially reviewed"]}


---
SOURCE FILE: symbol_inventory.json
---

{"entrypoints":["backend.app.main:app","frontend/src/main.tsx","firmware/esp32/predict_iq_esp32.ino","firmware/wokwi/src/main.cpp"],"core_symbols":["Settings","Organization","Machine","Device","SensorReading","Prediction","Alert","FeedbackRecord","evaluate_reading","AIPredictionService","train_governed_model"]}


---
SOURCE FILE: dependency_graph.json
---

{"edges":[["firmware","FastAPI /api"],["frontend","FastAPI /api"],["FastAPI","SQLAlchemy"],["SQLAlchemy","PostgreSQL"],["sensor ingest","health_engine"],["health_engine","alerts"],["health_engine","prediction_service"],["feedback","ml.train"]]}


---
SOURCE FILE: api_inventory.json
---

{"base_prefix":"/api","route_modules":["alerts","assistant","auth","demo_sessions","feedback","health","machines","maintenance","operator","organizations","predictions","public_demo","sensors","simulation","user"],"note":"Route decorator inventory in 10_COMPLETE_API_REFERENCE.md; full parameter-level reference remains partial."}


---
SOURCE FILE: database_schema.json
---

{"engine":"PostgreSQL","orm":"SQLAlchemy","migration_revisions":["001","002","003","004","005","006","007","008","009","010"],"tables":["organizations","organization_memberships","machines","demo_sessions","devices","sensor_readings","maintenance_records","predictions","alerts","feedback_records","simulation_configs"]}


---
SOURCE FILE: feature_status_matrix.json
---

{"telemetry_ingestion":"IMPLEMENTED_UNVERIFIED","tenant_isolation":"IMPLEMENTED_UNVERIFIED","health_rules":"IMPLEMENTED_UNVERIFIED","prototype_prediction":"IMPLEMENTED_UNVERIFIED","feedback":"IMPLEMENTED_UNVERIFIED","governed_ml_training":"IMPLEMENTED_UNVERIFIED","physical_sensors":"PARTIALLY_IMPLEMENTED","rul":"NOT_IMPLEMENTED","end_to_end":"BLOCKED"}


---
SOURCE FILE: findings.json
---

[{"id":"FIND-001","severity":"HIGH","title":"Development missing device key permits writes"},{"id":"FIND-002","severity":"HIGH","title":"Prototype risk is not calibrated probability"},{"id":"FIND-003","severity":"HIGH","title":"Physical sensor path unfinished"},{"id":"FIND-004","severity":"MEDIUM","title":"Cooldown dedupe is race-prone"},{"id":"FIND-005","severity":"MEDIUM","title":"Firmware lacks offline buffer"}]


---
SOURCE FILE: test_results.json
---

{"status":"partial","discovered_backend_modules":24,"executed":[{"target":"backend/tests/test_health_engine.py","passed":11,"failed":0,"warnings":1,"seconds":5.05}],"postgres_migration_tests":"not_run_without_disposable_url","pass":11,"fail":0,"skipped":null}


---
SOURCE FILE: runtime_results.json
---

{"verified_workflows":0,"blocked":["PostgreSQL","hardware","Supabase/Gemini","browser E2E"],"external_requests":false}


---
SOURCE FILE: audit_progress.json
---

{"status":"partial_complete","completed":["repository discovery","core backend static review","API route declaration inventory","health/prediction review","firmware review","report generation"],"remaining":["full per-line ledger","captured tests","Postgres migration test","runtime E2E","physical validation"]}


---
SOURCE FILE: audit_commands.log
---

2026-11-26 read-only discovery: git status, branch, commit, tracked-file inventory
2026-11-26 static inspection: API decorators, models, migrations, health/prediction, firmware, CI manifests
2026-11-26 attempted safe pytest with isolated temporary base; output not conclusively captured
2026-11-26 E3: backend/tests/test_health_engine.py - 11 passed, 1 warning, 5.05 s
