# PredictIQ–MEYPPORUL Phase 0 baseline — 2026-12-02

## Baseline

- Branch: `main`
- Starting/current commit: `477e15eb1855191e4088955adb05542f95846043`
- Working tree: clean. The prior audit material is now committed in `477e15e`.
- The audited `738288a` baseline remains an ancestor; later commit `477e15e`
  adds the audit documentation and is the correct implementation baseline.

## Repository and audit reconciliation

The complete existing audit folder, including current-state files 41–43, was
reviewed. The current working demo route remains:

```text
Wokwi ESP32-S3 -> VS Code bundled private network -> local gateway :9000
-> Render backend -> Supabase PostgreSQL
```

The external Wokwi gateway/port 9011 is not required by the selected workflow.
Existing deterministic monitoring, multi-tenant backend, frontend, gateway,
alerts, maintenance, feedback and prototype prediction paths are preserved.

## Phase 0 execution evidence

| Activity | Result | Interpretation |
|---|---|---|
| Search Downloads, Desktop and Documents for `Dec01_Conclave_Sprint.zip` | NOT FOUND | No research package was located in the likely local locations; no integration may claim use of a trained research model. |
| `py -0p` | CPython 3.12.15 available | CI-aligned interpreter exists at the local uv-managed path. |
| CPython 3.12 import of `jwt` | BLOCKED by missing dependency | Base interpreter has no PyJWT, matching the earlier collection blocker. |
| Existing repository `.venv\\Scripts\\python.exe` | BLOCKED | Windows Application Control blocked its launch. No bypass attempted. |
| Declared requirements to disposable Python 3.12 target | PARTIAL | Installation was attempted outside the repository, but the resulting pytest directory was inaccessible/blocked and pytest could not execute. |
| `frontend/node_modules/@esbuild/win32-x64/esbuild.exe` signature | NotSigned | Windows blocks its execution; this explains the recorded frontend build `EPERM`. No policy/security modification was attempted. |
| Existing frontend lint/proxy test evidence | PASS (prior current audit) | `npm run lint` and `npm run test:proxy` 13/13 passed. |

## Implementation dependencies and decision

Phase 1/2 deterministic integrity and dual-health work can be designed against
the existing telemetry contract. Phase 3, the P0 signature scenarios, model
provenance, calibrated inference, and research comparison must remain blocked
until the referenced research package is supplied or its extracted trusted
location is provided. The master implementation instructions prohibit treating
arbitrary Wokwi physical-unit telemetry as research-model input and prohibit
fabricating model outputs; this block is therefore intentional scientific
control, not a substitution with heuristic claims.

## Checklist

| Phase | Priority | Status | Dependency / next action |
|---|---|---|---|
| 0 — baseline stabilisation | P0 | COMPLETE WITH ENVIRONMENT BLOCKERS RECORDED | Use an administrator-approved runtime/test execution environment to run full backend/build commands. |
| 1 — Measurement Integrity Engine | P0 | READY FOR DESIGN/IMPLEMENTATION | Existing telemetry schema and safe unit tests. |
| 2 — Dual Health Intelligence | P0 | READY AFTER PHASE 1 | Integrity result plus existing deterministic health rules. |
| 3 — research model integration | P0 | BLOCKED | Provide `Dec01_Conclave_Sprint.zip` or its extracted path and provenance/checksum information. |
| 4–6 — CEA, assurance, AER | P0 | PARTIALLY BLOCKED | Can support deterministic evidence; research-model integration stays blocked. |
| 7 — workspace | P0 | READY AFTER stable API contract | Existing frontend navigation/design system. |
| 8 — signature research demonstration | P0 | BLOCKED | Model-compatible scenario inputs and verified research inference. |

No source, deployment, database, firmware or environment configuration was
changed during Phase 0. No credentials were read or recorded.
