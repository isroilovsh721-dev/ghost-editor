"""Qo'sh tub (support + sweep) backtesti, XAUUSD H1. Qoidalar natijadan oldin belgilangan.
1. Tub A: low chap va o'ngdagi K ta shamdan past (K sham o'tgach ma'lum bo'ladi).
2. Orada narx A dan >= bounce*ATR ko'tarilgan, H1 yopilishi A dan pastda bo'lmagan.
3. 2-tegish: 10..maxgap sham keyin low <= A+tol*ATR, low >= A-1*ATR, close > A.
4. Tasdiq: 3 sham ichida close > tegish shamining high'i (undan oldin A ostida yopilmasin).
5. Kirish: keyingi sham open. SL: tegishdan beri eng past low - 0.2 ATR. TP: rr*R.
Bir shamda SL ham TP ham tegsa SL hisoblanadi. Bir vaqtda bitta savdo."""
import pandas as pd,numpy as np,glob,sys
def loadA():
    d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('dl/a/*.parquet'))]); return clean(d)
def loadB(): return clean(pd.read_parquet('dl/b/1H.parquet'))
def clean(d):
    d=d.drop_duplicates('time').sort_values('time').reset_index(drop=True)
    d=d[(d.high>=d[['open','close']].max(axis=1))&(d.low<=d[['open','close']].min(axis=1))&(d.low!=0)].reset_index(drop=True)
    pc=d.close.shift(); tr=np.maximum(d.high,pc)-np.minimum(d.low,pc)
    d['atr']=tr.rolling(14).mean(); d['t']=pd.to_datetime(d.time,unit='s'); return d
def flip(d):
    e=d.copy(); e['open'],e['close'],e['high'],e['low']=-d.open,-d.close,-d.low,-d.high; return e
def exit_(o,h,l,i,e,sl,tp):
    for j in range(i,len(o)):
        if j>i and o[j]<=sl: return j,o[j]
        if l[j]<=sl: return j,sl
        if h[j]>=tp: return j,tp
    return None,None
def run(d,K=5,bounce=2,tol=.25,maxgap=72,rr=2,cost=.4):
    o,h,l,c,a=[d[x].to_numpy() for x in('open','high','low','close','atr')];n=len(d)
    piv=[i for i in range(max(K,15),n-K) if l[i]==l[i-K:i+K+1].min()]
    ent={}
    for p in piv:
        L=l[p]
        for t in range(p+1,min(p+maxgap+1,n-5)):
            if c[t]<L: break
            if t<p+10 or l[t]>L+tol*a[t-1]: continue
            if l[t]<L-a[t-1]: break
            if h[p+1:t].max()<L+bounce*a[p]: break     # tegish bor, lekin sakrash yetarli emas
            for q in range(t+1,t+4):
                if c[q]<L: break
                if c[q]>h[t]:
                    ent.setdefault(q+1,(min(l[t:q+1])-.2*a[q],q,p)); break
            break
    out=[];free=0
    for i in sorted(ent):
        if i<free: continue
        sl,q,p=ent[i]; e=o[i]; r=e-sl
        if r<=0: continue
        j,x=exit_(o,h,l,i,e,sl,e+rr*r)
        if j is None: break
        free=j+1; out.append((d.t[i],i,e,r,r/a[q],(x-e-cost)/r,j-i))
    return pd.DataFrame(out,columns='t i e r ratr R bars'.split())
def st(x):
    R=x.R
    if len(R)<2: return f'n={len(R)}'
    eq=R.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max(); s=(R<0).astype(int); streak=s.groupby((s==0).cumsum()).sum().max()
    return f"n={len(R):4d} win={(R>0).mean():.1%} avg={R.mean():+.3f}R ±{1.96*R.std()/len(R)**.5:.3f} jami={R.sum():+.1f}R PF={R[R>0].sum()/-R[R<0].sum():.2f} maxDD={dd:.1f}R streak={streak}"
def rnd(d,x,rr=2,cost=.4,m=200,seed=1):
    """tasodifiy kirish: o'sha oy ichida, SL o'sha ATR nisbatida"""
    g=np.random.default_rng(seed);o,h,l,a=[d[k].to_numpy() for k in('open','high','low','atr')];res=[]
    for _ in range(m):
        s=[]
        for i0,ra in zip(x.i,x.ratr):
            i=int(np.clip(i0+g.integers(-250,251),20,len(o)-300)); r=ra*a[i-1]; j,v=exit_(o,h,l,i,o[i],o[i]-r,o[i]+rr*r)
            if j is not None and r>=.5: s.append((v-o[i]-cost)/r)
        res.append(np.mean(s))
    return np.array(res)
if __name__=='__main__':
    A,B=loadA(),loadB()
    for nm,d in(('OANDA',A),('2-manba',B)):
        print('==',nm,len(d),d.t.iloc[0],d.t.iloc[-1],'eng katta teshik',d.t.diff().max())
        x=run(d); print('BUY       ',st(x)); print('BUY cost=0',st(run(d,cost=0))); print('SELL oyna ',st(run(flip(d))))
        b=rnd(d,x); print(f'tasodifiy buy avg={b.mean():+.3f} 95%=[{np.quantile(b,.025):+.3f},{np.quantile(b,.975):+.3f}]  p={(b>=x.R.mean()).mean():.3f}')
        if nm=='OANDA':
            x.to_csv('trades.csv',index=False)
            print('risk $ median',x.r.median(),'bars median',x.bars.median())
            for lo,hi in((2006,2012),(2013,2018),(2019,2023),(2024,2026)):
                print(lo,hi,st(x[x.t.dt.year.between(lo,hi)]))
            print(x.groupby(x.t.dt.year).R.agg(['size','sum']).round(1).T.to_string())
            print(x.tail(8).to_string())
            for kw in(dict(rr=1),dict(rr=1.5),dict(rr=3),dict(K=3),dict(K=10),dict(bounce=1),dict(bounce=3),dict(tol=.1),dict(tol=.5),dict(maxgap=48),dict(maxgap=120)): print(kw,st(run(d,**kw)))
