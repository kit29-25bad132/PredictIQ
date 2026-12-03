# PredictIQ–MEYPPORUL research evidence

This directory is a curated pointer and compact evidence package. The full external workspaces remain outside Git:

- `MEYPPORUL_Final_External_Research`: reproducible experiment source, predictions and outputs.
- `MEYPPORUL_Research_Defence`: scientific audit, risk analysis, uncertainty, literature and handover.

The external evaluation is semi-synthetic: UCI hydraulic test-rig recordings are crossed with artificial measurement corruption. It is not physical sensor-fault validation. The current website Lab uses the separate December synthetic normalized model; the external model is not deployed in the application.

## Reproduction

Set an environment variable to the separately maintained research workspace, then run the saved scripts:

```powershell
$env:MEYPPORUL_EXTERNAL_RESEARCH = 'C:\path\to\MEYPPORUL_Final_External_Research'
Set-Location $env:MEYPPORUL_EXTERNAL_RESEARCH
python run_experiment.py
python finalize_report.py
python ..\MEYPPORUL_Research_Defence\closure_analysis.py
python ..\MEYPPORUL_Research_Defence\verify_saved_predictions.py
```

Do not add the original UCI files, raw datasets, local model binaries, environment files, virtual environments, caches or private records to this repository. The UCI dataset is attributed to ZeMA and the UCI Machine Learning Repository, DOI `10.24432/C5CW21`, under CC BY 4.0; retain that attribution in any redistribution.

Key conclusions: temporal RF is the strongest tested baseline; assurance lowers within-full-RF accepted error to 3.1% at 77.7% coverage; the 80% coverage target failed; no physical or field claim is made.

The compact study is now included under `compact/`. The unchanged source selected a 30-tree prefix using development data only. Supplied results were preserved alongside Windows reproduction results. The compact gate is confidence-only and is not the full MEGDA assurance pipeline. The 30-tree candidate does not meet the 80% familiar coverage target.
