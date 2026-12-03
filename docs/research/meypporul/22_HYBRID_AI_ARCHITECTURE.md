# Hybrid diagnostic AI research specification

Modules: physics-guided reference modelling; temporal ML; joint H0–H3 equipment/measurement hypotheses; measurement integrity; contextual evidence arbitration; calibration; applicability and abstention; active evidence resolution; human review; immutable model/data provenance.

The hydraulic experiment supports investigating temporal features because temporal RF was the strongest tested baseline, but it does not establish superiority of the complete architecture. Residuals remain descriptive until independent reference instruments and controlled faults are available. Each module must expose uncertainty, provenance and a reason code; no module may silently convert synthetic evidence into a physical diagnosis.

Proposed flow: acquire and align → validate units/missingness → reference residuals and temporal features → joint posterior → calibrate/applicability gate → abstain or rank verification → engineer review → traceable record. Production telemetry and research inference remain separate.
