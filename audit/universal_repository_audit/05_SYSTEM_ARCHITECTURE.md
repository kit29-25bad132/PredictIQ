# Architecture

Actual flow is firmware or SPA → FastAPI routers → SQLAlchemy/PostgreSQL; telemetry invokes health rules and may create alerts/prototype predictions; feedback supplies labelled cases for gated model training. Refer to master architecture diagram and `07_COMPLETE_DATA_FLOW.md`.
