"""Alchemist (Malaysian SNR) talqini, XAUUSD, TP 1:2. Rasmiy qoida yo'q: ochiq qo'llanmalarning umumiy qismi. Natijadan oldin yozilgan.
Daraja tanadan olinadi: V = qizil shamning close'i (keyingisi yashil), A = yashil shamning close'i (keyingisi qizil).
Fresh = hosil bo'lgach soya hali tegmagan. A tana bilan yorilsa RBS (yangi fresh support) bo'ladi.
1 Storyline: katta TF fresh V/RBS ga birinchi tegish va undan YUQORIDA yopilish (rejection).
2 Tasdiq: o'rta TF shami tubdan oldingi oxirgi A dan yuqorida yopiladi (breakout), 30 sham ichida; o'rta TF close < daraja bo'lsa bekor.
3 Kirish, 24 o'rta sham ichida birinchi qaytish + kichik TF engulfing/pin: RBS = yorilgan A; QM = chap yelka V (bosh undan past).
4 SL: RBS - qaytish tubi va zona ostida; QM - bosh ostida. TP 1:2. RB=1: TP gacha katta TF da fresh A (roadblock) bo'lmasin.
TF: D1>H4>H1 yoki H4>H1>M15. ATR faqat sham hajmi o'lchovi. SELL = oyna aksi."""
from price_action import *
def AV(H):
    o,c=H.open.to_numpy(),H.close.to_numpy(); u,dn=c>o,c<o
    return np.flatnonzero(u[:-1]&dn[1:]),np.flatnonzero(dn[:-1]&u[1:])   # i; i+1 yopilganda ma'lum
def first(cond,s): 
    n=len(cond)
    while s<n:
        w=np.flatnonzero(cond[s:s+500]); 
        if len(w): return s+w[0]
        s+=500
    return n
def signals3(d,hs,ms,es,mode,rb):
    H,M=rs(d,hs),rs(d,ms); E=d if es==900 else rs(d,es); hh,hl,hc,ht=[H[x].to_numpy() for x in('high','low','close','time')]
    A,V=AV(H); T={}; ares=[]
    def touch(L,s):
        q=first(hl<=L,s)
        if q<len(H) and hc[q]>L: T[q]=min(T.get(q,1e18),L)
    for i in V: touch(hc[i],i+2)
    for i in A:
        L=hc[i]; ares.append((i+2,first(hh>=L,i+2),L)); b=first(hc>L,i+2); 
        if b<len(H): touch(L,b+1)
    ares=np.array(ares,float); ml,mc,ma,mt=[M[x].to_numpy() for x in('low','close','atr','time')]; MA,MV=AV(M); cf=conf(E)
    el,ec,ea,et=[E[x].to_numpy() for x in('low','close','atr','time')]; dt,do=d.time.to_numpy(),d.open.to_numpy(); out={}
    for q in sorted(T):
        L=T[q]; s=np.searchsorted(mt,ht[q]); e=np.searchsorted(mt,ht[q]+hs)
        if e-s<1 or s<40 or e>len(M)-60: continue
        b=s+int(np.argmin(ml[s:e])); lo=ml[b]; k=np.searchsorted(MA,b-1)-1
        if k<0 or np.isnan(ma[b]): continue
        R=mc[MA[k]]
        if R<=mc[b]: continue
        v=np.searchsorted(MV,MA[k])-1; LS=mc[MV[v]] if v>=0 else None; m=None
        for j in range(e,e+30):
            lo=min(lo,ml[j])
            if mc[j]<L: break
            if mc[j]>R: m=j;break
        if m is None: continue
        if mode=='RBS': top,bot=R+.1*ma[m],R-.25*ma[m]
        else:
            if LS is None or not lo<LS<R: continue
            top,bot=LS+.1*ma[m],lo
        t0=mt[m]+ms; f=np.searchsorted(et,t0); g=min(np.searchsorted(et,t0+24*ms),len(E)-2); w=np.flatnonzero(el[f:g]<=top)
        if not len(w): continue
        x=el[f+w[0]]
        for j in range(f+w[0],g):
            x=min(x,el[j])
            if ec[j]<bot: break
            if cf[j]:
                i=np.searchsorted(dt,et[j]+es)
                if i>=len(d)-5: break
                sl=min(x,bot)-.1*ea[j]; r=do[i]-sl; n=np.searchsorted(ht+hs,et[j]+es,side='right')
                if rb and ((ares[:,0]<=n)&(ares[:,1]>=n)&(ares[:,2]>do[i])&(ares[:,2]<do[i]+2*r)).any(): break
                out.setdefault(i,(sl,0,i-1)); break
    return out
CF=[(a,m,r) for a in((86400,14400,3600),(14400,3600,900)) for m in('RBS','QM') for r in(0,1)]
def one(d,s,cfg):
    sg=signals3(d,*cfg[0],cfg[1],cfg[2]); o=d.open.to_numpy(); x=trade(d,{i:v for i,v in sg.items() if o[i]-v[0]>=2},2)
    if not s: x['R']-=x.e*.05*(x.bars*900/86400*1.4)/365/x.r
    return x.assign(side='sell' if s else 'buy')
if __name__=='__main__':
    src=sys.argv[1]; pick=int(sys.argv[2]) if len(sys.argv)>2 else None; d0=rs(loadA5() if src=='A' else loadB5(),900); f0=flip(d0)
    for n,cfg in enumerate(CF):
        if pick is not None and n!=pick: continue
        X=[one(d0,0,cfg),one(f0,1,cfg)]; a=pd.concat(X).sort_values('t'); y=sp(a,2006,2018) if pick is None else sp(a,2019,2026); nm=f"{n} {'D1>H4>H1' if cfg[0][0]==86400 else 'H4>H1>M15'} {cfg[1]} rb{cfg[2]}"
        print(src,nm,st(y),'t=%.2f'%(y.R.mean()/y.R.std()*len(y)**.5),' '.join('%s %+.3f(%d)'%(q,z.R.mean(),len(z)) for q,z in y.groupby('side')))
        if pick is not None:
            print(' hammasi',st(a),'stop$ %.1f 2024+ %.1f'%(a.r.median(),sp(a,2024,2026).r.median()))
            for l,z in(('hammasi',a),('2019+',y),('2024+',sp(a,2024,2026))): p=z.R*.5; q=p.cumsum(); print('  $',l,len(z),'yutgan',(p>0).sum(),'yutq',(p<=0).sum(),'+%.1f %.1f sof %.1f dd %.1f'%(p[p>0].sum(),p[p<=0].sum(),p.sum(),(q.cummax().clip(lower=0)-q).max()))
            for d,x in((d0,X[0]),(f0,X[1])): z=sp(x,2019,2026); b=rnd(d,z,m=100); print('  tasodifiy',x.side.iloc[0],'%+.3f p=%.2f'%(b.mean(),(b>=z.R.mean()).mean()))
            c=d0.iloc[:len(d0)//2].reset_index(drop=True); N=len(c)-6000; p,q=signals3(c,*cfg[0],*cfg[1:]),signals3(d0,*cfg[0],*cfg[1:]); print('  prefix',{i:v for i,v in p.items() if i<N}=={i:v for i,v in q.items() if i<N})
            a.assign(e=a.e.abs()).drop(columns=['i','ratr']).to_csv(f'alc_{src}.csv',index=False)
