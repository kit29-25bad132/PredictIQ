# Compact model research

The extracted package is verified. Its ZIP SHA-256 is `a7fd78b80274a335ff42b517ad356481d043c74d355aaeb24a05e2a720fc702a`; the original December archive is `792f5db2895db6b976557a922c855b9567ca4944d71f802438291b87474aa9a4`. Supplied outputs were preserved before reproduction.

The unchanged source reproduced in a separate working copy with Python 3.14.0 and scikit-learn 1.8.0. Development-only selection again chose 30 trees. Supplied Linux/container serialization sizes were 518,780 bytes (30) and 2,116,394 bytes (120), a 75.49% reduction. Local Windows serialization sizes were 513,615 and 2,070,097 bytes, a 75.19% reduction. Supplied warm latency was 1.111/1.413 ms median/p95 for 30 trees and 3.839/4.309 ms for 120; local Windows latency was 2.423/3.108 ms and 8.363/10.262 ms respectively. These are precomputed-feature, warm, single-thread timings—not feature extraction, model loading, end-to-end or ESP32 timings.

Supplied and reproduced familiar results match exactly: 30 trees accuracy 86.35%, macro F1 86.217%, coverage 79.65%, accepted error 7.407%; 120 trees accuracy 86.20%, macro F1 86.078%, coverage 81.0%, accepted error 7.840%. Shifted results also match: selected 30 trees accuracy 81.65%, macro F1 81.615%, coverage 49.60%, accepted error 5.544%. The selected model does not meet the 80% familiar coverage target.

Confidence-only acceptance is a maximum-probability threshold. The full MEYPPORUL assurance direction additionally includes operating-envelope checks, evidence provenance, measurement-health reasoning, active verification and human review. A compact confidence gate must not be described as the full assurance pipeline.
