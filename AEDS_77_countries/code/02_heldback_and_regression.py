import pandas as pd, numpy as np, pickle, warnings; warnings.filterwarnings('ignore')
import statsmodels.formula.api as smf; from scipy import stats
S=pd.read_pickle('scores.pkl'); exec(open('load.py').read()); del C
for v in ['Q3','Q4','Q5','Q6','Q7','Q8','Q27']: S[v]=D[v]
S=S[S.country.notna()]
CEIL,REQ=pickle.load(open('ceil.pkl','rb')); B=pd.read_pickle('B.pkl')
YS=75; core=['TS','LT','CS']
for k in core: S['hb_'+k]=np.where(S[k].isna(),np.nan,(S[k]<REQ[k][YS]).astype(float))
cc=S.dropna(subset=core+['LO']).copy(); cc['hb_any']=(cc[['hb_'+k for k in core]].sum(axis=1)>0).astype(int)
print('n core',len(cc),cc.country.nunique(),'held back any %',cc.hb_any.mean()*100, {k:cc['hb_'+k].mean()*100 for k in core})
print('LO mean held vs not', cc.groupby('hb_any').LO.agg(['mean','count']).round(1).to_dict())
# country readiness tercile: country mean of LT and CS (countries with >=20 cases)
cm=cc.groupby('country').agg(n=('LO','size'),LT=('LT','mean'),CS=('CS','mean'),hb=('hb_any','mean'))
cm=cm[cm.n>=20]; cm['ready']=(stats.zscore(cm.LT)+stats.zscore(cm.CS))/2
cm['grp']=pd.qcut(cm.ready,3,labels=['Low','Middle','High'])
cc=cc.merge(cm[['grp']],left_on='country',right_index=True,how='left')
cc['female']=(cc.Q8==2).astype(float).where(cc.Q8.isin([1,2]))
cc['fin_diff']=(cc.Q27>=4).astype(float).where(cc.Q27.notna())
cc['postgrad']=(cc.Q5>=2).astype(float).where(cc.Q5.notna())
cc['parttime']=(cc.Q4==2).astype(float).where(cc.Q4.notna())
cc['intl']=(cc.Q3==2).astype(float).where(cc.Q3.notna())
cc['field']=cc.Q6.map({1:'Arts&Hum',2:'Social',3:'Applied',4:'Natural'})
cc['IDN']=(cc.country=='Indonesia').astype(int)
rows=[]
def add(lbl,mask):
    g=cc[mask]; rows.append(dict(group=lbl,n=len(g),**{f'hb_{k}':g['hb_'+k].mean()*100 for k in core},hb_any=g.hb_any.mean()*100,LO=g.LO.mean()))
add('All',cc.index==cc.index)
for gname in ['Low','Middle','High']: add('Readiness '+gname,cc.grp==gname)
add('Indonesia',cc.IDN==1)
for v,lab in [('female','Female'),('fin_diff','Financial difficulty'),('postgrad','Postgraduate'),('parttime','Part-time'),('intl','International')]:
    add(lab+' = yes',cc[v]==1); add(lab+' = no',cc[v]==0)
for f in ['Arts&Hum','Social','Applied','Natural']: add('Field '+f,cc.field==f)
for v,lab in [('fin_diff','Financial difficulty')]:
    I=cc[cc.IDN==1]; 
    for val in (1,0): g=I[I[v]==val]; rows.append(dict(group=f'Indonesia: {lab}={val}',n=len(g),**{f'hb_{k}':g['hb_'+k].mean()*100 for k in core},hb_any=g.hb_any.mean()*100,LO=g.LO.mean()))
C_=pd.DataFrame(rows); print(C_.round(1).to_string())
# logistic: held back ~ characteristics + country FE ; cluster by country
m=cc.dropna(subset=['female','fin_diff','postgrad','parttime','intl','field','grp','country']).reset_index(drop=True); m=m[m.groupby('country').hb_any.transform('sum')>0].reset_index(drop=True)
fit=smf.logit('hb_any ~ female + fin_diff + postgrad + parttime + intl + C(field) + C(country)',data=m).fit(disp=0,cov_type='cluster',cov_kwds={'groups':pd.factorize(m.country)[0]})
L=pd.DataFrame({'OR':np.exp(fit.params),'lo':np.exp(fit.conf_int()[0]),'hi':np.exp(fit.conf_int()[1]),'p':fit.pvalues}).loc[lambda d:~d.index.str.contains('country')]
print('logit n',len(m)); print(L.round(3).to_string())
# country-level correlation: readiness vs d and held-back share
B2=B.merge(cm[['ready','hb']],left_on='country',right_index=True)
E=[]
for k in ['TS','LT','CS']:
    b=B2[B2.cond==k]; r1=stats.spearmanr(b.ready,b.d_sub_mean); r2=stats.spearmanr(b.mean_x,b.d_sub_mean)
    E.append(dict(cond=k,k=len(b),rho_ready_d=r1[0],p1=r1[1],rho_meanx_d=r2[0],p2=r2[1]))
r3=stats.spearmanr(cm.ready,cm.hb); E.append(dict(cond='hb_any vs readiness',k=len(cm),rho_ready_d=r3[0],p1=r3[1]))
E=pd.DataFrame(E); print(E.round(3).to_string())
# sufficiency: OLS with country FE, cluster SE, standardized, complete cases on all constructs
cons=['TS','AS','SCO','ACO','LT','CS','PAE','WOR','NAE']
full=S.dropna(subset=cons+['LO','country']).copy().reset_index(drop=True); z=full[cons+['LO']]; full[cons+['LO']]=(z-z.mean())/z.std()
f2=smf.ols('LO ~ '+'+'.join(cons)+' + C(country)',data=full).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(full.country)[0]})
I=full[full.country=='Indonesia']; f3=smf.ols('LO ~ '+'+'.join(cons),data=I).fit(cov_type='HC3')
Dd=pd.DataFrame({'beta_global':f2.params[cons],'p_global':f2.pvalues[cons],'beta_IDN':f3.params[cons],'p_IDN':f3.pvalues[cons]})
print('OLS n',len(full),full.country.nunique(),'R2',round(f2.rsquared,3),'IDN n',len(I),'R2',round(f3.rsquared,3)); print(Dd.round(3).to_string())
with pd.ExcelWriter('res_CDE.xlsx') as w:
    C_.to_excel(w,'C_heldback'); L.to_excel(w,'C_logit'); E.to_excel(w,'E_country_corr'); Dd.to_excel(w,'D_sufficiency'); cm.to_excel(w,'country_groups')
cc.to_pickle('cc.pkl')
