# MEYPPORUL production deployment readiness

Status: review-only; no cloud resource, artifact upload, migration, deployment or
credential change was performed.

## Recommended model loading

Keep the trusted December artifact outside the container image. Store it in a
private Supabase Storage bucket (or an equivalent private object store), fetch it
at release/startup using a short-lived server-side credential, verify the fixed
SHA-256 before deserialisation, and cache it read-only. A failed download,
checksum mismatch or scikit-learn version mismatch must keep research endpoints
unavailable rather than falling back to another model. Do not expose the bucket
credential or artifact URL to Vercel/browser code. A Render secret such as
`MEYPPORUL_MODEL_URI`, a server-only storage credential and
`MEYPPORUL_MODEL_SHA256` would be required. The current local launcher remains
the reproducible development path.

Supabase Storage is suitable only if the bucket is private, access is made from
the backend, object versioning/retention is enabled where available, and the
release records the artifact digest and provenance. The existing database is not
an appropriate place for a 2 MB binary unless a deliberate large-object policy
is approved.

## PostgreSQL investigation persistence (draft for review)

The current JSONL store is intentionally preserved for local/offline mode and is
not durable on Render. A future migration should add an
`meypporul_investigations` table with:

- UUID primary key and unique `(organization_id, request_id)`;
- `organization_id` foreign key to `organizations` with restrictive delete;
- `owner_user_id` UUID, `scenario_id`, schema version, model digest/version;
- JSONB initial assessment, verification, reassessment and engineer review;
- explicit `data_source = 'SYNTHETIC_RESEARCH'` and `physical_diagnosis_confirmed = false`;
- created/reviewed timestamps and a request fingerprint;
- indexes on `(organization_id, created_at)` and `(organization_id, owner_user_id)`.

All reads and writes must require the existing authenticated organization context;
the owner check must remain in the query predicate. The migration must be
reviewed and applied explicitly with `deploy/migrate.sh`; it has not been
generated or executed here because schema changes require approval.

## Render/Vercel requirements

Render backend: `DATABASE_URL`, Supabase JWT issuer/JWKS settings, device write
gate, restricted `CORS_ORIGINS`, model URI/digest/storage credential after the
artifact decision, and the pinned Python dependency set. Vercel: public
`VITE_SUPABASE_URL`/publishable key and server-only `BACKEND_ORIGIN`; no database,
service-role or model-storage secret belongs in the frontend.

The current backend image has a broad `scikit-learn>=1.4` range, while the trusted
artifact requires 1.8.0. Production should pin the research runtime to 1.8.0 in
the deployment dependency definition before enabling the research endpoint.

## Rollback and demonstrations

Rollback means restoring the prior Render image and environment values, then
leaving the research endpoint disabled if the artifact fails verification. Do not
run migrations during rollback. Local connected mode uses
`scripts/start-local-connected.ps1`; offline mode uses
`scripts/start-offline-research.ps1` or the supplied loopback `local_demo.py`.
The offline browser demonstrator was verified on loopback with no external API
requests.
