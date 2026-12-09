import pandas as pd,numpy as np,pickle
exec(open('nca.py').read()); S=pd.read_pickle('scores.pkl'); S=S[S.country.notna()]; core=['TS','LT','CS']
cc=S.dropna(subset=core+['LO']).copy()
cm=pd.read_excel('res_CDE.xlsx','country_groups',index_col=0); cc=cc.merge(cm[['grp']],left_on='country',right_index=True,how='left')
rows=[]
for acc in (0.995,0.99,0.98):
    ce={k:nca(S[[k,'LO']].dropna()[k].values,S[[k,'LO']].dropna().LO.values,acc)[1:3] for k in core}
    for ys in (70,75,80):
        hb=np.zeros(len(cc),bool)
        for k in core: hb|=cc[k].values<required(*ce[k],ys)
        r=dict(acc=acc,LO_target=ys,all=hb.mean()*100)
        for g in ['Low','Middle','High']: r[g]=hb[cc.grp.values==g].mean()*100
        r['Indonesia']=hb[cc.country.values=='Indonesia'].mean()*100; rows.append(r)
R=pd.DataFrame(rows); print(R.round(1).to_string()); R.to_excel('res_robust.xlsx')
