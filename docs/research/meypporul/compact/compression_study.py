"""Exploratory compression of existing generic laboratory synthetic classifier.
No physical, operational, or independent asset validation. Do not load untrusted joblib files.
"""
from pathlib import Path
import copy, hashlib, io, json, time, platform, zipfile
import joblib, numpy as np, pandas as pd, sklearn
from preliminary import generate, features, fit_temp, probs
from sklearn.metrics import f1_score
OUT=Path(__file__).resolve().parent
ARCHIVE=OUT.parent/'Dec01_Conclave_Sprint.zip'
EXPECTED='792f5db2895db6b976557a922c855b9567ca4944d71f802438291b87474aa9a4'
SEEDS={'calibration':20261301,'development':20261302,'familiar_test':20261303,'shifted_test':20261304}
SIZES=[30,60,90,120]
# Freeze candidate ordering and criteria before generating test data.
def measure(p,y,cut):
    a=p.max(1)>=cut; pred=p.argmax(1); wrong=pred!=y
    return dict(accuracy=float((~wrong).mean()),macro_f1=float(f1_score(y,pred,average='macro')),coverage=float(a.mean()),accepted_error=float((wrong&a).sum()/a.sum()) if a.any() else None,accepted=int(a.sum()),wrong_accepted=int((wrong&a).sum()),machine_sensitivity_all=float(((pred>=2)&a&(y>=2)).sum()/(y>=2).sum()),measurement_sensitivity_all=float(((pred%2==1)&a&(y%2==1)).sum()/(y%2==1).sum()))
def main():
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==EXPECTED
    assert sklearn.__version__=='1.8.0'
    with zipfile.ZipFile(ARCHIVE) as z: source=z.read('Dec01_Conclave_Sprint/local_model.joblib')
    original=joblib.load(io.BytesIO(source)); assert len(original['clf'].estimators_)==120
    models={}; devrows=[]
    config=dict(seeds=SEEDS,sizes=SIZES,n_cal=1500,n_dev=2000,n_test_each=2000,rule='Smallest deterministic prefix of existing trees with development accuracy >= full-0.01, coverage >=0.79, accepted error <= full+0.01, both all-positive accepted sensitivities >= 0.95*full. No test selection.',gate='Confidence only, not full original MEGDA gate; per-candidate temperature calibration and 20th percentile development confidence cutoff.',source_sha256=hashlib.sha256(source).hexdigest(),archive_sha256=EXPECTED,python=platform.python_version(),sklearn=sklearn.__version__,platform=platform.platform())
    (OUT/'protocol.json').write_text(json.dumps(config,indent=2))
    _,xc,yc=features(generate(1500,SEEDS['calibration']),original['reg']); _,xd,yd=features(generate(2000,SEEDS['development']),original['reg'])
    for k in SIZES:
        clf=copy.copy(original['clf']); clf.estimators_=clf.estimators_[:k]; clf.n_estimators=k; clf.n_jobs=1
        t=fit_temp(clf,xc,yc); p=probs(clf,xd,t); cut=float(np.quantile(p.max(1),.2))
        model=dict(clf=clf,reg=original['reg'],t=t,cut=cut,version=sklearn.__version__,scope='synthetic laboratory compression, confidence-only gate')
        f=io.BytesIO(); joblib.dump(model,f,compress=3)
        models[k]=model
        devrows.append(dict(trees=k,bytes=len(f.getvalue()),temperature=t,cut=cut,**measure(p,yd,cut)))
    base=devrows[-1]
    for r in devrows:
        r['eligible']=bool(r['accuracy']>=base['accuracy']-.01 and r['coverage']>=.79 and r['accepted_error']<=base['accepted_error']+.01 and all(r[m]>=.95*base[m] for m in ['machine_sensitivity_all','measurement_sensitivity_all']))
    chosen=next(r['trees'] for r in devrows if r['eligible'])
    pd.DataFrame(devrows).to_csv(OUT/'development.csv',index=False)
    (OUT/'selection.json').write_text(json.dumps(dict(selected_trees=chosen,development=devrows),indent=2))
    # Only now generate fresh test scenarios. Evaluate every frozen candidate, no reselection.
    rows=[]; bench=[]
    for domain in ['familiar_test','shifted_test']:
        _,x,y=features(generate(2000,SEEDS[domain],shift=domain=='shifted_test'),original['reg'])
        for k,m in models.items():
            p=probs(m['clf'],x,m['t']); rows.append(dict(domain=domain,trees=k,selected=k==chosen,**measure(p,y,m['cut'])))
        if domain=='familiar_test':
            for k,m in models.items():
                for i in range(10):probs(m['clf'],x[i:i+1],m['t'])
                times=[]
                for i in range(100):
                    start=time.perf_counter_ns(); probs(m['clf'],x[i:i+1],m['t']); times.append((time.perf_counter_ns()-start)/1e6)
                bench.append(dict(trees=k,median_ms=float(np.median(times)),p95_ms=float(np.quantile(times,.95)),n=100,scope='single precomputed feature row, warm calibrated prediction, n_jobs=1'))
    pd.DataFrame(rows).to_csv(OUT/'test_results.csv',index=False); pd.DataFrame(bench).to_csv(OUT/'latency.csv',index=False)
    print('Selected:',chosen); print(pd.DataFrame(devrows).to_string(index=False)); print(pd.DataFrame(rows).to_string(index=False));print(pd.DataFrame(bench).to_string(index=False))
if __name__=='__main__':main()
