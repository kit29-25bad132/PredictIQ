"""Evidence-aware advisory assessment, deliberately independent of live ML.

This module evaluates supplied observation sequences.  It never converts a
heuristic into a probability, never controls equipment, and never invokes the
synthetic research model on physical-unit telemetry.
"""
from __future__ import annotations

from datetime import datetime, timezone
from math import isfinite
from statistics import median
from typing import Any
import hashlib
import os
import json
from functools import lru_cache
from pathlib import Path
from uuid import uuid4


DEFAULT_BOUNDS = {
    "temperature": (-50.0, 300.0), "vibration": (0.0, 100.0),
    "current": (0.0, 1000.0), "rpm": (0.0, 60000.0),
}


def _utc(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def integrity(sensor: str, values: list[Any], timestamps: list[str] | None = None,
              bounds: tuple[float, float] | None = None, now: datetime | None = None) -> dict[str, Any]:
    """Return traceable indicators; statuses are not percentages or diagnoses."""
    bounds = bounds or DEFAULT_BOUNDS.get(sensor)
    indicators: list[str] = []
    numeric = [float(v) for v in values if isinstance(v, (int, float)) and isfinite(float(v))]
    if not values:
        indicators.append("missing_measurements")
    if len(numeric) != len(values):
        indicators.append("invalid_or_missing_values")
    if bounds and any(v < bounds[0] or v > bounds[1] for v in numeric):
        indicators.append("outside_engineering_bounds")
    if len(numeric) >= 4:
        center = median(numeric)
        deviations = [abs(v - center) for v in numeric]
        mad = median(deviations)
        span = max(numeric) - min(numeric)
        if span == 0:
            indicators.append("frozen_sequence_candidate")
        if mad > 0 and any(abs(v - center) > 6 * mad for v in numeric):
            indicators.append("spike_candidate")
        if mad > 0 and span > 12 * mad:
            indicators.append("excessive_variation_candidate")
        half = len(numeric) // 2
        if half and abs(median(numeric[half:]) - median(numeric[:half])) > max(3 * mad, 1e-9):
            indicators.append("drift_candidate")
    parsed_times = [_utc(x) for x in (timestamps or [])]
    valid_times = [x for x in parsed_times if x]
    if timestamps and len(valid_times) != len(timestamps):
        indicators.append("invalid_timestamps")
    if valid_times:
        reference = now or datetime.now(timezone.utc)
        if (reference - max(valid_times)).total_seconds() > 120:
            indicators.append("stale_measurement")
        if len(valid_times) >= 3:
            gaps = [(b - a).total_seconds() for a, b in zip(valid_times, valid_times[1:])]
            if min(gaps) <= 0 or max(gaps) > max(5 * median(gaps), 30):
                indicators.append("inconsistent_sampling")
    # A steady value alone is expected in stable operation. Retain it as a
    # traceable candidate, but require another integrity/context indicator
    # before escalating it into a measurement-health concern.
    actionable = [item for item in indicators if item != "frozen_sequence_candidate"]
    status = "INTEGRITY_CONCERN" if actionable else "NO_INTEGRITY_INDICATOR"
    return {"sensor_identifier": sensor, "integrity_status": status, "indicators": indicators,
            "observations": {"sample_count": len(values), "valid_sample_count": len(numeric),
                             "bounds": list(bounds) if bounds else None},
            "limitations": ["Indicators require engineering and operating-context review; a stable signal alone is not proof of failure."],
            "recommended_investigation": "Obtain an independent reference measurement" if indicators else "Continue contextual monitoring"}


def assess(payload: dict[str, Any]) -> dict[str, Any]:
    """Combine transparent rule evidence into joint hypotheses and abstention."""
    series = payload.get("series") or {}
    timestamps = payload.get("timestamps") or {}
    evidence = [integrity(name, vals if isinstance(vals, list) else [], timestamps.get(name)) for name, vals in series.items()]
    concerns = [item for item in evidence if item["integrity_status"] == "INTEGRITY_CONCERN"]
    latest = {name: vals[-1] for name, vals in series.items() if isinstance(vals, list) and vals}
    abnormal = []
    for name, value in latest.items():
        if isinstance(value, (int, float)) and isfinite(float(value)):
            lo, hi = DEFAULT_BOUNDS.get(name, (-float("inf"), float("inf")))
            if value < lo or value > hi:
                abnormal.append(name)
    # Machine health deliberately reuses only documented engineering envelope,
    # not the synthetic research classifier.
    machine_state = "ABNORMAL_INDICATOR" if abnormal else "NO_ABNORMAL_INDICATOR"
    measurement_state = "INTEGRITY_CONCERN" if concerns else "NO_INTEGRITY_INDICATOR"
    if not series or any(not vals for vals in series.values()):
        hypothesis, assurance = "UNKNOWN / INSUFFICIENT EVIDENCE", "INSUFFICIENT_OBSERVATIONS"
    elif abnormal and concerns:
        hypothesis, assurance = "H3_BOTH_MACHINE_AND_MEASUREMENT", "VERIFICATION_REQUIRED"
    elif abnormal:
        hypothesis, assurance = "H2_MACHINE_ABNORMALITY", "ACCEPTED_FOR_ENGINEERING_REVIEW"
    elif concerns:
        hypothesis, assurance = "H1_MEASUREMENT_ABNORMALITY", "VERIFICATION_REQUIRED"
    else:
        hypothesis, assurance = "H0_NEITHER_ABNORMALITY", "ACCEPTED_FOR_ENGINEERING_REVIEW"
    recommendation = ("Independent combined reference checks" if hypothesis in ("H3_BOTH_MACHINE_AND_MEASUREMENT", "UNKNOWN / INSUFFICIENT EVIDENCE")
                      else "Independent measurement-chain check" if hypothesis == "H1_MEASUREMENT_ABNORMALITY"
                      else "Confirm operating context and continue engineering review")
    return {"mode": "live_rule_based_advisory", "research_model_used": False,
            "machine_health": machine_state, "measurement_health": measurement_state,
            "proposed_hypothesis": hypothesis, "assurance_status": assurance,
            "measurement_integrity": evidence,
            "cea": {"supporting_evidence": {"machine": abnormal, "measurement": [x["sensor_identifier"] for x in concerns]},
                    "conflicting_evidence": [], "missing_evidence": ["independent_reference_measurement"] if assurance != "ACCEPTED_FOR_ENGINEERING_REVIEW" else [],
                    "limitations": ["This is rule-based advisory evidence, not calibrated diagnostic probability or confirmed cause."]},
            "aer": {"recommended_action": recommendation, "provenance": "recommendation derived from unresolved rule evidence; no physical verification executed"}}


RESEARCH_MODEL_SHA256 = "263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b"
RESEARCH_LABELS = ["Neither abnormal", "Measurement only", "Machine only", "Both abnormal"]

@lru_cache(maxsize=4)
def _trusted_bundle(path: str, digest: str):
    import joblib
    import sklearn
    bundle = joblib.load(path)
    if bundle.get("version") != sklearn.__version__:
        raise ValueError("Installed scikit-learn version is incompatible with the approved research model.")
    return bundle

def _approved_bundle() -> tuple[Any, str]:
    path = os.getenv("MEYPPORUL_MODEL_PATH", "")
    if not path:
        raise ValueError("Research model is not configured; set an approved MEYPPORUL_MODEL_PATH for local research mode.")
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != RESEARCH_MODEL_SHA256:
        raise ValueError("Research model checksum does not match the approved December 1 artifact.")
    return _trusted_bundle(path, digest), digest

def research_infer(payload: dict[str, Any]) -> dict[str, Any]:
    """Run only the trusted synthetic model on its 48x4 normalized contract.

    ``MEYPPORUL_MODEL_PATH`` is deliberately required: deployments do not gain a
    model merely because source code exists. A mismatched checksum is rejected
    before joblib deserialization.
    """
    signals, context = payload.get("normalized_signals"), payload.get("normalized_context")
    if not (isinstance(signals, list) and len(signals) == 48 and all(isinstance(row, list) and len(row) == 4 for row in signals)):
        raise ValueError("Research inference requires exactly 48 normalized observations with four channels.")
    if not (isinstance(context, list) and len(context) == 2 and all(isinstance(v, (int, float)) and isfinite(float(v)) for v in context)):
        raise ValueError("Research inference requires normalized [load, speed] context.")
    import numpy as np
    bundle, digest = _approved_bundle()
    x = np.asarray(signals, dtype=float)[None, :, :]
    c = np.asarray(context, dtype=float)[None, :]
    mu, sd, missing = np.nanmean(x, axis=1), np.nanstd(x, axis=1), np.isnan(x).mean(axis=1)
    residual = mu - bundle["reg"].predict(c)
    trend = np.nanmean(x[:, 24:, :], axis=1) - np.nanmean(x[:, :24, :], axis=1)
    delta = np.nanmedian(np.abs(np.diff(x, axis=1)), axis=1)
    features = np.nan_to_num(np.c_[mu, sd, missing, c, residual, trend, delta])
    raw = bundle["clf"].predict_proba(features)[0]
    scaled = np.exp(np.log(np.clip(raw, 1e-12, 1)) / bundle["t"]); probabilities = scaled / scaled.sum()
    within = bool(((c >= bundle["lo"]) & (c <= bundle["hi"])).all())
    conformal = np.flatnonzero(1 - probabilities <= bundle["q"])
    accepted = bool(within and probabilities.max() >= bundle["cut"] and len(conformal) == 1)
    return {"mode": "synthetic_research_inference", "research_model_used": True,
            "model": {"seed": bundle["seed"], "sklearn_version": bundle["version"], "artifact_sha256": digest},
            "assessment": RESEARCH_LABELS[int(probabilities.argmax())] if accepted else "Unresolved / abstain",
            "accepted": accepted, "probabilities": dict(zip(RESEARCH_LABELS, [float(x) for x in probabilities])),
            "assurance": {"within_training_envelope": within, "confidence_threshold": float(bundle["cut"]), "singleton_conformal_set": len(conformal) == 1},
            "limitations": ["Synthetic normalized research input only; not valid for arbitrary physical-unit telemetry.", "Acceptance is advisory, not a confirmed physical diagnosis."]}

def research_scenario(case: int) -> dict[str, Any]:
    """Generate the five reproducible December-1 synthetic scenarios.

    Ground truth is retained outside the inference payload and returned only for
    explicit UI reveal; callers must execute ``research_infer`` separately.
    """
    if case not in range(5):
        raise ValueError("Scenario must be an integer from 0 through 4.")
    import numpy as np
    bundle, _ = _approved_bundle()
    rng = np.random.default_rng(20261280 if case != 4 else 20261281)
    n, T, shifted = 100, 48, case == 4
    load = rng.uniform(.15,.85,n) if not shifted else rng.uniform(.8,1.15,n)
    speed = rng.uniform(.25,.85,n) if not shifted else rng.uniform(.7,1.05,n)
    context = np.c_[load,speed]; machine=rng.integers(0,2,n); sensor=rng.integers(0,2,n); labels=2*machine+sensor
    base=np.c_[.8*load+.3*speed,.4*load+.8*speed,.9*load+.2*speed,speed]
    offsets=rng.normal(0,.12,(n,4)); severity=rng.uniform(.12,.85,n); pattern=np.array([.65,1.,.48,-.12])
    X=base[:,None,:]+offsets[:,None,:]+(machine*severity)[:,None,None]*pattern[None,None,:]+rng.normal(0,.085,(n,T,4))
    for i in np.flatnonzero(sensor):
        channel=rng.integers(4); typ=rng.integers(5); magnitude=rng.uniform(.15,.85)*rng.choice([-1,1])
        if typ==0: X[i,:,channel]+=magnitude
        elif typ==1: X[i,:,channel]+=np.linspace(0,magnitude*2,T)
        elif typ==2: X[i,:,channel]=X[i,0,channel]
        elif typ==3: X[i,:,channel]+=rng.normal(0,abs(magnitude),T)
        else: X[i,rng.choice(T,12,replace=False),channel]=np.nan
    index = int(np.flatnonzero(~((context>=bundle['lo'])&(context<=bundle['hi'])).all(1))[0]) if case == 4 else int(np.flatnonzero(labels==case)[0])
    return {"scenario_id": case, "name": ["Normal operation","Measurement abnormality only","Machine abnormality only","Combined abnormality","Unsupported operating conditions"][case],
            "description": "Synthetic normalized research data; not live asset telemetry.",
            "inference_input": {"normalized_signals": X[index].tolist(), "normalized_context": context[index].tolist()},
            "ground_truth": RESEARCH_LABELS[int(labels[index])]}

def submit_verification(assessment: dict[str, Any], verification: dict[str, Any]) -> dict[str, Any]:
    """Record supplied provenance without inventing an independent measurement."""
    if not isinstance(verification.get("provenance"), str) or not verification["provenance"].strip():
        raise ValueError("Verification provenance is required.")
    value = verification.get("value")
    if value is not None and (not isinstance(value, (int,float)) or not isfinite(float(value))):
        raise ValueError("Verification value must be a finite number when supplied.")
    updated = dict(assessment)
    updated["verification"] = {"supplied": verification, "review_status": "PENDING_ENGINEER_REVIEW",
                               "limitation": "Supplied verification is not independently authenticated by the system."}
    updated["assurance_status"] = "VERIFICATION_REQUIRES_ENGINEER_REVIEW"
    return updated

def persist_investigation(record: dict[str, Any]) -> dict[str, Any]:
    """Opt-in local JSONL storage; absence is explicit rather than ephemeral."""
    destination = os.getenv("MEYPPORUL_RESEARCH_STORE", "")
    if not destination:
        raise ValueError("Local investigation storage is not configured; set MEYPPORUL_RESEARCH_STORE to an approved JSONL path.")
    item = {"investigation_id": str(uuid4()), "created_at": datetime.now(timezone.utc).isoformat(), "review_status": "PENDING_ENGINEER_REVIEW", **record}
    path = Path(destination); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle: handle.write(json.dumps(item, allow_nan=False) + "\n")
    return {"investigation_id": item["investigation_id"], "storage": "LOCAL_JSONL", "review_status": item["review_status"]}
