# MEYPPORUL Milestone 1 current implementation status — 2026-12-02

## New verified research-adapter evidence

The integrated adapter was independently timed with the approved system Python:
NumPy import 0.24s, SciPy 0.048s, scikit-learn 1.8.0 import 2.582s, full model
SHA-256 calculation 0.006s, and trusted joblib deserialization 0.355s. The
five integrated scenarios completed in 0.341s after load and produced the same
assessments as the standalone reference: Neither abnormal, Measurement only,
Machine only, Both abnormal, Unresolved/abstain.

The adapter verifies the complete approved artifact checksum before first load,
checks the exact scikit-learn version, caches only the verified bundle, and
returns explicit configuration/validation errors. The optional artifact path is
provided by `MEYPPORUL_MODEL_PATH`; no user-specific path is in source. Missing
model configuration leaves existing PredictIQ startup and monitoring unaffected.

## Implemented now

- Five repository-integrated synthetic scenarios produced from the trusted
  December-1 generator logic, with ground truth excluded from model input.
- Research inference endpoint with model probabilities, class mapping,
  confidence/envelope/conformal assurance and abstention.
- Structured measurement-integrity indicators, dual-health H0–H3/unknown,
  CEA evidence, assurance state, AER recommendation, and provenance-required
  verification submission.
- Opt-in JSONL investigation storage through `MEYPPORUL_RESEARCH_STORE`; no
  configured path produces an explicit non-durable-storage error. This is local
  research persistence, not a production database schema change.
- Authenticated MEYPPORUL Lab workspace with scenario selection, actual output,
  signal-backed synthetic input, ground-truth reveal, and the separate,
  labelled Same Alarm comparison.

## Explicit limitations and incomplete acceptance criteria

- The browser does not yet expose full interactive verification submission or
  local investigation save controls; backend endpoints are available.
- The research model remains synthetic normalized-data only. It must not be
  presented as validation for Wokwi/ESP32 physical-unit telemetry.
- JSONL persistence has no database audit trail or multi-user concurrency
  semantics. A future Passport needs an additive reviewed schema/migration.
- No browser screenshot, authenticated API-session test, Render/Vercel deploy,
  disconnected-network test, database migration, or physical validation was
  performed.
- Full backend pytest and frontend production build remain blocked by the
  documented local Application Control/dependency environment.

## Commands actually executed

| Command | Result |
|---|---|
| trusted package `local_demo.py --self-test` | PASS, 5 expected cases |
| bounded import/checksum/joblib timing probe | PASS |
| five integrated `research_scenario` + `research_infer` cases | PASS |
| `npm run lint` | PASS |
| `npm run test:proxy` | PASS, 13/13 |
| direct rule/verification smoke | PASS |

## Portable local/offline run

Set `MEYPPORUL_MODEL_PATH` to the approved model artifact and run the backend
with the declared dependencies. For optional local JSONL records, set
`MEYPPORUL_RESEARCH_STORE` to a writable `.jsonl` path outside production data.
The supplied standalone research package remains the validated minimum offline
demonstrator: it binds only to `127.0.0.1`, loads local assets/model, and uses
no external AI API at runtime. A manual offline check is: install dependencies
while connected, disconnect network, run `python local_demo.py --self-test`,
then `python local_demo.py`, and exercise all five cases at localhost.
