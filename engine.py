"""Close-to-close walk-forward simulation on aligned log prices."""
import csv, io, re
from itertools import combinations
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint
from statsmodels.stats.multitest import multipletests

def synthetic(seed, n=756):
    g=np.random.default_rng(seed)
    logs=4+g.normal(0,.015,(n,6)).cumsum(0)
    for i in (0,2):
        e=g.normal(0,.008,n)
        for t in range(1,n):
            e[t]+=.83*e[t-1]
        logs[:,i]=.4+.9*logs[:,i+1]+e
    return pd.DataFrame(logs,index=pd.bdate_range('2022-01-03',periods=n),columns=list('ABCDEF'))

def parse(raw):
    if len(raw)>500000:
        raise ValueError
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),strict=True))
    if not 316<=len(rows)<=1261:
        raise ValueError
    header=rows[0]
    if not 3<=len(header)<=9 or header[0]!='date' or len(set(header))!=len(header) or any(
        not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,14}',h) for h in header):
        raise ValueError
    if any(len(row)!=len(header) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',row[0]) for row in rows[1:]):
        raise ValueError
    index=pd.to_datetime([r[0] for r in rows[1:]],format='%Y-%m-%d')
    x=np.asarray([r[1:] for r in rows[1:]],float)
    if not index.is_unique or not index.is_monotonic_increasing or not ((x>=1e-6)&(x<=1e9)).all():
        raise ValueError
    return pd.DataFrame(np.log(x),columns=header[1:],index=index)

def ou(resid):
    a,b=np.linalg.lstsq(np.column_stack([np.ones(len(resid)-1),resid[:-1]]),resid[1:],rcond=None)[0]
    if not 0<b<.99999:
        raise ValueError
    scale=np.std(resid[1:]-a-b*resid[:-1])/np.sqrt(1-b*b)
    if scale<1e-7:
        raise ValueError
    return a/(1-b),scale,-np.log(2)/np.log(b)

def screen(train,alpha,planted):
    rows=[]
    for i,j in combinations(train.columns,2):
        y,x=train[[i,j]].to_numpy().T
        p=1.
        if min(x.std(),y.std())>1e-7 and abs(np.corrcoef(x,y)[0,1])<.999999:
            p=coint(y,x,maxlag=1,autolag=None)[1]
        rows.append(dict(pair=i+'/'+j,p=p if np.isfinite(p) else 1.,
            source=('planted' if (i,j) in [('A','B'),('C','D')] else 'decoy') if planted else 'upload'))
    for row,q in zip(rows,multipletests([r['p'] for r in rows],method='fdr_bh')[1]):
        row.update(q=q,decision='rejected' if q>alpha else 'eligible')
    selected=None
    for row in sorted(rows,key=lambda r:(r['q'],r['p'],r['pair'])):
        if row['q']>alpha or selected is not None:
            continue
        y,x=train[row['pair'].split('/')].to_numpy().T
        X=np.column_stack([np.ones(len(x)),x])
        state=np.linalg.lstsq(X,y,rcond=None)[0]
        try:
            mu,sigma,half=ou(y-X@state)
        except ValueError:
            row['decision']='invalid OU'
            continue
        row.update(decision='selected',half=half,beta=state[1])
        selected=row['pair'],state,mu,sigma
    return rows,selected

def update(state,P,x,y,variance):
    h=np.array([1.,x])
    err=y-h@state
    P=P+np.eye(2)*1e-8
    k=P@h/(h@P@h+variance)
    A=np.eye(2)-np.outer(k,h)
    return err,state+k*err,A@P@A.T+variance*np.outer(k,k)

def simulate(panel,fdr=5,entry=16,stop=15,fee=5,planted=False):
    history=[]
    daily=[]
    for start in range(252,len(panel)-62,63):
        rows,choice=screen(panel.iloc[start-252:start],fdr/100,planted)
        block=panel.iloc[start:start+63]
        for r in rows:
            history.append(dict(window=block.index[0],**r))
        w=np.zeros(2)
        side=age=0
        if choice:
            pair,state,mu,sigma=choice
            cols=pair.split('/')
            closes=block[cols].to_numpy()
            prev=panel[cols].iloc[start-1].to_numpy()
            P=np.eye(2)*1e-6
        for t,date in enumerate(block.index):
            gross=turn=z=beta=0.
            reason=""
            if choice:
                now=closes[t]
                ret=np.expm1(now-prev)
                prev=now
                gross=w@ret
                if gross<=-1:
                    raise ValueError('Insolvent')
                drift=w*(1+ret)/(1+gross)
                beta=state[1]
                err,state,P=update(state,P,now[1],now[0],sigma**2)
                z=(err-mu)/sigma
                if side:
                    age+=1
                    if side*z>=-.25 or age>=stop:
                        reason="Mean crossing" if side*z>=-.25 else "Time limit"
                        side=0
                elif t<62 and abs(z)>=entry/10:
                    side=-np.sign(z)
                    age=0
                if t==62:
                    if side:
                        reason="Window end"
                    side=0
                w=side*np.array([1.,-beta])/(1+abs(beta))
                turn=np.abs(w-drift).sum()
            net=(1+gross)*(1-turn*fee/10000)-1
            if net<=-1:
                raise ValueError('Insolvent')
            daily.append(dict(date=date,pair=pair if choice else 'flat',z=z,beta=beta,
                next_side=side,turnover=turn,gross=gross,net=net,exit_reason=reason))
    frame=pd.DataFrame(daily).set_index('date')
    return frame,pd.DataFrame(history)
