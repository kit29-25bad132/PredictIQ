export interface ResearchInput {
  units: 'synthetic_normalized';
  normalized_signals: (number | null)[][];
  normalized_context: number[];
}
export interface ResearchScenario {
  scenario_id: number; name: string; description: string; ground_truth: string;
  inference_input: ResearchInput;
}
export interface ResearchAssessment {
  assessment: string; accepted: boolean; probabilities: Record<string, number>;
  model: { version: string; seed: number; sklearn_version: string; artifact_sha256: string };
  marginals: { machine_abnormality: number; measurement_abnormality: number };
  assurance: { status: string; reason_codes: string[]; within_training_envelope: boolean; confidence_threshold: number; max_probability: number; singleton_conformal_set: boolean; prediction_set: string[] };
  context: { load: number; speed: number; training_min: number[]; training_max: number[] };
  evidence: { channel: string; mean: number; standard_deviation: number; missing_fraction: number; contextual_residual: number; half_window_difference: number; median_absolute_increment: number }[];
  cea: { supporting: string[]; conflicting: string[]; missing: string[]; limitations: string[] };
  aer: { recommended_action: string; why: string; assumptions: string; ranking: { action: string; expected_entropy_reduction_nats: number; assumed_cost: number; score: number }[] };
  limitations: string[];
}
export interface VerificationObservation {
  source_type: 'SIMULATED_REFERENCE' | 'USER_SUPPLIED';
  channel: 'temperature_proxy' | 'vibration_proxy' | 'current_proxy' | 'speed_proxy' | 'operating_context';
  observation: string; provenance: string;
  outcome: 'CORROBORATES' | 'DISPUTES' | 'INCONCLUSIVE'; reference_value: number | null;
}
export interface VerificationResult {
  scenario_id: number; initial_assessment: ResearchAssessment; updated_assessment: ResearchAssessment;
  verification: VerificationObservation; review_status: string; explanation: string;
  comparison: { signal_mean: number; reference_value: number; difference: number; interpretation: string } | null;
}
export interface InvestigationRequest {
  request_id: string; scenario_id: number; verification: VerificationObservation | null;
  review: { observations: string; acknowledged: boolean };
}
export interface InvestigationRecord {
  investigation_id: string; created_at: string; data_source: string; scenario_id: number; scenario_name: string;
  model: ResearchAssessment['model']; initial_assessment: ResearchAssessment;
  verification: VerificationObservation | null; reassessment: VerificationResult | null;
  review_status: string; review: { observations: string; acknowledged: boolean; reviewed_at: string };
  physical_diagnosis_confirmed: boolean;
}
export interface ResearchStatus {
  model_available: boolean; model_message: string; persistence_enabled: boolean; persistence_message: string;
}
