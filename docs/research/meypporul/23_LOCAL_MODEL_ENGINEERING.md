# Local model engineering roadmap

Applicable to Random Forest: feature selection, tree-count reduction, depth/leaf pruning, quantized feature storage, compact serialization and CPU benchmarking. The completed exploratory study selected a deterministic 30-tree prefix from a 120-tree ensemble using development data only. It reduced local Windows serialized size by 75.19% and reduced warm precomputed-feature latency from 8.363 ms median / 10.262 ms p95 to 2.423 / 3.108 ms. This does not qualify the model for production or a target device.

Applicable primarily to neural language/speech models: weight quantization, pruning, knowledge distillation, LoRA/adapters and structured-output decoding. LoRA does not apply directly to a Random Forest. Transfer learning requires a related labelled domain and must not be assumed from synthetic hydraulic data.

Acceptance criteria: artifact bytes, load time, warm median/p95 latency, peak RSS, CPU utilization, accuracy, balanced accuracy, calibration, coverage, accepted error, pump/measurement sensitivity and abstention referral quality. Preserve UCI CC BY 4.0 and upstream software licenses. No optimization was applied to the stable production model in this checkpoint.
