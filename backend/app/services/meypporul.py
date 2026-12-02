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
from pathlib import Path
from io import BytesIO
from threading import RLock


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

class ResearchUnavailable(RuntimeError):
    """Safe public error; never includes local filenames or library internals."""

_MODEL_LOCK = RLock()
_MODEL_CACHE: dict[str, Any] = {}

def _approved_bundle() -> tuple[Any, str]:
    path = os.getenv("MEYPPORUL_MODEL_PATH", "")
    if not path:
        raise ResearchUnavailable("Research model is not configured; set an approved MEYPPORUL_MODEL_PATH for local research mode.")
    try:
        contents = Path(path).expanduser().resolve(strict=True).read_bytes()
    except OSError as exc:
        raise ResearchUnavailable("Research model is unavailable. Check MEYPPORUL_MODEL_PATH and file permissions.") from exc
    digest = hashlib.sha256(contents).hexdigest()
    if digest != RESEARCH_MODEL_SHA256:
        raise ResearchUnavailable("Research model checksum does not match the approved December 1 artifact.")
    with _MODEL_LOCK:
        if digest not in _MODEL_CACHE:
            try:
                import joblib
                import sklearn
            except ImportError as exc:
                raise ResearchUnavailable("Research dependencies are unavailable in this Python environment.") from exc
            if sklearn.__version__ != "1.8.0":
                raise ResearchUnavailable("Research inference requires scikit-learn 1.8.0.")
            # Deserialize the exact bytes checked above, not a mutable path.
            try:
                bundle = joblib.load(BytesIO(contents))
                if bundle["version"] != sklearn.__version__ or list(bundle["clf"].classes_) != [0, 1, 2, 3]:
                    raise ValueError("Incompatible bundle")
            except Exception as exc:
                raise ResearchUnavailable("The approved research model could not be loaded.") from exc
            _MODEL_CACHE[digest] = bundle
        return _MODEL_CACHE[digest], digest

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
    if payload.get("units", "synthetic_normalized") != "synthetic_normalized":
        raise ValueError("Only synthetic normalized observations are supported by this research model.")
    if any(v is not None and (type(v) not in (int, float) or not isfinite(v)) for row in signals for v in row):
        raise ValueError("Signals require finite numbers or null for missing observations.")
    bundle, digest = _approved_bundle()
    x = np.asarray(signals, dtype=float)[None, :, :]
    c = np.asarray(context, dtype=float)[None, :]
    if any(np.isfinite(x[0, :, j]).sum() < 24 or
           not np.isfinite(x[0, :24, j]).any() or not np.isfinite(x[0, 24:, j]).any() or
           not np.isfinite(np.diff(x[0, :, j])).any() for j in range(4)):
        raise ValueError("Insufficient observations: require at least 24 valid samples per channel, both half-windows and adjacent valid samples.")
    mu, sd, missing = np.nanmean(x, axis=1), np.nanstd(x, axis=1), np.isnan(x).mean(axis=1)
    residual = mu - bundle["reg"].predict(c)
    trend = np.nanmean(x[:, 24:, :], axis=1) - np.nanmean(x[:, :24, :], axis=1)
    delta = np.nanmedian(np.abs(np.diff(x, axis=1)), axis=1)
    features = np.nan_to_num(np.c_[mu, sd, missing, c, residual, trend, delta])
    with _MODEL_LOCK:
        raw = bundle["clf"].predict_proba(features)[0]
    scaled = np.exp(np.log(np.clip(raw, 1e-12, 1)) / bundle["t"]); probabilities = scaled / scaled.sum()
    within = bool(((c >= bundle["lo"]) & (c <= bundle["hi"])).all())
    conformal = np.flatnonzero(1 - probabilities <= bundle["q"])
    accepted = bool(within and probabilities.max() >= bundle["cut"] and len(conformal) == 1)
    reasons = []
    if not within: reasons.append("OUTSIDE_OPERATING_ENVELOPE")
    if probabilities.max() < bundle["cut"]: reasons.append("LOW_CONFIDENCE")
    if len(conformal) != 1: reasons.append("AMBIGUOUS_PREDICTION_SET")
    channels = ["temperature_proxy", "vibration_proxy", "current_proxy", "speed_proxy"]
    evidence = [{"channel": name, "mean": float(mu[0, j]), "standard_deviation": float(sd[0, j]),
                 "missing_fraction": float(missing[0, j]), "contextual_residual": float(residual[0, j]),
                 "half_window_difference": float(trend[0, j]), "median_absolute_increment": float(delta[0, j])}
                for j, name in enumerate(channels)]
    return {"mode": "synthetic_research_inference", "research_model_used": True,
            "model": {"version": "dec01-evidence-rf-20261201", "seed": bundle["seed"], "sklearn_version": bundle["version"], "artifact_sha256": digest},
            "assessment": RESEARCH_LABELS[int(probabilities.argmax())] if accepted else "Unresolved / abstain",
            "accepted": accepted, "probabilities": dict(zip(RESEARCH_LABELS, [float(x) for x in probabilities])),
            "marginals": {"machine_abnormality": float(probabilities[2] + probabilities[3]),
                          "measurement_abnormality": float(probabilities[1] + probabilities[3])},
            "assurance": {"status": "ACCEPTED_FOR_ENGINEERING_REVIEW" if accepted else "VERIFICATION_REQUIRED",
                          "reason_codes": reasons, "within_training_envelope": within,
                          "confidence_threshold": float(bundle["cut"]), "max_probability": float(probabilities.max()),
                          "singleton_conformal_set": len(conformal) == 1,
                          "prediction_set": [RESEARCH_LABELS[i] for i in conformal]},
            "context": {"load": float(c[0, 0]), "speed": float(c[0, 1]), "training_min": bundle["lo"].tolist(), "training_max": bundle["hi"].tolist()},
            "evidence": evidence,
            "cea": {"supporting": ["Probabilities are derived from 26 measured/derived features and the trusted calibrated classifier."],
                    "conflicting": ["Operating context is outside the reference training envelope."] if not within else [],
                    "missing": ["Independent reference observations with a validated relationship to these normalized signals."],
                    "limitations": ["Residuals and correlations are indicators, not causal proof.", "An accepted assessment still requires engineering review."]},
            "aer": aer_recommendation(probabilities, reasons),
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
            "inference_input": {"units": "synthetic_normalized", "normalized_signals": [[float(v) if np.isfinite(v) else None for v in row] for row in X[index]], "normalized_context": context[index].tolist()},
            "ground_truth": RESEARCH_LABELS[int(labels[index])]}

