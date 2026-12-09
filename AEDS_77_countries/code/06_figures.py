import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B=pd.read_pickle('B.pkl'); C=pd.read_excel('res_CDE.xlsx','C_heldback',index_col=0)
fig,ax=plt.subplots(1,3,figsize=(13,8),sharex=True)
names={'TS':'Teacher support','LT':'Technology access','CS':'Computer skills'}
for a,k in zip(ax,['TS','LT','CS']):
    b=B[B.cond==k].sort_values('d_sub_mean'); y=np.arange(len(b))
    col=['#c0392b' if c=='Indonesia' else '#34495e' for c in b.country]
    a.hlines(y,b.lo,b.hi,color=col,lw=1.2); a.scatter(b.d_sub_mean,y,color=col,s=18,zorder=3)
    a.set_yticks(y); a.set_yticklabels(b.country.str.replace('United States of America','USA').str.replace('United Arab Emirates','UAE').str.replace('Bosnia and Herzegovina','Bosnia & Herz.'),fontsize=7)
    a.set_title(names[k],fontsize=10); a.axvline(0.1,ls=':',color='grey'); a.set_xlabel('NCA effect size d (n = 100 subsamples)')
plt.tight_layout(); plt.savefig('Fig_country_d.png',dpi=300); plt.savefig('Fig_country_d.tiff',dpi=300)
g=C[C.group.isin(['Readiness Low','Readiness Middle','Readiness High','Indonesia','Financial difficulty = yes','Financial difficulty = no','Postgraduate = no','Postgraduate = yes','Female = yes','Female = no'])]
fig,a=plt.subplots(figsize=(7,4)); a.barh(g.group[::-1],g.hb_any[::-1],color=['#c0392b' if x=='Indonesia' else '#34495e' for x in g.group[::-1]])
for i,v in enumerate(g.hb_any[::-1]): a.text(v+0.3,i,f'{v:.1f}%',va='center',fontsize=8)
a.set_xlim(0,g.hb_any.max()*1.15); a.set_xlabel('% students below the minimum level of teacher support, technology access\nor computer skills needed for a good learning outcome (LO ≥ 75)'); plt.tight_layout(); plt.savefig('Fig_heldback.png',dpi=300); plt.savefig('Fig_heldback.tiff',dpi=300)
