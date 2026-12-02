# Backend

`main.py` registers routers under `/api`, CORS and lifespan without DDL. DB sessions are created only when a DB URL is configured. Multi-tenancy is enforced through membership/device context in router/service paths. Startup does not run migrations. See API and database reports.
