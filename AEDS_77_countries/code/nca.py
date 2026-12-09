import numpy as np
def _cells(x,y):
    xy=np.round(np.c_[x,y],6); u,cnt=np.unique(xy,axis=0,return_counts=True); return u,cnt
def _d_cells(u,cnt,mask,x0,x1,y0,y1):
    uu=u[mask]; ux=np.unique(uu[:,0]); 
    run=-np.inf; c=[]
    for v in ux:
        run=max(run,uu[uu[:,0]==v,1].max()); c.append(run)
    c=np.array(c); edges=np.append(ux,x1)
    # region left of first observed x (if peeled) counts as ceiling zone at height y0
    area=np.sum((y1-np.minimum(c,y1))*np.diff(edges)) + (ux[0]-x0)*(y1-y0)
    return area/((x1-x0)*(y1-y0)), ux, c
def nca(x,y,acc=0.99):
    """CE-FDH with accuracy >= acc via greedy peeling of ceiling-defining cells. Returns d, ceiling (ux,c)."""
    x=np.asarray(x,float); y=np.asarray(y,float); n=len(x)
    x0,x1,y0,y1=x.min(),x.max(),y.min(),y.max()
    u,cnt=_cells(x,y); mask=np.ones(len(u),bool); budget=int(np.floor((1-acc)*n)); removed=0
    d,ux,c=_d_cells(u,cnt,mask,x0,x1,y0,y1)
    while True:
        # peers: cells lying on ceiling where ceiling steps up
        best=None
        cand=np.where(mask)[0]
        # peer cells: for each cell, is it the max y among cells with x<=its x and strictly greater than previous?
        uu=u[cand]; order=np.lexsort((-uu[:,1],uu[:,0])); run=-np.inf; peers=[]
        for j in order:
            if uu[j,1]>run: peers.append(cand[j]); run=uu[j,1]
        for p in peers:
            if removed+cnt[p]>budget: continue
            m2=mask.copy(); m2[p]=False
            if m2.sum()==0: continue
            d2,_,_=_d_cells(u,cnt,m2,x0,x1,y0,y1)
            gain=(d2-d)/cnt[p]
            if gain>1e-12 and (best is None or gain>best[0]): best=(gain,p,d2)
        if best is None: break
        mask[best[1]]=False; removed+=cnt[best[1]]; d=best[2]
    d,ux,c=_d_cells(u,cnt,mask,x0,x1,y0,y1)
    return d,ux,c,removed/n
def required(ux,c,ystar):
    ok=np.where(c>=ystar)[0]; return ux[ok[0]] if len(ok) else np.inf
def bottleneck(x,ux,c,ystar):
    r=required(ux,c,ystar); return r, float(np.mean(np.asarray(x)<r)*100)
def perm_p(x,y,acc=0.99,nperm=200,seed=2026):
    rng=np.random.default_rng(seed); d0=nca(x,y,acc)[0]
    k=sum(nca(x,rng.permutation(y),acc)[0]>=d0 for _ in range(nperm)); return d0,(k+1)/(nperm+1)
