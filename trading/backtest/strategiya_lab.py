"""Strategiya laboratoriyasi, XAUUSD, TP=2R. Tanlov: 2006-2018. Yakuniy tekshiruv: 2019-2026 (faqat g'olib, bir marta).
Umumiy trend filtri: yopilgan D1 da close>EMA50 va EMA20>EMA50 (buy); sell - oyna aksi.
S1 Pullback : low <= pastki Bollinger(20,2) yoki EMA50 oxirgi 5 shamda; MACD hist o'sdi; tasdiq shami (engulfing/pin) yoki close>oldingi high.
S2 Squeeze  : Bollinger kengligi oxirgi 100 shamning eng tor 25% ida (oxirgi 5 sham ichida); close>yuqori band; MACD hist>0.
S3 Sweep    : (ICT/SNR) low oxirgi 20 shamning past nuqtasini teshdi, close undan yuqorida qaytdi; MACD hist oldingidan yuqori.
S4 BOS      : close oxirgi 20 shamning high'idan yuqorida; EMA20>EMA50 (shu TF); MACD hist>0.
SL: kirishdan k*ATR(14), k=1.5 yoki 2.5. Xarajat $0.40 + buy uchun svop yiliga 5%."""
from snr_smc import *
ema=lambda s,n:s.ewm(span=n,adjust=False).mean()
def feats(H):
    c=H.close; H=H.copy(); H['e20'],H['e50']=ema(c,20),ema(c,50); m=ema(c,12)-ema(c,26); H['mh']=m-ema(m,9)
    b,s=c.rolling(20).mean(),c.rolling(20).std(); H['bu'],H['bl']=b+2*s,b-2*s; H['cf']=conf(H)
    w=s/H.atr; H['sq']=(w<=w.rolling(100).quantile(.25)).rolling(5).max().shift().fillna(0)>0; return H
def build(d,sec):
    H=feats(rs(d,sec)); D=rs(d,86400); D['up']=(D.close>ema(D.close,50))&(ema(D.close,20)>ema(D.close,50))
    # kun yopilgandan keyingina ma'lum: time+86400 <= sham yopilishi
    j=np.searchsorted(D.time.to_numpy()+86400,H.time.to_numpy()+sec,side='right')-1
    up=np.where(j>=60,D.up.to_numpy()[np.maximum(j,0)],False)
    c,h,l,mh=H.close,H.high,H.low,H.mh; hh,ll=h.rolling(20).max().shift(),l.rolling(20).min().shift()
    S={'S1':((l<=H.bl)|(l<=H.e50)).rolling(5).max().astype(bool)&(mh>mh.shift())&(H.cf|(c>h.shift()))&(c>H.open),
       'S2':H.sq&(c>H.bu)&(mh>0),'S3':(l<ll)&(c>ll)&(mh>mh.shift())&(c>H.open),'S4':(c>hh)&(H.e20>H.e50)&(mh>0)}
    t=d.time.to_numpy(); en=np.searchsorted(t,H.time.to_numpy()+sec)
    return H,{k:np.flatnonzero(v.to_numpy()&up&(np.arange(len(H))>200)&(en<len(d)-5)) for k,v in S.items()},en
def go(d,H,idx,en,k,sell,rr=2):
    o=d.open.to_numpy(); a=H.atr.to_numpy(); x=trade(d,{en[i]:(o[en[i]]-k*a[i],0,en[i]-1) for i in idx if k*a[i]>=2},rr)
    if not sell and len(x): x['R']-=x.e*.05*(x.bars*900/86400*1.4)/365/x.r
    return x
def main(src):
    d0=rs(loadA5() if src=='A' else loadB5(),900); sides=[(d0,False),(flip(d0),True)]; res=[]
    for sec in(3600,14400):
        B=[(d,)+build(d,sec)+(s,) for d,s in sides]
        for S in('S1','S2','S3','S4'):
            for k in(1.5,2.5):
                X=[go(d,H,sg[S],en,k,s).assign(sell=s) for d,H,sg,en,s in B]; res.append(((sec//3600,S,k),X))
    return d0,res
sp=lambda x,a,b:x[x.t.dt.year.between(a,b)]
if __name__=='__main__':
    src=sys.argv[1]; d0,res=main(src)
    print('=== TANLOV 2006-2018',src)
    for key,X in res:
        tr=[sp(x,2006,2018) for x in X]; a=pd.concat(tr).sort_values('t'); print(key,st(a),'t=%.2f'%(a.R.mean()/a.R.std()*len(a)**.5),'| buy %+.3f sell %+.3f'%(tr[0].R.mean(),tr[1].R.mean()))
