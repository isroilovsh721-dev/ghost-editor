from strategiya_lab import *
src=sys.argv[1]; d0=rs(loadA5() if src=='A' else loadB5(),900); X=[];Z=[];out=['=== YAKUNIY '+src]
for d,s in((d0,False),(flip(d0),True)):
    H,sg,en=build(d,14400); x=go(d,H,sg['S2'],en,1.5,s).assign(side='sell' if s else 'buy'); X.append(x)
    y=sp(x,2019,2026); b=rnd(d,y,m=200); out.append(f"{'SELL' if s else 'BUY '} 2019-2026 {st(y)} | tasodifiy {b.mean():+.3f} p={(b>=y.R.mean()).mean():.2f}")
    # kelajakka qaramaslik: D1/H4 indikatorlar kesilgan ma'lumotda bir xilmi
    c=len(d)//2; H2,s2,e2=build(d.iloc[:c].reset_index(drop=True),14400); w=s2['S2'][s2['S2']<len(H2)-5]; out.append('   prefix test %s'%np.array_equal(w,sg['S2'][sg['S2']<len(H2)-5]))
a=pd.concat(X).sort_values('t'); a['e']=a.e.abs()
out.append('IKKALASI 2019-2026 '+st(sp(a,2019,2026))); out.append('IKKALASI hammasi   '+st(a))
out.append(a.groupby(a.t.dt.year).R.agg(['size','sum']).round(1).T.to_string()); out.append('median stop $%.1f (2024+: $%.1f), ushlash %.0f soat'%(a.r.median(),sp(a,2024,2026).r.median(),a.bars.median()/4))
if src=='A': a.drop(columns=['i','ratr']).to_csv('squeeze.csv',index=False)
print('\n'.join(out))
