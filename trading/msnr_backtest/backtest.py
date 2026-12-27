"""MSNR kitobi setupining backtesti (XAUUSD, M15 daraja, M1 ijro).
Ma'lumot: huggingface.co/datasets/fokan/xauusd-2009-2026 (HistData M1, bid), fayllar m1_2017.csv ... m1_2025.csv deb saqlanadi.
Ishga tushirish: python3 backtest.py <malumot_papkasi> <natija_papkasi>   (numpy, pandas, numba kerak)"""
import numpy as np,pandas as pd,sys,os,numba as nb
D=sys.argv[1]; OUT=sys.argv[2]
c=f'{OUT}/m1.npz'
if not os.path.exists(c):
    df=pd.concat([pd.read_csv(f'{D}/m1_{y}.csv',header=None,names=list('dtohlcv')) for y in range(2017,2026)])
    ts=pd.to_datetime(df.d+' '+df.t,format='%Y.%m.%d %H:%M').values.astype('datetime64[m]').astype('int64')
    ok=np.r_[True,np.diff(ts)>0]; print('rows',len(df),'dropped nonincreasing',(~ok).sum())
    a=df[list('ohlc')].values[ok].astype(float); print('bad OHLC',((a[:,1]<a.max(1))|(a[:,2]>a.min(1))).sum())
    np.savez(c,ts=ts[ok],a=a)
z=np.load(c);ts=z['ts'];A=z['a']
g=ts//15; st=np.flatnonzero(np.r_[True,np.diff(g)>0]); en=np.r_[st[1:],len(ts)]
def m15(a):
    return a[st,0],np.maximum.reduceat(a[:,1],st),np.minimum.reduceat(a[:,2],st),a[en-1,3]
K=2;AGE=480
@nb.njit(cache=True)
def sim(k0,entry,sl,rr,h,l,o,ts,samebar):
    tp=entry+rr*(entry-sl); n=len(h)
    for k in range(k0,min(n,k0+7000)):
        first=samebar and k==k0
        if l[k]<=sl:
            return (sl if first else min(sl,o[k])),k
        if not first and h[k]>=tp: return tp,k
    k=min(n,k0+7000)-1
    return l[k],k
