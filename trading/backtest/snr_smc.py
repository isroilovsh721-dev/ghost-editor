"""Malaysian SNR (H1 line chart V/A) + SMC (CHoCH, BOS) + tasdiq shami, TP=2R. Qoidalar natijadan oldin belgilangan.
Daraja L: H1 CLOSE chap/o'ngdagi 5 closedan past (V). Keyin >=2 ATR sakrash. 10..72 H1 shamdan keyingi BIRINCHI tegish
(low <= L+0.1 ATR); ungacha H1 close < L bo'lsa daraja singan. Tegishdan keyin 12 soat kuzatamiz.
Bekor: low < L-1 ATR(H1) yoki H1 close < L-0.25 ATR(H1).
Tasdiq shami: bullish engulfing yoki pin bar (pastki soya >=2*tana va >=60% diapazon, diapazon>=0.5 ATR), close > L.
A: H1 tasdiq shami (tegish shami yoki keyingi 2 ta) | B: kichik TF tasdiq shami
C: CHoCH -> tasdiq shami | D: CHoCH -> BOS -> tasdiq shami (to'liq tizim). SL: zona tubi - 0.2 ATR(TF); D2: oxirgi HL ostida.
Stop < $2 bo'lsa kirilmaydi. SELL = oyna aksi (A shakl, resistance)."""
from h1_m5_kirish import *
def conf(d):
    o,h,l,c,a=[d[x].to_numpy() for x in('open','high','low','close','atr')]
    po,pc=np.roll(o,1),np.roll(c,1); eng=(pc<po)&(c>o)&(c>po)&(o<=pc+.02*a)
    b=abs(c-o); w=np.minimum(o,c)-l; R=h-l; pin=(w>=2*b)&(w>=.6*R)&(R>=.5*a); eng[0]=False
    return eng|pin
def sigs(d,sec,K=5):
    H=rs(d,3600); H0=H; hl,hh,hc,ha,ht=[H[x].to_numpy() for x in('low','high','close','atr','time')]; hcf=conf(H)
    h,l,c,a,t=[d[x].to_numpy() for x in('high','low','close','atr','time')]; cf=conf(d)
    s=np.append(np.searchsorted(t,ht),len(d)); hr=np.repeat(np.arange(len(H)),np.diff(s)); k=3
    sh=np.flatnonzero(h==pd.Series(h).rolling(7,center=True).max().to_numpy()); win=12*3600//sec
    out={x:{} for x in('A','B','C','D','D2')}; ntouch=0
    for p in range(15,len(H)-100):
        L=hc[p]
        if L!=hc[p-K:p+K+1].min(): continue
        for q in range(p+1,p+73):
            A=ha[q-1]
            if q>=p+10 and hl[q]<=L+.1*A:
                if hh[p+1:q].max()<L+2*ha[p]: break
                ntouch+=1
                for g in range(q,q+3):
                    if hc[g]<L-.25*A or hl[g]<L-A: break
                    if hcf[g] and hc[g]>L: out['A'].setdefault(s[g+1],(hl[q:g+1].min()-.2*ha[g],0,s[g+1]-1)); break
                f=s[q]+np.flatnonzero(l[s[q]:s[q+1]]<=L+.1*A)[0]; lo,li=l[f],f; state=0; m0=pv=None; done=set()
                for m in range(f,min(f+win,len(d)-2)):
                    if l[m]<lo: lo,li,state=l[m],m,0
                    if lo<L-A or (m>f and hr[m]!=hr[m-1] and c[m-1]<L-.25*A): break
                    ok=cf[m] and c[m]>L; S=lo-.2*a[m]
                    if ok and 'B' not in done: out['B'].setdefault(m+1,(S,0,m)); done.add('B')
                    if state>=1 and m>m0 and ok and 'C' not in done: out['C'].setdefault(m+1,(S,0,m)); done.add('C')
                    if state==2 and ok:
                        out['D'].setdefault(m+1,(S,0,m)); out['D2'].setdefault(m+1,(l[pv:m+1].min()-.2*a[m],0,m)); break
                    if state==1:
                        z=np.searchsorted(sh,m-k+1)-1
                        if sh[z]>=m0 and c[m]>h[sh[z]]: state,pv=2,sh[z]
                    if state==0 and m>li:
                        z=np.searchsorted(sh,min(li,m-k+1))-1
                        if z>=0 and c[m]>h[sh[z]]: state,m0=1,m
                break
            if hc[q]<L: break
    return out,ntouch
if __name__=='__main__':
    D=loadA5() if sys.argv[1]=='A' else loadB5(); sec=int(sys.argv[2]); d0=D if sec==300 else rs(D,sec); print('=====',sys.argv[1],f'M{sec//60}')
    allx={}
    for side,d in(('BUY',d0),('SELL',flip(d0))):
        sg,nt=sigs(d,sec); o=d.open.to_numpy()
        if side=='BUY':
            cut=len(d)//3; e,_=sigs(d.iloc[:cut].reset_index(drop=True),sec); print('kelajakka qaramaslik testi:',all(sg[k].get(i)==v for k in sg for i,v in e[k].items()))
        print(side,'tegishlar',nt)
        for k in sg:
            x=trade(d,{i:v for i,v in sg[k].items() if o[i]-v[0]>=2},2); allx[side,k]=x; b=rnd(d,x,m=40)
            print(f' {k:2}',st(x),'| tasod %+.3f p=%.2f |'%(b.mean(),(b>=x.R.mean()).mean()),' '.join('%s:%+.2f(%d)'%(lo,y.R.mean() if len(y) else 0,len(y)) for lo,hi in((2004,2012),(2013,2018),(2019,2023),(2024,2026)) for y in[x[x.t.dt.year.between(lo,hi)]]),'| $%.1f'%x.r.median())
    for k in('A','B','C','D','D2'):
        x=pd.concat([allx['BUY',k].assign(side='buy'),allx['SELL',k].assign(side='sell')]).sort_values('t').reset_index(drop=True); print('IKKALASI',k,st(x),'xarajatsiz %+.3f'%(x.R+.4/x.r).mean())
        if k=='D' and sys.argv[1]=='A' and sec==300: x.to_csv('snr_trades.csv',index=False)
