# API reference

Routes include health/ready/stats, telemetry and historical readings, machines/devices/heartbeat, alerts, maintenance, predictions/model training, feedback, organizations, auth/operator, simulation, demo sessions and public demo. Declaration inventory is in `api_inventory.json`; route definitions are `backend/app/api/*.py`. Auth varies by route: Supabase membership, device key, operator cookie, or intentionally unauthenticated read-only public demo.
