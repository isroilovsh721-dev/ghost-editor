"""H1 daraja + M5/M15 kirish, XAUUSD buy. Qoidalar natijadan oldin belgilangan.
1. H1: tub A (chap/o'ngda 5 sham), keyin >= 2 ATR(H1) sakrash, H1 yopilishi A dan pastda bo'lmagan.
2. Tegish: A dan 10..72 H1 sham keyin kichik TF low <= A+0.25*ATR(H1) (birinchi tegish).
3. Kirish signali: tegishdan keyin 3 soat ichida kichik TF shami oxirgi tasdiqlangan kichik cho'qqidan
   (chap/o'ngda 3 sham) YUQORIDA va A dan yuqorida yopiladi. Cho'qqi eng past tubdan oldin turgan bo'lishi shart.
   Shungacha low < A-1*ATR(H1) yoki H1 yopilishi < A bo'lsa bekor.
4. Kirish: keyingi kichik sham open. SL: tegishdan beri eng past low - 0.2*ATR(kichik TF).
5. TP: rr*R yoki 'top' = ikki tub orasidagi eng baland nuqta. Bir shamda ikkalasi tegsa SL. Bitta savdo bir vaqtda."""
import sys; sys.path.insert(0,'.')
from qosh_tub import clean,flip,st
import pandas as pd,numpy as np,glob
def loadA5(): return clean(pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('dl/a5/*.parquet'))]))
def loadB5(): return clean(pd.read_parquet('dl/b/5m.parquet'))
def rs(d,sec):
    g=d.groupby(d.time//sec*sec); return clean(pd.DataFrame(dict(open=g.open.first(),high=g.high.max(),low=g.low.min(),close=g.close.last())).rename_axis('time').reset_index())
def ex(o,h,l,i,sl,tp):
    n=len(o);s=i
    while s<n:
        e=min(s+400,n); w=np.flatnonzero((l[s:e]<=sl)|(h[s:e]>=tp))
        if len(w):
            j=s+w[0]
            if j>i and o[j]<=sl: return j,o[j]
            return (j,sl) if l[j]<=sl else (j,tp)
        s=e
    return None,None
def signals(d,sec,K=5,bounce=2,tol=.25):
    H=rs(d,3600); hl,hh,hc,ha,ht=[H[x].to_numpy() for x in('low','high','close','atr','time')]
    h,l,c,a,t=[d[x].to_numpy() for x in('high','low','close','atr','time')]
    s=np.searchsorted(t,ht); s=np.append(s,len(d)); hr=np.repeat(np.arange(len(H)),np.diff(s))
    # tasdiqlangan kichik cho'qqilar
    k=3; w=pd.Series(h).rolling(2*k+1,center=True).max().to_numpy(); sh=np.flatnonzero(h==w)
    win=3*3600//sec; out={}
    for p in range(15,len(H)-80):
        if hl[p]!=hl[p-K:p+K+1].min(): continue
        L=hl[p]
        for q in range(p+1,p+73):
            if q>=p+10 and hl[q]<=L+tol*ha[q-1]:
                top=hh[p+1:q].max(); A=ha[q-1]
                if top<L+bounce*ha[p]: break
                f=s[q]+np.flatnonzero(l[s[q]:s[q+1]]<=L+tol*A)[0]; lo=l[f]; li=f
                for m in range(f,min(f+win,len(d)-2)):
                    if l[m]<lo: lo,li=l[m],m
                    if lo<L-A: break
                    if m>f and hr[m]!=hr[m-1] and c[m-1]<L: break
                    z=np.searchsorted(sh,min(li,m-k+1))-1       # cho'qqi: tubdan oldin va tasdiqlangan
                    if z>=0 and m>li and c[m]>h[sh[z]] and c[m]>L:
                        out.setdefault(m+1,(lo-.2*a[m],top,m)); break
                break
            if hc[q]<L: break
    return out
def trade(d,sig,rr=2,cost=.4):
    o,h,l,a=[d[x].to_numpy() for x in('open','high','low','atr')];out=[];free=0
    for i in sorted(sig):
        if i<free: continue
        sl,top,m=sig[i];e=o[i];r=e-sl
        if r<=0: continue
        tp=top if rr=='top' else e+rr*r
        if tp<=e: continue
        j,x=ex(o,h,l,i,sl,tp)
        if j is None: break
        free=j+1; out.append((d.t[i],i,e,r,r/a[m],(x-e-cost)/r,(tp-e)/r,j-i))
    return pd.DataFrame(out,columns='t i e r ratr R rr bars'.split())
def rnd(d,x,cost=.4,m=100):
    g=np.random.default_rng(1);o,h,l,a=[d[k].to_numpy() for k in('open','high','low','atr')];B=len(d)/((d.time.iloc[-1]-d.time.iloc[0])/86400);res=[]
    for _ in range(m):
        s=[]
        for i0,ra,r0,rr in zip(x.i,x.ratr,x.r,x.rr):
            i=int(np.clip(i0+round(g.integers(-10,11)*B),20,len(o)-3000)); r=ra*a[i-1]
            if r<.3*r0: continue
            j,v=ex(o,h,l,i,o[i]-r,o[i]+rr*r)
            if j is not None: s.append((v-o[i]-cost)/r)
        res.append(np.mean(s))
    return np.array(res)
if __name__=='__main__':
    for nm,D in(('OANDA',loadA5()),('2-manba',loadB5())):
        print('=====',nm,len(D),D.t.iloc[0],D.t.iloc[-1],'teshik',D.t.diff().max())
        for tf,d,sec in(('M5',D,300),('M15',rs(D,900),900)):
            sg=signals(d,sec)
            for rr in(2,3,5,'top'):
                x=trade(d,sg,rr); print(tf,'TP',rr,st(x),'| xarajatsiz %+.3f'%trade(d,sg,rr,0).R.mean(),'| medianR$ %.2f rr %.1f'%(x.r.median(),x.rr.median()))
                if rr in(2,'top'):
                    b=rnd(d,x); print('    tasodifiy %+.3f [%+.3f,%+.3f] p=%.2f'%(b.mean(),*np.quantile(b,[.025,.975]),(b>=x.R.mean()).mean()))
                    for lo,hi in((2004,2012),(2013,2018),(2019,2023),(2024,2026)):
                        y=x[x.t.dt.year.between(lo,hi)]; print('   ',lo,hi,st(y),'med$ %.2f'%y.r.median())
                if nm=='OANDA' and tf=='M5' and rr==2: x.to_csv('mtf_trades.csv',index=False)
            if tf=='M5':
                cut=len(d)//2; e=signals(d.iloc[:cut].reset_index(drop=True),sec); print('prefix test',all(sg.get(i)==v for i,v in e.items()),len(e))