@nb.njit(cache=True)
def run(O,H,L,C,st,en,ts,o,h,l,c,s,mode,rr,useind,usetrend):
    # market in "buy space"; o,h,l,c is exit path p; ask-like entry = p+s. M15 levels in signal space (path x)
    n=len(C); out=[]
    lv=np.empty(4000);typ=np.empty(4000,np.int64);act=np.empty(4000,np.int64);m=0
    pk=np.empty(4000,np.int64);np_=0
    sh=sl_=np.nan; trend=0; t1=t2=-1; qmdone=-1; lastind=-1; indlow=np.nan
    hu=np.nan;lu=np.nan
    for i in range(5,n-6):
        # --- 1. test active levels with bar i (state known through i-1)
        w=0
        for q in range(m):
            keep=True
            if i-act[q]>AGE: keep=False
            elif L[i]<=lv[q]:
                keep=False
                # inducement: confirmed wick swing low after activation, above level
                ok=not useind
                if useind:
                    for j in range(act[q]+1,i-K):
                        if L[j]>lv[q] and L[j]<L[j-1] and L[j]<L[j-2] and L[j]<=L[j+1] and L[j]<=L[j+2]: ok=True;break
                if ok and (trend==1 or not usetrend):
                    if mode==0:
                        for b in range(i,i+4):
                            if C[b]<lv[q]: break
                            if L[b]<L[b-1] and L[b]<=lv[q] and C[b]>O[b] and C[b]-L[b]>=0.5*(H[b]-L[b]):
                                k=en[b]
                                if k<len(ts) and ts[k]-ts[k-1]<30:
                                    e=o[k]+s; sl=min(L[b]-0.1,e-1.0)
                                    x,kx=sim(k,e,sl,rr,h,l,o,ts,False); out.append((k,kx,e,sl,x,typ[q]))
                                break
                    else:
                        k=st[i]
                        while k<en[i] and l[k]+s>lv[q]: k+=1
                        if k<en[i]:
                            if mode==1:
                                e=min(lv[q],o[k]+s); sl=e-1.0
                                x,kx=sim(k,e,sl,rr,h,l,o,ts,True); out.append((k,kx,e,sl,x,typ[q]))
                            else:
                                lo=l[k]
                                for r in range(k,min(k+60,len(ts)-2)):
                                    lo=min(lo,l[r])
                                    # last confirmed M1 swing high
                                    f=np.nan
                                    for y in range(r-K-1,max(r-60,3),-1):
                                        if h[y]>h[y-1] and h[y]>h[y-2] and h[y]>=h[y+1] and h[y]>=h[y+2]: f=h[y];break
                                    if r>k and c[r]>f:
                                        if ts[r+1]-ts[r]<30:
                                            e=o[r+1]+s; sl=min(lo-0.1,e-1.0)
                                            x,kx=sim(r+1,e,sl,rr,h,l,o,ts,False); out.append((r+1,kx,e,sl,x,typ[q]))
                                        break
            if keep:
                lv[w]=lv[q];typ[w]=typ[q];act[w]=act[q];w+=1
        m=w
        # --- 2. update structure with closed bar i
        j=i-K
        if H[j]>H[j-1] and H[j]>H[j-2] and H[j]>=H[i] and H[j]>=H[i-1]: hu=H[j]
        if L[j]<L[j-1] and L[j]<L[j-2] and L[j]<=L[i] and L[j]<=L[i-1]: lu=L[j]
        if C[i]>hu: trend=1; hu=np.nan
        elif C[i]<lu: trend=-1; lu=np.nan
        if C[j]>C[j-1] and C[j]>C[j-2] and C[j]>=C[i] and C[j]>=C[i-1]:
            pk[np_]=j;np_+=1
        if C[j]<C[j-1] and C[j]<C[j-2] and C[j]<=C[i] and C[j]<=C[i-1]:
            t1=t2;t2=j
        w=0
        for q in range(np_):
            if i-pk[q]>AGE: continue
            if C[i]>C[pk[q]]:
                lv[m]=C[pk[q]];typ[m]=0;act[m]=i;m+=1
            else: pk[w]=pk[q];w+=1
        np_=w
        if t1>0 and t2!=qmdone and C[t2]<C[t1]:
            hh=C[t1:t2+1].max()
            if C[i]>hh and C[i]>C[t1]:
                lv[m]=C[t1];typ[m]=1;act[m]=i;m+=1;qmdone=t2
    return out
def test(s,mode,rr=2.,useind=True,usetrend=True):
    r=[]
    for d in (1,-1):
        a=A if d==1 else -A[:,[0,2,1,3]]
        p=a if d==1 else a-s
        t=run(*m15(a),st,en,ts,p[:,0].copy(),p[:,1].copy(),p[:,2].copy(),p[:,3].copy(),s,mode,rr,useind,usetrend)
        r+=[(d,)+x for x in t]
    f=pd.DataFrame(r,columns=['dir','k','kx','e','sl','x','typ']).sort_values(['k','typ']).reset_index(drop=True)
    keep=[];last=-1
    for k,kx in zip(f.k,f.kx):
        ok=k>last; keep.append(ok)
        if ok:last=kx
    f=f[keep].copy(); f['pnl']=f.x-f.e; f['risk']=f.e-f.sl; f['R']=f.pnl/f.risk
    f['time']=pd.to_datetime(ts[f.k]*60,unit='s'); f['yr']=f.time.dt.year
    return f
def stat(f):
    if len(f)==0: return dict(n=0)
    eq=f.pnl.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max(); r1=f.R.cumsum()
    return dict(n=len(f),win=round(100*(f.pnl>0).mean(),1),medSL=round(f.risk.median(),2),usd001=round(f.pnl.sum()),maxDD=round(dd),risk1usd=round(f.R.sum()),avgR=round(f.R.mean(),3),t=round(f.R.mean()/f.R.std()*len(f)**.5,2))
if __name__=='__main__':
    N={0:'A sham',1:'B limit $1',2:'C M1 MSS'}; rows=[]
    for mode in N:
        for s in (0.,.3):
            f=test(s,mode)
            if s: f.to_csv(f'{OUT}/trades_{"ABC"[mode]}.csv',index=False)
            for lab,q in (('17-22',f[f.yr<2023]),('23-25',f[f.yr>=2023])): rows.append(dict(v=N[mode],spread=s,per=lab,**stat(q)))
    print(pd.DataFrame(rows).to_string())
