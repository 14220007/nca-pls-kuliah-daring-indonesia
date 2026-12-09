import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
exec(open('load.py').read()); exec(open('nca.py').read())
S=pd.read_pickle('scores.pkl'); S=S[S.country.notna()]
for v in ['Q4','Q5','Q6','Q7','Q8','Q27','Q3']: S[v]=D[v]
CONDS=['TS','AS','SCO','ACO','LT','CS','PAE','WOR','NAE']; rng=np.random.default_rng(2026)
out={}
# A pooled
rows=[]
for k in CONDS:
    m=S[[k,'LO']].dropna(); x,y=m[k].values,m.LO.values
    d100=nca(x,y,1.0)[0]; d95=nca(x,y,0.95)[0]; d,p=perm_p(x,y,0.99,nperm=200)
    rows.append(dict(cond=k,n=len(m),countries=S.loc[m.index,'country'].nunique(),d_100=d100,d_99=d,p_99=p,d_95=d95))
A=pd.DataFrame(rows); out['A_pooled']=A; print(A.round(3).to_string())
# pooled ceilings (acc .99) for bottlenecks
CEIL={k:nca(S[[k,'LO']].dropna()[k].values,S[[k,'LO']].dropna().LO.values,0.99)[1:3] for k in CONDS}
REQ={k:{ys:required(*CEIL[k],ys) for ys in (50,60,70,75,80)} for k in CONDS}
out['A_required']=pd.DataFrame(REQ).T; print(out['A_required'])
# B per country, equal-n subsampling n=100
rows=[]
N0=100
for ctry,g in S.groupby('country'):
    for k in ['TS','LT','CS','ACO','AS','PAE']:
        m=g[[k,'LO']].dropna()
        if len(m)<N0: continue
        x,y=m[k].values,m.LO.values
        ds=[nca(x[i],y[i],1.0)[0] for i in (rng.choice(len(m),N0,replace=False) for _ in range(200))]
        rows.append(dict(country=ctry,cond=k,n=len(m),d_full99=nca(x,y,0.99)[0],d_sub_mean=np.mean(ds),lo=np.percentile(ds,2.5),hi=np.percentile(ds,97.5),mean_x=x.mean(),mean_LO=y.mean()))
B=pd.DataFrame(rows); out['B_country']=B
print(B.groupby('cond').country.count())
for k in ['TS','LT','CS']:
    b=B[B.cond==k].sort_values('d_sub_mean',ascending=False).reset_index(drop=True)
    r=b.index[b.country=='Indonesia']; print(k,'rank IDN',(r+1).tolist(),'of',len(b)); print(b[['country','n','d_sub_mean','lo','hi','mean_x']].round(3).head(8).to_string())
out['B_country'].to_pickle('B.pkl')
import pickle; pickle.dump((CEIL,REQ),open('ceil.pkl','wb'))
with pd.ExcelWriter('res_AB.xlsx') as w:
    for k,v in out.items(): v.to_excel(w,sheet_name=k)
