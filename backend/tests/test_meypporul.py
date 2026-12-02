from backend.app.services.meypporul import assess
import json
import os
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import pytest
from pydantic import ValidationError
from backend.app.schemas.meypporul import ResearchInput, VerificationObservation
from backend.app.services import meypporul as service
from backend.app.services import meypporul_store as store


@pytest.fixture
def model():
    if not os.environ.get('MEYPPORUL_MODEL_PATH'):
        pytest.skip('Trusted model path is required for research runtime tests')
    service._approved_bundle()


def observation(outcome='INCONCLUSIVE'):
    return dict(source_type='SIMULATED_REFERENCE', channel='temperature_proxy', observation='Manual illustrative reference remains inconclusive.',
                provenance='Synthetic test observation entered explicitly by test engineer.', outcome=outcome, reference_value=0.8)


def request():
    return dict(request_id='f29f924f-51ac-4697-83f7-a3762811f3e7', scenario_id=4,
                verification=observation(), review=dict(observations='Reviewed uncertainty; no physical diagnosis claimed.', acknowledged=True))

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


@pytest.mark.parametrize('case,expected', list(enumerate(service.RESEARCH_LABELS + ['Unresolved / abstain'])))
def test_reference_scenarios(model, case, expected):
    scenario = service.research_scenario(case)
    json.dumps(scenario, allow_nan=False)
    result = service.research_infer(scenario['inference_input'])
    assert result['assessment'] == expected
    p = list(result['probabilities'].values())
    assert sum(p) == pytest.approx(1)
    assert result['marginals']['machine_abnormality'] == pytest.approx(p[2]+p[3])
    assert result['marginals']['measurement_abnormality'] == pytest.approx(p[1]+p[3])
    assert result['aer']['ranking'] and len(result['evidence']) == 4
    if case == 4:
        assert 'OUTSIDE_OPERATING_ENVELOPE' in result['assurance']['reason_codes']
        assert result['aer']['recommended_action'] == 'Combined reference checks'


def test_model_absent_and_tampered(monkeypatch, tmp_path):
    monkeypatch.delenv('MEYPPORUL_MODEL_PATH', raising=False)
    with pytest.raises(service.ResearchUnavailable): service._approved_bundle()
    path = tmp_path/'bad.joblib'; path.write_bytes(b'not a trusted serialized object')
    monkeypatch.setenv('MEYPPORUL_MODEL_PATH', str(path))
    with pytest.raises(service.ResearchUnavailable, match='checksum'): service._approved_bundle()
    monkeypatch.setenv('MEYPPORUL_MODEL_PATH', str(tmp_path/'absent.joblib'))
    with pytest.raises(service.ResearchUnavailable, match='unavailable'): service._approved_bundle()


@pytest.mark.parametrize('bad', [float('inf'), float('nan'), '3.5', True])
def test_invalid_research_numbers(bad):
    value = dict(normalized_signals=[[0.5]*4 for _ in range(48)], normalized_context=[0.5,0.5])
    value['normalized_signals'][0][0] = bad
    with pytest.raises(ValidationError): ResearchInput.model_validate(value)


def test_shape_units_and_missing(model):
    data = service.research_scenario(0)['inference_input']
    with pytest.raises(ValidationError): ResearchInput.model_validate({**data, 'units':'Celsius'})
    with pytest.raises(ValidationError): ResearchInput.model_validate({**data, 'normalized_signals':[[0]*3]*48})
    with pytest.raises(ValidationError): ResearchInput.model_validate({**data, 'normalized_context':[None, 1]})
    with pytest.raises(ValueError, match='Insufficient'): service.research_infer({**data,'normalized_signals':[[None]*4]*48})


