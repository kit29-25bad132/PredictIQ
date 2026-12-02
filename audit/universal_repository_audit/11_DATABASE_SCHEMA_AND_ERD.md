# Database and ERD

Tables: organizations, organization_memberships, machines, demo_sessions, devices, sensor_readings, maintenance_records, predictions, alerts, feedback_records, simulation_configs. PostgreSQL migration chain 001–010 is authoritative. Organization ownership exists on business records; migration 009 provides composite tenant FKs. See `database_schema.json`.
