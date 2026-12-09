import pandas as pd,numpy as np,pickle
exec(open('load.py').read()); exec(open('nca.py').read())
S=pd.read_pickle('scores.pkl'); S=S[S.country.notna()]; rng=np.random.default_rng(7)
def alpha(df):
    df=df.dropna(); k=df.shape[1]; return k/(k-1)*(1-df.var().sum()/df.sum(axis=1).var())
print('alpha global / IDN')
for k,v in C.items(): print(k, round(alpha(D[v]),3), round(alpha(D.loc[D.Q1=='Indonesia',v]),3), D[v].notna().all(axis=1).sum())
# sample characteristics of union sample (anyone with LO + >=1 condition)
u=S.LO.notna() & S[['TS','LT','CS']].notna().any(axis=1) & S.country.notna()
X=D.loc[u[u].index]; print('analytic n',u.sum(), X.Q1.nunique())
print('female',(X.Q8==2).mean(), 'bachelor',(X.Q5==1).mean(),'age',X.Q7.mean(),X.Q7.std(),'fin diff',(X.Q27>=4).mean(),(X.Q27.notna()).mean())
print(X.Q6.value_counts(normalize=True).round(3).to_dict())
# Indonesia d (acc .99 and 1.0) with permutation
I=S[S.country=='Indonesia']
for k in ['TS','AS','SCO','ACO','LT','CS','PAE','WOR','NAE']:
    m=I[[k,'LO']].dropna(); d,p=perm_p(m[k].values,m.LO.values,0.99,500); print('IDN',k,len(m),round(nca(m[k].values,m.LO.values,1.0)[0],3),round(d,3),round(p,3))
# group-level equal-n (n=300) d
cm=pd.read_excel('res_CDE.xlsx','country_groups',index_col=0)
print(cm.groupby('grp').size(), {g:sorted(cm[cm.grp==g].index)[:40] for g in ['Low','Middle','High']})
S2=S.merge(cm[['grp']],left_on='country',right_index=True,how='left')
rows=[]
for g in ['Low','Middle','High']:
    for k in ['TS','LT','CS']:
        m=S2[S2.grp==g][[k,'LO']].dropna(); x,y=m[k].values,m.LO.values
        ds=[nca(x[i],y[i],0.99)[0] for i in (rng.choice(len(m),300,replace=False) for _ in range(200))]
        rows.append(dict(grp=g,cond=k,n=len(m),d_full=nca(x,y,0.99)[0],d300=np.mean(ds),lo=np.percentile(ds,2.5),hi=np.percentile(ds,97.5)))
m=I; 
for k in ['TS','LT','CS']:
    mm=I[[k,'LO']].dropna(); x,y=mm[k].values,mm.LO.values
    ds=[nca(x[i],y[i],0.99)[0] for i in (rng.choice(len(mm),300,replace=False) for _ in range(200))]
    rows.append(dict(grp='Indonesia',cond=k,n=len(mm),d_full=nca(x,y,0.99)[0],d300=np.mean(ds),lo=np.percentile(ds,2.5),hi=np.percentile(ds,97.5)))
G=pd.DataFrame(rows); print(G.round(3).to_string()); G.to_excel('res_groups_equaln.xlsx')
