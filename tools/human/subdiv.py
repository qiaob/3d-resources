"""Catmull-Clark 细分：结果是固定的稀疏矩阵，位置、权重、变形共用。"""
import numpy as np
from scipy.sparse import coo_matrix
def subdivide(n,F,M,UV):
    E={}; ef=[]
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):
            k=(min(a,b),max(a,b))
            if k not in E: E[k]=len(E); ef.append([])
            ef[E[k]].append(i)
    bad=[k for k,e in E.items() if len(ef[e])!=2]; assert not bad,f'{len(bad)} 条边不封闭 {bad[:6]}'
    ne=len(E); r,c,v=[],[],[]
    def put(i,d):
        for a,x in d.items(): r.append(i);c.append(a);v.append(x)
    fp=[{a:1/len(f) for a in f} for f in F]
    def add(d,o,k):
        for a,x in o.items(): d[a]=d.get(a,0)+x*k
    ed={}
    for (a,b),e in E.items():
        d={a:.25,b:.25}
        for f in ef[e]: add(d,fp[f],.25)
        ed[e]=d
    vf=[[] for _ in range(n)]; ve=[[] for _ in range(n)]
    for i,f in enumerate(F):
        for a in f: vf[a].append(i)
    for (a,b),e in E.items(): ve[a].append(b);ve[b].append(a)
    for a in range(n):
        k=len(ve[a])
        if not k: put(a,{a:1}); continue  # 洞里没用到的点
        d={a:(k-3)/k+1/k}
        for f in vf[a]: add(d,fp[f],1/k/len(vf[a]))
        for b in ve[a]: d[b]=d.get(b,0)+1/k/k
        put(a,d)
    for e in range(ne): put(n+e,ed[e])
    for i in range(len(F)): put(n+ne+i,fp[i])
    S=coo_matrix((v,(r,c)),shape=(n+ne+len(F),n)).tocsr(); nf,nm,nu=[],[],[]
    for i,f in enumerate(F):
        u=np.array(UV[i]); cu=u.mean(0); L=len(f)
        for q in range(L):
            a,b,p=f[q],f[(q+1)%L],f[q-1]; nf.append((a,n+E[min(a,b),max(a,b)],n+ne+i,n+E[min(a,p),max(a,p)])); nm.append(M[i]); nu.append([tuple(u[q]),tuple((u[q]+u[(q+1)%L])/2),tuple(cu),tuple((u[q]+u[q-1])/2)])
    return S,nf,nm,nu,E
