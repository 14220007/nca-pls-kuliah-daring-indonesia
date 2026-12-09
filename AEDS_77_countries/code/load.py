import pandas as pd, numpy as np
import os
D=pd.read_csv(os.environ.get("GSS_DATA","../data/final dataset 1st wave.csv"),sep=';',encoding='utf-8-sig',low_memory=False)
C={'TS':['Q16b','Q16c','Q16d','Q16e'],'AS':['Q19b','Q19c','Q19d','Q19f','Q19g','Q19h','Q19i'],
'SCO':['Q10a','Q12a'],'ACO':['Q10d','Q12d','Q10e','Q12e'],'LT':['Q21c','Q21d','Q21f','Q21g'],
'CS':['Q22a','Q22b','Q22c','Q22d','Q22e','Q22f','Q22g'],'WOR':['Q26d','Q26e','Q26g'],
'PAE':['Q25a','Q25b','Q25c'],'NAE':['Q25d','Q25e','Q25f','Q25i'],'LO':['Q20b','Q20d','Q20e']}
items=sum(C.values(),[])
for c in items: D[c]=pd.to_numeric(D[c],errors='coerce')
