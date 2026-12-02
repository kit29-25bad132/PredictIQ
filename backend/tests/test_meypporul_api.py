"""Real JWT signature and tenant lookup against isolated SQLite; no live cloud."""
import json
import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI
from fastapi.testclient import TestClient
from jwt.algorithms import ECAlgorithm
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.api.meypporul import router
from backend.app.core import supabase_auth
from backend.app.core.config import get_settings
from backend.app.db.database import Base, get_db
from backend.app.db.models import Organization, OrganizationMembership
from backend.tests.test_meypporul import request, model


@pytest.fixture
def client(monkeypatch,tmp_path):
    key=ec.generate_private_key(ec.SECP256R1())
    public=json.loads(ECAlgorithm.to_jwk(key.public_key())); public.update(kid='test-research',alg='ES256',use='sig')
    monkeypatch.setattr(supabase_auth,'_fetch_jwks',lambda _: {'test-research':public})
    settings=get_settings()
    for name,value in {'supabase_url':'https://test.invalid','supabase_jwt_issuer':'https://test.invalid/auth/v1','supabase_jwks_url':'','supabase_jwt_audience':'authenticated','demo_allowed_user_id':''}.items():
        monkeypatch.setattr(settings,name,value)
    supabase_auth.reset_jwks_cache()
    monkeypatch.setenv('MEYPPORUL_RESEARCH_STORE',str(tmp_path/'research.jsonl'))
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine); factory=sessionmaker(bind=engine)
    users=[str(uuid.uuid4()) for _ in range(3)]; orgs=[uuid.uuid4(),uuid.uuid4()]
    with factory() as db:
        for i,org in enumerate(orgs): db.add(Organization(id=org,name=f'Test {i}',slug=f'test-{i}',status='active'))
        db.flush()
        for i,user in enumerate(users): db.add(OrganizationMembership(user_id=uuid.UUID(user),organization_id=orgs[0 if i<2 else 1],role='member',status='active'))
        db.commit()
    app=FastAPI(); app.include_router(router,prefix='/api')
    def local_db():
        with factory() as db: yield db
    app.dependency_overrides[get_db]=local_db
    def headers(index=0):
        now=int(time.time()); token=jwt.encode(dict(sub=users[index],iss='https://test.invalid/auth/v1',aud='authenticated',iat=now-10,exp=now+600),key,algorithm='ES256',headers={'kid':'test-research'})
        return {'Authorization':'Bearer '+token}
    with TestClient(app) as connection: yield connection,headers
    engine.dispose(); supabase_auth.reset_jwks_cache()


def test_authentication_required(client):
    connection,_=client
    for method,path in [('get','/status'),('get','/research-scenarios/0'),('post','/research-infer'),('post','/verification'),('post','/investigations'),('get','/investigations/'+request()['request_id'])]:
        response=getattr(connection,method)('/api/meypporul'+path)
        assert response.status_code==401,response.text


def test_full_authenticated_workflow(client,model):
    c,headers=client; h=headers()
    for i in range(5):
        scenario=c.get(f'/api/meypporul/research-scenarios/{i}',headers=h)
        assert scenario.status_code==200,scenario.text
        result=c.post('/api/meypporul/research-infer',json=scenario.json()['inference_input'],headers=h)
        assert result.status_code==200,result.text
        assert result.json()['accepted']==(i!=4)
    payload=request()
    response=c.post('/api/meypporul/verification',json={k:payload[k] for k in ['scenario_id','verification']},headers=h)
    assert response.status_code==200 and response.json()['updated_assessment']['accepted'] is False
    saved=c.post('/api/meypporul/investigations',json=payload,headers=h)
    assert saved.status_code==201,saved.text
    identifier=saved.json()['investigation_id']
    loaded=c.get('/api/meypporul/investigations/'+identifier,headers=h)
    assert loaded.status_code==200 and loaded.json()==saved.json()
    assert loaded.headers['cache-control']=='no-store'
    for outsider in [1,2]: assert c.get('/api/meypporul/investigations/'+identifier,headers=headers(outsider)).status_code==404
    assert c.post('/api/meypporul/investigations',json={**payload,'owner_user_id':'forged'},headers=h).status_code==422
    assert c.post('/api/meypporul/investigations',json={**payload,'review':{'acknowledged':False,'observations':'not reviewed'}},headers=h).status_code==422


def test_explicit_errors(client,monkeypatch):
    c,headers=client; h=headers()
    monkeypatch.delenv('MEYPPORUL_MODEL_PATH',raising=False)
    assert c.get('/api/meypporul/research-scenarios/0',headers=h).status_code==503
    monkeypatch.delenv('MEYPPORUL_RESEARCH_STORE',raising=False)
    status=c.get('/api/meypporul/status',headers=h).json()
    assert not status['model_available'] and not status['persistence_enabled']
    assert c.post('/api/meypporul/investigations',json=request(),headers=h).status_code==503
    assert c.post('/api/meypporul/verification',json={'scenario_id':4,'verification':{}},headers=h).status_code==422