@pytest.mark.parametrize('outcome', ['DISPUTES','CORROBORATES','INCONCLUSIVE'])
def test_reassessment_preserves_uncertainty(model, outcome):
    result = service.submit_verification(4, observation(outcome))
    assert not result['updated_assessment']['accepted']
    assert result['updated_assessment']['probabilities'] == result['initial_assessment']['probabilities']
    assert 'OUTSIDE_OPERATING_ENVELOPE' in result['updated_assessment']['assurance']['reason_codes']
    assert result['verification']['source_type']=='SIMULATED_REFERENCE'
    assert ('CONFLICTING_EVIDENCE' in result['updated_assessment']['assurance']['reason_codes']) == (outcome=='DISPUTES')


@pytest.mark.parametrize('changes', [{'provenance':' '}, {'reference_value':float('inf')}, {'source_type':'VERIFIED_PHYSICAL'}, {'observation':''}])
def test_reject_invalid_verification(changes):
    with pytest.raises(ValidationError): VerificationObservation.model_validate({**observation(), **changes})


def test_durable_idempotent_owner_scoped_records(model, monkeypatch, tmp_path):
    path=tmp_path/'records.jsonl'; monkeypatch.setenv('MEYPPORUL_RESEARCH_STORE',str(path))
    with ThreadPoolExecutor(max_workers=3) as pool:
        records=list(pool.map(lambda _:store.persist_investigation(request(),'org-a','user-a'),range(3)))
    assert len(path.read_text().splitlines())==1
    assert len({r['investigation_id'] for r in records})==1
    record=store.get_investigation(records[0]['investigation_id'],'org-a','user-a')
    assert record['review_status']=='REVIEWED_ADVISORY_ONLY' and not record['physical_diagnosis_confirmed']
    assert record['reassessment']['updated_assessment']['accepted'] is False
    for org,user in [('org-b','user-a'),('org-a','user-b')]:
        with pytest.raises(LookupError): store.get_investigation(record['investigation_id'],org,user)
    changed=request(); changed['review']['observations']='Another interpretation of the same evidence.'
    with pytest.raises(store.InvestigationConflict): store.persist_investigation(changed,'org-a','user-a')


def test_store_disabled_corrupt_and_io_failures(monkeypatch,tmp_path):
    monkeypatch.delenv('MEYPPORUL_RESEARCH_STORE',raising=False)
    with pytest.raises(store.StoreUnavailable, match='disabled'):store.store_path()
    path=tmp_path/'broken.jsonl'; path.write_text('incomplete record')
    monkeypatch.setenv('MEYPPORUL_RESEARCH_STORE',str(path))
    with pytest.raises(store.StoreUnavailable,match='unreadable'):store.get_investigation(request()['request_id'],'o','u')
    parent=tmp_path/'not-a-directory'; parent.write_text('do not overwrite')
    monkeypatch.setenv('MEYPPORUL_RESEARCH_STORE',str(parent/'record.jsonl'))
    with pytest.raises(store.StoreUnavailable):
        with store.locked_store(): pass


def test_record_survives_process_restart(model, tmp_path):
    env = dict(os.environ, MEYPPORUL_RESEARCH_STORE=str(tmp_path/'restart.jsonl'))
    root = Path(__file__).resolve().parents[2]
    save_code = """
import json
from backend.tests.test_meypporul import request
from backend.app.services.meypporul_store import persist_investigation
print(json.dumps(persist_investigation(request(), 'restart-org', 'restart-user')))
"""
    saved = subprocess.run([sys.executable, '-c', save_code], cwd=root, env=env,
                           capture_output=True, text=True, check=True, timeout=60)
    record = json.loads(saved.stdout)
    # A fresh interpreter must read the durable record without loading the model.
    env.pop('MEYPPORUL_MODEL_PATH', None)
    read_code = """
import json, sys
from backend.app.services.meypporul_store import get_investigation
print(json.dumps(get_investigation(sys.argv[1], 'restart-org', 'restart-user')))
"""
    loaded = subprocess.run([sys.executable, '-c', read_code, record['investigation_id']],
                            cwd=root, env=env, capture_output=True, text=True, check=True, timeout=60)
    assert json.loads(loaded.stdout) == record
    assert record['review_status'] == 'REVIEWED_ADVISORY_ONLY'
    assert record['physical_diagnosis_confirmed'] is False
