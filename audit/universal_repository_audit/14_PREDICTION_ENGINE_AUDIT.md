# Prediction engine

`score=.45*vibration_stress + .35*temperature_stress + .20*current_stress`; `p=sigmoid(3.5*(score-.7))`, clipped to 0.04..0.96 and rounded. It is labelled `physics-rule-v1` and `is_prototype=true`; it does not compute RUL. Component selection and recommendations are conditional heuristics. Do not present p as validated failure probability.
