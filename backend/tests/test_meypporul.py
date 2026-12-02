from backend.app.services.meypporul import assess

def test_normal_sequence_has_no_integrity_indicator():
    result = assess({"series": {"temperature": [30, 30, 30, 30]}})
    assert result["proposed_hypothesis"] == "H0_NEITHER_ABNORMALITY"
    assert result["measurement_integrity"][0]["integrity_status"] == "NO_INTEGRITY_INDICATOR"

def test_missing_data_abstains():
    result = assess({"series": {"temperature": []}})
    assert result["proposed_hypothesis"] == "UNKNOWN / INSUFFICIENT EVIDENCE"

def test_out_of_bounds_is_machine_and_measurement_evidence():
    result = assess({"series": {"temperature": [25, 26, 400, 401]}})
    assert result["proposed_hypothesis"] == "H3_BOTH_MACHINE_AND_MEASUREMENT"
