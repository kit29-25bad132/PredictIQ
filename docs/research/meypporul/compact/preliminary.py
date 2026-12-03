"""Synthetic laboratory measurement-integrity feasibility study, not physical validation."""
import numpy as np, pandas as pd
from scipy.special import softmax
from scipy.optimize import minimize_scalar
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score
from pathlib import Path
OUT=Path(__file__).resolve().parent
SEED=20261129

def generate(n,seed,shift=False):
    rng=np.random.default_rng(seed); T=48
    load=rng.uniform(.15,.85,n) if not shift else rng.uniform(.8,1.15,n)
    speed=rng.uniform(.25,.85,n) if not shift else rng.uniform(.7,1.05,n)
    ctx=np.c_[load,speed]; machine=rng.integers(0,2,n); sensor=rng.integers(0,2,n); y=2*machine+sensor
    base=np.c_[.8*load+.3*speed,.4*load+.8*speed,.9*load+.2*speed,speed]
    offsets=rng.normal(0,.12,(n,4)); severity=rng.uniform(.12,.85,n)
    pattern=np.array([.65,1.,.48,-.12]); X=base[:,None,:]+offsets[:,None,:]+(machine*severity)[:,None,None]*pattern[None,None,:]+rng.normal(0,.085,(n,T,4))
    # Simulated channels have arbitrary normalized units, not physical sensor specifications.
    for i in np.flatnonzero(sensor):
        c=rng.integers(4); typ=rng.integers(5); mag=rng.uniform(.15,.85)*rng.choice([-1,1]);
        if typ==0: X[i,:,c]+=mag
        elif typ==1: X[i,:,c]+=np.linspace(0,mag*2,T)
        elif typ==2: X[i,:,c]=X[i,0,c]
        elif typ==3: X[i,:,c]+=rng.normal(0,abs(mag),T)
        else: X[i,rng.choice(T,12,replace=False),c]=np.nan
    return X,ctx,y

def features(data,model):
    X,ctx,y=data; mu=np.nanmean(X,axis=1); sd=np.nanstd(X,axis=1); miss=np.isnan(X).mean(axis=1)
    raw=np.c_[mu,sd,miss,ctx]; residual=mu-model.predict(ctx)
    trend=np.nanmean(X[:,24:,:],axis=1)-np.nanmean(X[:,:24,:],axis=1)
    delta=np.nanmedian(np.abs(np.diff(X,axis=1)),axis=1)
    full=np.c_[raw,residual,trend,delta]
    return raw,np.nan_to_num(full),y

def model_lr(): return make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,C=1))
def rf(): return RandomForestClassifier(n_estimators=120,min_samples_leaf=5,random_state=SEED,n_jobs=2)
def fit_temp(model,X,y):
    logp=np.log(np.clip(model.predict_proba(X),1e-12,1));
    return float(minimize_scalar(lambda t:-np.log(softmax(logp/t,axis=1)[np.arange(len(y)),y]).mean(),bounds=(.2,5),method='bounded').x)
def probs(model,X,t=1): return softmax(np.log(np.clip(model.predict_proba(X),1e-12,1))/t,axis=1)
def conformal(p,y,alpha=.1):
    scores=1-p[np.arange(len(y)),y]; k=min(len(y),int(np.ceil((len(y)+1)*(1-alpha)))); return np.sort(scores)[k-1]
def stats(name,domain,p,y,accept):
    pred=p.argmax(1); wrong=pred!=y; m=y>=2; s=y%2==1
    return dict(domain=domain,method=name,n=len(y),coverage=accept.mean(),accepted_error=(wrong&accept).sum()/max(1,accept.sum()),wrong_accepted_all=(wrong&accept).mean(),machine_recall=((pred>=2)&accept&m).sum()/m.sum(),sensor_recall=((pred%2==1)&accept&s).sum()/s.sum(),forced_macro_f1=f1_score(y,pred,average='macro'),unresolved=(~accept).sum())

def main():
    datasets=[generate(n,SEED+i,shift=(i==5)) for i,n in enumerate([5000,1500,1500,1500,2000,2000])]
    X,ctx,y=datasets[0]; healthy=y==0; reg=Ridge(alpha=1).fit(ctx[healthy],np.nanmean(X[healthy],axis=1))
    data=[features(d,reg) for d in datasets]; rows=[]; params=[]
    # Train, validation, temperature calibration, conformal calibration, in-domain test, shifted test.
    for name,mod,ix in [('Raw logistic',model_lr(),0),('Raw random forest',rf(),0),('Evidence logistic',model_lr(),1),('Evidence random forest',rf(),1)]:
        mod.fit(data[0][ix],data[0][2]); temp=fit_temp(mod,data[2][ix],data[2][2]); q=conformal(probs(mod,data[3][ix],temp),data[3][2]); vp=probs(mod,data[1][ix],temp); cut=float(np.quantile(vp.max(1),.2)); params.append(dict(method=name,temperature=temp,conformal_q=q,confidence_cut=cut))
        for domain,d in zip(['in_domain','shifted_load_speed'],data[4:]):
            p=probs(mod,d[ix],temp); yy=d[2]; rows.append(stats(name+' forced',domain,p,yy,np.ones(len(yy),bool))); rows.append(stats(name+' selective',domain,p,yy,p.max(1)>=cut))
            if name=='Evidence logistic':
                singleton=((1-p)<=q).sum(1)==1
                # Operating envelope derived only from training, deliberately conservative.
                ctx=datasets[4 if domain=='in_domain' else 5][1]; tr=datasets[0][1]; within=((ctx>=tr.min(0))&(ctx<=tr.max(0))).all(1)
                rows.append(stats('MEGDA partial gate',domain,p,yy,singleton&(p.max(1)>=cut)&within))
    pd.DataFrame(rows).to_csv(OUT/'results.csv',index=False); pd.DataFrame(params).to_csv(OUT/'calibration.csv',index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False)); print(pd.DataFrame(params).round(4).to_string(index=False))
if __name__=='__main__': main()
