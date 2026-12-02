# MEYPPORUL research verification and core implementation slice — 2026-12-02

## Trusted research package verification

- ZIP path supplied by the user was present and SHA-256 matched the expected
  `792f5db2895db6b976557a922c855b9567ca4944d71f802438291b87474aa9a4`.
- Extracted package was present outside this repository. The trusted supplied
  model artifact SHA-256 is
  `263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b`.
- Before deserialization, source methodology, requirements, results, run logs,
  self-test expectation, external protocol and local demonstrator source were
  inspected. The package requires scikit-learn 1.8.0; installed system Python
  3.14 provided that exact version.
- `local_demo.py --self-test` passed all five supplied scenarios exactly:
  four selected joint labels were assessed as their displayed labels and the
  shifted-context case abstained with a combined-reference recommendation.

## Scientific evidence boundaries

The research model is an Evidence Random Forest trained on normalized synthetic
sequences from one generator family (seed 20261201). It uses healthy-context
ridge residuals, temporal features, temperature-scaled probabilities,
development-set confidence threshold, training-envelope gate and singleton
conformal set. Labels are: neither, measurement only, machine only and both.

The supplied results support the stated descriptive familiar-domain comparison
at exactly 80% selected coverage: raw RF 10.4375% accepted error (167/1600)
and Evidence RF 6.75% (108/1600), a 35.33% relative reduction. This is not a
deployable cutoff and not real machinery validation. Shifted conditions sharply
reduce accepted coverage for the Evidence RF (44.05% with its fitted gate).
All experiments share a synthetic generator family. AER uses assumed likelihoods
and costs. UCI external-data work is a protocol only; no external archive or
result was supplied.

## Implemented core slice

New, additive authenticated endpoint: `POST /api/meypporul/assess`.

It accepts explicitly supplied observation series and returns traceable:

- measurement-integrity indicators (missing/invalid/out-of-bounds, stale,
  sampling, spike/noise/drift candidates);
- distinct machine and measurement rule states;
- H0/H1/H2/H3 plus explicit insufficient-evidence abstention;
- structured CEA support/missing evidence;
- assurance reason/status and an AER-style human verification recommendation.

The implementation intentionally does **not** call the synthetic model for live
physical-unit telemetry. It therefore makes no invalid claim of research-model
applicability. Frozen stable values alone are retained as a candidate rather
than automatically marked as a measurement fault.

An optional `POST /api/meypporul/research-infer` adapter was also added. It
requires `MEYPPORUL_MODEL_PATH`, verifies the exact approved artifact checksum
before deserializing, enforces the 48-by-4 normalized sequence plus normalized
load/speed schema, verifies scikit-learn compatibility, and returns the model's
actual calibrated probabilities with envelope/confidence/conformal assurance.
It is unavailable by default and cannot accept live physical-unit telemetry.
Its final local adapter smoke command exceeded the tool-host response timeout;
that adapter is therefore not marked runtime-verified here.

The authenticated frontend includes a MEYPPORUL Lab navigation entry and an
initial workspace that renders the genuine endpoint response, its limitations,
dual-health output and verification recommendation. It is a minimum safe UI
slice, not yet the full five-scenario research laboratory or a persisted
passport/verification workflow.

## Verification

| Command | Result |
|---|---|
| `Python314 local_demo.py --self-test` in supplied research package | PASS, 5/5 expected output lines matched |
| `npm run lint` in `frontend` | PASS (`tsc --noEmit`) |
| direct Python service smoke (normal, missing, combined abnormality) | PASS |
| full backend pytest / frontend production build | STILL BLOCKED by documented environment/Application Control conditions |

## Phase status after this slice

| Phase | Status |
|---|---|
| 1 Measurement Integrity | PARTIALLY IMPLEMENTED AND SMOKE-VERIFIED |
| 2 Dual Health | PARTIALLY IMPLEMENTED AND SMOKE-VERIFIED |
| 3 Research model integration | STANDALONE RESEARCH PROTOTYPE VERIFIED; live integration intentionally blocked by incompatible physical-unit schema |
| 4 CEA | PARTIALLY IMPLEMENTED (structured rules) |
| 5 Diagnostic Assurance | PARTIALLY IMPLEMENTED (explicit acceptance/abstention states) |
| 6 AER | PARTIALLY IMPLEMENTED (traceable recommendation only) |
| 7 Workspace | PARTIALLY IMPLEMENTED (authenticated minimum UI) |
| 8 Signature research demo | STANDALONE PACKAGE VERIFIED; repository-integrated five-case lab remains pending |

No production configuration, schema, cloud resource, firmware or Wokwi/gateway
configuration was changed. No credentials were recorded.
