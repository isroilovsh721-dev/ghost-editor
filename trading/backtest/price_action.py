"""Indikatorsiz price action, XAUUSD, TP 1:2. Tanlov 2006-2018, tekshiruv 2019-2026.
Trend = struktura: yuqori TF oxirgi tasdiqlangan swing high ustida yopilsa buy, swing low ostida yopilsa sell.
Zonaga BIRINCHI qaytish -> kichik TF da engulfing/pin bar -> kirish. SL zona va tub ostida. ATR faqat 'o'rtacha sham hajmi' o'lchovi.
SMC: BOS bergan harakat boshidagi oxirgi qizil sham (order block). SND: 1-3 kichik sham (baza) + kuchli impuls sham.
SNR: line chart qarshiligi yorilib supportga aylangan (RBS). ICT: Osiyo (00-06 UTC) tubi sweep -> MSS -> FVG ga qaytish.
SMC/SND/SNR: H1 zona+M15 kirish+H4 trend | H4 zona+H1 kirish+D1 trend."""
from snr_smc import *
from strategiya_lab import sp
def swings(H,k=3):
    h,l=H.high,H.low; return np.flatnonzero(h==h.rolling(2*k+1,center=True).max()),np.flatnonzero(l==l.rolling(2*k+1,center=True).min())
def struct(H,k=3):
    c=H.close.to_numpy();h=H.high.to_numpy();l=H.low.to_numpy();sh,sl=swings(H,k);a=b=-1;t=np.zeros(len(H),int);bos=[];cur=0;used=-1
    for m in range(len(H)):
        while a+1<len(sh) and sh[a+1]<=m-k: a+=1
        while b+1<len(sl) and sl[b+1]<=m-k: b+=1
        if a>=0 and c[m]>h[sh[a]]:
            cur=1
            if used!=a: bos.append((m,sh[a])); used=a
        elif b>=0 and c[m]<l[sl[b]]: cur=-1
        t[m]=cur
    return t,bos
def zones(H,kind):
    o,h,l,c,a=[H[x].to_numpy() for x in('open','high','low','close','atr')];Z=[]
    if kind=='SMC':
        for m,s in struct(H)[1]:
            if m<20: continue
            lo=s+int(np.argmin(l[s:m+1])); r=[j for j in range(lo,max(lo-6,0),-1) if c[j]<o[j]]
            if r: Z.append((m,h[r[0]],min(l[r[0]],l[lo])))
    if kind=='SND':
        body=abs(c-o)
        for m in range(20,len(H)):
            if c[m]-o[m]<1.5*a[m-1]: continue
            j=m-1
            while j>=m-3 and body[j]<.5*a[m-1]: j-=1
            if j<m-1: Z.append((m,h[j+1:m].max(),l[j+1:m].min()))
    if kind=='SNR':
        for p in np.flatnonzero(H.close==H.close.rolling(11,center=True).max()):
            if p<20: continue
            w=np.flatnonzero(c[p+6:p+106]>c[p])
            if len(w): m=p+6+w[0]; Z.append((m,c[p]+.1*a[m],c[p]-.25*a[m]))
    return Z
