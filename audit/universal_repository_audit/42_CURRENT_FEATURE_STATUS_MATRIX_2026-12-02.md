# Current feature and claim matrix — 2026-12-02

This matrix supersedes status interpretation for the historical November 26 matrices while preserving them as snapshot evidence.

| Claim | Current status | Safe wording |
|---|---|---|
| Live Wokwi-to-cloud telemetry path | RUNTIME-VERIFIED (historical bounded run) | “A Wokwi simulator sent authenticated telemetry through the VS Code bundled private gateway and local transport gateway; heartbeat returned 200 and telemetry returned 201.” |
| Real-time monitoring | IMPLEMENTED; partially runtime verified | “Supports near-real-time simulated telemetry ingestion.” |
| Dashboard persistence/display | IMPLEMENTED_UNVERIFIED in this audit | “The backend persistence path is implemented; independent dashboard verification remains outstanding.” |
| Deterministic health evaluation | IMPLEMENTED | “Uses threshold-based, maximum-severity health rules.” |
| Alerting and maintenance workflow | IMPLEMENTED_UNVERIFIED | “Provides alert lifecycle and maintenance APIs/UI; concurrency behavior requires further evidence.” |
| Predictive maintenance | PROTOTYPE | “Provides deterministic prototype risk assistance, not validated failure prediction.” |
| Machine learning | PARTIAL | “Governed training code exists; no committed trained model or measured accuracy evidence.” |
| Explainability | PARTIAL | “Displays rule-derived attribution; SHAP is conditional on a compatible supplied model/package.” |
| RUL / failure time | NOT IMPLEMENTED | “No validated RUL is produced.” |
| Physical IoT monitoring | PARTIAL | “Wokwi simulation is operational; physical ESP32 sensing is pending wiring and calibration.” |
| Offline-first telemetry | NOT IMPLEMENTED | “No durable firmware queue/retry is implemented.” |
| Voice, MEYPPORUL, MEGDA, CEA, AER, CBR, passport subsystems | NOT IMPLEMENTED | “These are not current repository features.” |
| Production hardening | PARTIAL | “Core auth/configuration controls exist; deployment-scale resilience and security validation remain outstanding.” |
