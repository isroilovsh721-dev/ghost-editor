from h1_m5_kirish import *
nm=sys.argv[1]; sec=int(sys.argv[2]); D=loadA5() if nm=='A' else loadB5()
d=D if sec==300 else rs(D,sec); sg=signals(d,sec); out=[f'=== {nm} M{sec//60}']
x=trade(d,sg,2); out.append(f'min r {x.r.min():.2f}, r<1: {(x.r<1).sum()}, R<-1.5: {(x.R<-1.5).sum()}, eng yomon {x.R.min():.1f}; cost/r median {(.4/x.r).median():.1%}')
sf={i:v for i,v in sg.items() if d.open[i]-v[0]>=2}
out.append('stop>=$2, 2R: '+st(trade(d,sf,2)))
for rr in(3,5):
    x=trade(d,sf,rr); b=rnd(d,x,m=100)
    out.append(f'stop>=$2, {rr}R: {st(x)}\n   tasodifiy {b.mean():+.3f} [{np.quantile(b,.025):+.3f},{np.quantile(b,.975):+.3f}] p={(b>=x.R.mean()).mean():.2f} | '+' '.join(f'{lo}-{hi}: {y.R.mean():+.2f} (n{len(y)})' for lo,hi in((2004,2012),(2013,2018),(2019,2023),(2024,2026)) for y in[x[x.t.dt.year.between(lo,hi)]]))
    if rr==5:
        for c in(.2,.6): out.append(f'   cost {c}: '+st(trade(d,sf,rr,c)))
        out.append('   SELL: '+st(trade(flip(d),{i:v for i,v in signals(flip(d),sec).items() if -d.close[i-1]-v[0]>=2},rr)))
        out.append(f'   eng yaxshi 10 savdosiz jami {x.R.sort_values()[:-10].sum():+.0f}R; median ushlash {x.bars.median()*sec/3600:.0f} soat')
print('\n'.join(out))
