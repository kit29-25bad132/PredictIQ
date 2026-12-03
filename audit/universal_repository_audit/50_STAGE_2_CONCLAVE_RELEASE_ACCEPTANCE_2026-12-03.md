# PredictIQ–MEYPPORUL Stage 2 Conclave Release Acceptance

Date: 2026-12-03

## Baseline

- HEAD: `80cef8d` (`research(meypporul): complete compact model evaluation and advanced research refinement`).
- The working tree contained the previously prepared compact research evidence and one new application change described below; no cloud deployment, credential, database schema, firmware or production model change was made.
- Existing architecture remains split between live deterministic PredictIQ monitoring and authenticated synthetic MEYPPORUL research inference.

## Completed capabilities

- Authenticated MEYPPORUL Lab with five fixed scenarios: H0, H1, H2, H3 and unsupported/out-of-applicability.
- Model inference, applicability/confidence, evidence arbitration, verification/reassessment, human review and owner/organisation-scoped JSONL persistence.
- Existing “Same Alarm. Different Possible Causes.” interaction retained.
- Added a concise expandable research evidence workspace to `frontend/src/pages/MeypporulPage.tsx`. It reports saved compact-model and external hydraulic results separately from live inference and labels confidence-only, semi-synthetic and non-physical claims.
- Compact model remains research-only; the production model is unchanged.

## Verification results

- Frontend TypeScript lint: PASS.
- Authentication suite: 114/114 PASS.
- Authentication persistence suite: PASS (8 assertions).
- Vercel proxy suite: 13/13 PASS.
- Frontend production build: BLOCKED in this Windows sandbox by `spawn EPERM` from Vite/esbuild process creation; no source error was reported.
- Backend tests: 363 passed, 16 skipped, 9 setup errors. The errors are Windows permission failures creating pytest temporary/cache directories (`WinError 5`) rather than assertion failures; an unscoped collection also encountered protected pytest-cache directories. Re-run from an administrator-approved clean temporary directory.
- Compact reproduction: PASS, selected 30-tree candidate using development-only selection; supplied classification rows matched exactly. Local Windows timings and serialisation size are hardware-specific.

## Research evidence shown in the application

- Compact familiar test: 86.35% accuracy, 79.65% confidence-gate coverage.
- Compact shifted test: 81.65% accuracy, 49.60% confidence-gate coverage.
- Local 30-tree artefact: 513,615 bytes; median 2.42 ms; p95 3.11 ms; 75.19% size reduction versus local 120-tree serialisation.
- External hydraulic evaluation: temporal RF was the strongest tested baseline at matched coverage; full-RF assurance accepted 261/336 with 3.07% accepted error. The 69.7% figure is a within-full-RF selective comparison, not classifier superiority. The 80% coverage target was not achieved.

## Startup commands

Connected local mode:

```powershell
Set-Location C:\Users\kit29\Desktop\Predict_IQ\PredictIQ
.\scripts\start-local-connected.ps1
```

Frontend (separate terminal):

```powershell
Set-Location C:\Users\kit29\Desktop\Predict_IQ\PredictIQ\frontend
npm run dev
```

Offline research mode:

```powershell
Set-Location C:\Users\kit29\Desktop\Predict_IQ\PredictIQ
.\scripts\start-offline-research.ps1
```

MEYPPORUL local server (requires the trusted external model path):

```powershell
Set-Location C:\Users\kit29\Desktop\Predict_IQ\PredictIQ
.\scripts\start-meypporul-local.ps1
```

## Two-minute walkthrough

1. Start connected backend and frontend; sign in with the configured Supabase provider.
2. Open MEYPPORUL Lab and run each of the five scenario options without changing fixtures.
3. Review probabilities, assurance state, supporting/conflicting/missing evidence and recommended verification.
4. Submit a human observation, review the reassessment, acknowledge uncertainty and save.
5. Read the saved investigation back by ID.
6. Expand the research evidence workspace to show compact and external results; explain that live telemetry and research inference are separate.

## Online and offline readiness

Online deployment is not verified by this local run. Before release, provision the trusted model artifact and hash, backend environment variables, Vercel proxy origin, Supabase callback URLs and durable persistence. The current local JSONL store is not a durable Render deployment store and must not be represented as one.

Offline research is supported by the existing standalone script and trusted model checksum. It demonstrates synthetic research inference only; it does not provide the authenticated cloud application, live telemetry or physical diagnosis offline.

## Remaining blockers and limitations

- Windows Application Control and filesystem permissions prevent a clean full backend/build verification in this environment.
- Live connected database, Google OAuth, Wokwi telemetry, cloud persistence and deployed dashboard acceptance require an authorized runtime session and were not fabricated here.
- Voice remains optional/deferred unless a verified local speech stack is available; no fake transcription is used.
- Research evidence is synthetic or semi-synthetic and does not establish physical sensor-fault validation, independent-asset generalisation or autonomous control.

## Changed files

- `frontend/src/pages/MeypporulPage.tsx`
- `audit/universal_repository_audit/50_STAGE_2_CONCLAVE_RELEASE_ACCEPTANCE_2026-12-03.md`

The research package files already present under `docs/research/meypporul/` are preserved and unchanged by this Stage 2 slice.

## Review-only selective staging

```powershell
git add frontend/src/pages/MeypporulPage.tsx audit/universal_repository_audit/50_STAGE_2_CONCLAVE_RELEASE_ACCEPTANCE_2026-12-03.md
git diff --cached --check
git commit -m "feat(meypporul): prepare Stage 2 conclave evidence workspace"
git push origin main
```

Do not run these commands until review is complete. To roll back the reviewed application change before commit, restore only `frontend/src/pages/MeypporulPage.tsx` from the last committed version; the audit report is additive and can be removed separately if desired.
