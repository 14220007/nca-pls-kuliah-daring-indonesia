import pandas as pd,numpy as np,pickle,warnings; warnings.filterwarnings('ignore')
from scipy import stats
exec(open('nca.py').read())
S=pd.read_pickle('scores.pkl'); S=S[S.country.notna()]; rng=np.random.default_rng(11)
ctr=S.country.unique()
# 1 cluster bootstrap CI pooled d + achieved accuracy
out=[]
for k in ['TS','AS','SCO','ACO','LT','CS','PAE','WOR','NAE']:
    m=S[[k,'LO','country']].dropna(); g={c:v for c,v in m.groupby('country')}; cs=list(g)
    d0,_,_,rem=nca(m[k].values,m.LO.values,0.99); bs=[]
    for _ in range(200):
        b=pd.concat([g[c] for c in rng.choice(cs,len(cs))]); bs.append(nca(b[k].values,b.LO.values,0.99)[0])
    out.append(dict(cond=k,d=d0,lo=np.percentile(bs,2.5),hi=np.percentile(bs,97.5),acc_achieved=100-rem*100))
P=pd.DataFrame(out); print(P.round(3).to_string())
# 2 held-back share CIs (country-cluster bootstrap) by readiness group
cc=pd.read_pickle('cc.pkl'); cc=cc[cc.country.notna()]
res=[]
for lab,sub in [('All',cc)]+[(g,cc[cc.grp==g]) for g in ['Low','Middle','High']]+[('TS-only All',cc)]:
    gg={c:v for c,v in sub.groupby('country')}; cs=list(gg); col='hb_TS' if lab.startswith('TS') else 'hb_any'
    bs=[pd.concat([gg[c] for c in rng.choice(cs,len(cs))])[col].mean()*100 for _ in range(1000)]
    res.append(dict(group=lab,share=sub[col].mean()*100,lo=np.percentile(bs,2.5),hi=np.percentile(bs,97.5)))
for g in ['Low','Middle','High']:
    sub=cc[cc.grp==g]; gg={c:v for c,v in sub.groupby('country')}; cs=list(gg)
    bs=[pd.concat([gg[c] for c in rng.choice(cs,len(cs))]).hb_TS.mean()*100 for _ in range(1000)]
    res.append(dict(group='TS '+g,share=sub.hb_TS.mean()*100,lo=np.percentile(bs,2.5),hi=np.percentile(bs,97.5)))
I=cc[cc.country=='Indonesia']; k=I.hb_any.sum(); n=len(I); ci=stats.binomtest(int(k),n).proportion_ci()
res.append(dict(group='Indonesia',share=k/n*100,lo=ci.low*100,hi=ci.high*100))
for c in ['hb_CS']:
    k=I[c].sum(); ci=stats.binomtest(int(k),n).proportion_ci(); res.append(dict(group='Indonesia CS',share=k/n*100,lo=ci.low*100,hi=ci.high*100))
R=pd.DataFrame(res); print(R.round(1).to_string())
# Indonesia fin diff test
t=pd.crosstab(I.fin_diff,I.hb_any); print(t); print('fisher',stats.fisher_exact(t.values))
# TS held-back across readiness: chi-square
t2=pd.crosstab(cc.grp,cc.hb_TS); print(stats.chi2_contingency(t2)[:2])
# 3 Spearman CIs (Fisher z)
def fz(r,n): z=np.arctanh(r); se=1/np.sqrt(n-3); return np.tanh(z-1.96*se),np.tanh(z+1.96*se)
for r,n in [(-0.382,30),(0.562,32),(0.658,32),(-0.823,55)]: print(r,n,np.round(fz(r,n),2))
# 4 VIF for regression
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
cons=['TS','AS','SCO','ACO','LT','CS','PAE','WOR','NAE']; F=S.dropna(subset=cons+['LO'])
X=np.c_[np.ones(len(F)),F[cons].values]; print('VIF',{c:round(vif(X,i+1),2) for i,c in enumerate(cons)})
# 5 missingness: Q9 branching
exec(open('load.py').read())
print('Q9 dist',D.Q9.value_counts(dropna=False).to_dict())
P.to_excel('res_pooled_ci.xlsx'); R.to_excel('res_heldback_ci.xlsx')