def aer_recommendation(probabilities, reasons):
    """Original review_benchmark expected entropy reduction minus 0.08 * cost.

    Ranking assumptions are reproduced; they are not used to recalibrate
    arbitrary user observations or to manufacture a reference measurement.
    """
    import numpy as np
    from scipy.stats import entropy
    likelihoods = [np.array([[.9,.1],[.9,.1],[.1,.9],[.1,.9]]),
                   np.array([[.92,.08],[.08,.92],[.92,.08],[.08,.92]]), np.eye(4)*.8+.05]
    actions = ["Independent machine reference", "Independent measurement-chain check", "Combined reference checks"]
    ranking = []
    for action, likelihood, cost in zip(actions, likelihoods, [1., 1., 2.5]):
        joint = np.asarray(probabilities)[:, None] * likelihood
        weights = joint.sum(0)
        posterior = joint / np.maximum(weights, 1e-12)
        gain = float(entropy(probabilities) - np.dot(weights, entropy(posterior, axis=0)))
        ranking.append({"action": action, "expected_entropy_reduction_nats": gain, "assumed_cost": cost, "score": gain-.08*cost})
    selected = max(ranking, key=lambda item: item["score"])
    return {"recommended_action": selected["action"], "ranking": ranking,
            "why": "Resolve " + ", ".join(reasons) if reasons else "Check competing hypotheses before interpreting a supported model assessment.",
            "assumptions": "Original synthetic AER likelihoods and arbitrary costs; no empirical reference-instrument validation. No observation has been generated."}


def submit_verification(scenario_id: int, verification: dict[str, Any]) -> dict[str, Any]:
    """Recompute from trusted scenario; preserve uncertainty without a validated
    likelihood linking free-text/reference values to this research classifier.
    """
    from copy import deepcopy
    from backend.app.schemas.meypporul import VerificationObservation
    observation = VerificationObservation.model_validate(verification).model_dump()
    initial = research_infer(research_scenario(scenario_id)["inference_input"])
    updated = deepcopy(initial)
    updated["accepted"] = False
    updated["assessment"] = "Unresolved / verification requires review"
    updated["assurance"]["status"] = "VERIFICATION_REQUIRED"
    updated["assurance"]["reason_codes"] = list(dict.fromkeys(initial["assurance"]["reason_codes"] + ["UNVALIDATED_VERIFICATION_MAPPING"]))
    if observation["outcome"] == "DISPUTES":
        updated["assurance"]["reason_codes"].append("CONFLICTING_EVIDENCE")
        updated["cea"]["conflicting"].append("Submitted observation disputes the assessment: " + observation["observation"])
    elif observation["outcome"] == "CORROBORATES":
        updated["cea"]["supporting"].append("User reports corroboration (unverified): " + observation["observation"])
    else:
        updated["cea"]["missing"].append("Submitted evidence is inconclusive.")
    channel = next((item for item in initial["evidence"] if item["channel"] == observation["channel"]), None)
    comparison = None
    if channel and observation["reference_value"] is not None:
        comparison = {"signal_mean": channel["mean"], "reference_value": observation["reference_value"],
                      "difference": channel["mean"] - observation["reference_value"],
                      "interpretation": "Normalized difference only; no validated acceptance tolerance or causal conclusion."}
    updated["aer"] = aer_recommendation(list(initial["probabilities"].values()), updated["assurance"]["reason_codes"])
    return {"scenario_id": scenario_id, "initial_assessment": initial, "updated_assessment": updated,
            "verification": observation, "comparison": comparison, "review_status": "PENDING_ENGINEER_REVIEW",
            "explanation": "Evidence was recorded and conflicts reconsidered. Model probabilities remain unchanged because no validated likelihood maps this supplied observation to the trained model. Human review cannot confirm a physical fault."}
