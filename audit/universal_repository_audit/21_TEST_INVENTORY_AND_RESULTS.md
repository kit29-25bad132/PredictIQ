# Tests

24 backend test modules and gateway tests were discovered. The declared CI command is `python -m pytest backend/tests -q -p no:cacheprovider`; Postgres migration suites skip without `MIGRATION_TEST_DATABASE_URL`.

E3 result: `backend/tests/test_health_engine.py` was executed with cache disabled and isolated temporary artifacts: **11 passed**, **0 failed**, 1 dependency deprecation warning, 5.05 seconds. This verifies only health-engine test coverage, not a database, frontend, firmware or end-to-end workflow.