def at(H,sec,t): return np.searchsorted(H.time.to_numpy()+sec,t,side='right')-1   # t vaqtida yopilgan oxirgi sham
def signals2(d,kind,zs,cs,ts,age=100):
    H,C,T=rs(d,zs),(d if cs==900 else rs(d,cs)),rs(d,ts); tr=struct(T)[0]; h,l,c,a,t=[C[x].to_numpy() for x in('high','low','close','atr','time')]; cf=conf(C); out={}
    ht=H.time.to_numpy(); dt=d.time.to_numpy(); W=12*zs//cs; ti=at(T,ts,t+cs)
    for m,top,bot in zones(H,kind):
        s=np.searchsorted(t,ht[m]+zs); e=min(s+age*zs//cs,len(C)-2); w=np.flatnonzero(l[s:e]<=top)
        if not len(w): continue
        f=s+w[0]; lo=l[f]
        for j in range(f,min(f+W,len(C)-2)):
            lo=min(lo,l[j])
            if c[j]<bot: break
            if cf[j] and ti[j]>=0 and tr[ti[j]]==1:
                i=np.searchsorted(dt,t[j]+cs); 
                if i<len(d)-5: out.setdefault(i,(min(lo,bot)-.1*a[j],0,i-1))
                break
    return out
def ict(d):
    T=rs(d,14400); tr=struct(T)[0]; h,l,c,a,t=[d[x].to_numpy() for x in('high','low','close','atr','time')]; cf=conf(d); sh=swings(d)[0]; ti=at(T,14400,t+900); hr=t%86400//3600; day=t//86400; out={}
    st0=np.flatnonzero(np.diff(day,prepend=-1)); st1=np.append(st0[1:],len(d))
    for s,e in zip(st0,st1):
        A=[j for j in range(s,e) if hr[j]<6]
        if len(A)<12 or e>=len(d)-5: continue
        AL=l[A].min(); lo=1e18;li=None;zone=None
        for j in range(A[-1]+1,e):
            if hr[j]<7: continue
            if l[j]<AL and hr[j]<16 and l[j]<lo: lo,li,zone=l[j],j,None; continue
            if li is None: continue
            if zone is None:
                z=np.searchsorted(sh,min(li,j-2))-1
                if c[j]>h[sh[z]]:
                    g=[(l[q],h[q-2]) for q in range(li+1,j+1) if l[q]>h[q-2]]
                    if g: zone=g[-1]
                continue
            if l[j]<=zone[0] and cf[j] and c[j]>lo and tr[ti[j]]==1: out.setdefault(j+1,(lo-.1*a[j],0,j)); break
    return out
CFG=[(k,)+x for k in('SMC','SND','SNR') for x in((3600,900,14400),(14400,3600,86400))]+[('ICT',900,900,14400)]
def runcfg(d,s,g):
    sg=ict(d) if g[0]=='ICT' else signals2(d,*g); o=d.open.to_numpy(); x=trade(d,{i:v for i,v in sg.items() if o[i]-v[0]>=2},2)
    if not s: x['R']-=x.e*.05*(x.bars*900/86400*1.4)/365/x.r
    return x.assign(side='sell' if s else 'buy')
if __name__=='__main__':
    src=sys.argv[1]; d0=rs(loadA5() if src=='A' else loadB5(),900); only=sys.argv[2:] 
    for g in CFG:
        if only and f'{g[0]}{g[1]//3600}' not in only: continue
        X=[runcfg(d,s,g) for d,s in((d0,0),(flip(d0),1))]; a=pd.concat(X).sort_values('t'); y=sp(a,2006,2018) if not only else sp(a,2019,2026)
        print(src,g[0],f'{g[1]//60}m/{g[2]//60}m',st(y),'t=%.2f'%(y.R.mean()/y.R.std()*len(y)**.5),' '.join('%s %+.3f(%d)'%(q,z.R.mean(),len(z)) for q,z in y.groupby('side')))
        if only:
            print('  hammasi',st(a),'median stop $%.1f / 2024+ $%.1f'%(a.r.median(),sp(a,2024,2026).r.median())); print(a.groupby(a.t.dt.year).R.agg(['size','sum']).round(1).T.to_string())
            for (d,s),x in zip(((d0,0),(flip(d0),1)),X): z=sp(x,2019,2026); b=rnd(d,z,m=100); print('  tasod','sell' if s else 'buy','%+.3f p=%.2f'%(b.mean(),(b>=z.R.mean()).mean()))
            c=d0.iloc[:len(d0)//2].reset_index(drop=True); p=ict(c) if g[0]=='ICT' else signals2(c,*g[:4]); q=ict(d0) if g[0]=='ICT' else signals2(d0,*g[:4]); L=len(c)-3000; print('  prefix',{i:v for i,v in p.items() if i<L}=={i:v for i,v in q.items() if i<L})
            a.assign(e=a.e.abs()).drop(columns=['i','ratr']).to_csv(f'pa_{src}_{g[0]}{g[1]//3600}.csv',index=False)
