# Compact-study reproduction

Archive integrity: compression ZIP SHA-256 `a7fd78b80274a335ff42b517ad356481d043c74d355aaeb24a05e2a720fc702a`; original December archive SHA-256 `792f5db2895db6b976557a922c855b9567ca4944d71f802438291b87474aa9a4`. The supplied output files were copied before execution.

The unchanged `compression_study.py` was run from a separate working copy with approved Python 3.14.0 and scikit-learn 1.8.0. It selected 30 trees using only the supplied development rule. Reproduced familiar and shifted classification metrics match the supplied CSV exactly. Local Windows serialization differs from the supplied Linux/container values because joblib/platform serialization varies: 30 trees 513,615 bytes locally versus 518,780 supplied; 120 trees 2,070,097 locally versus 2,116,394 supplied. Local warm precomputed-feature latency was 2.423 ms median / 3.108 ms p95 for 30 trees and 8.363 / 10.262 ms for 120 trees. The supplied benchmark was 1.111 / 1.413 and 3.839 / 4.309 ms respectively.

Familiar selected 30-tree result: accuracy 86.35%, macro F1 86.217%, coverage 79.65%, accepted error 7.407%. Shifted result: accuracy 81.65%, macro F1 81.615%, coverage 49.60%, accepted error 5.544%. The candidate is exploratory, confidence-only, below the familiar 80% coverage target, and not a production or ESP32 qualification.

Reproduction command from the standalone study folder:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" compression_study.py
```
