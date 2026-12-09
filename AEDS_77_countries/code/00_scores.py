# Construct scores (item means rescaled to 0-100); WOR and NAE reversed.
import pandas as pd
exec(open('load.py').read())
S={k:(D[v].mean(axis=1, skipna=False)-1)/4*100 for k,v in C.items()}
for k in ['WOR','NAE']: S[k]=100-S[k]
S=pd.DataFrame(S); S['country']=D.Q1
S.to_pickle('scores.pkl'); print(S.shape)
