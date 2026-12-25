"""每个关节转过整个行程，查干涉；真实舵机外形和插头都算"""
import armp as A,numpy as np,sys
from multiprocessing import Pool
P=A.build(); S={**A.servos(),**A.plugs()}; O={**{k:(A.ON[k],m) for k,m in P.items() if k!='sword'},**S}
def down(j):
    r=[j]
    for n,v in A.J.items():
        if v[0] in r: r.append(n)
    return r
def pose(q): G=A.fk(q); return {k:m.transform(G[j][:3]) for k,(j,m) in O.items()}
def test(a):
    j,v,q0=a; q={**q0,j:v}; if_=set(down(j)); X=pose(q); mv=[k for k,(jj,_) in O.items() if jj in if_]; st=[k for k,(jj,_) in O.items() if jj not in if_]; bb={k:np.array(m.bounding_box()) for k,m in X.items()}; out=[]
    for x in mv:
        for y in st:
            if (bb[x][:3]>bb[y][3:]).any() or (bb[y][:3]>bb[x][3:]).any(): continue
            w=(X[x]^X[y]).volume()
            if w>1.5: out.append((x,y,round(w)))
    return j,v,out
FL={n+k:v for n in A.FZ for k,v in(('_1',90),('_2',95))}
if __name__=='__main__':
    T=[]
    for j,(p,o,a,lo,hi) in A.J.items():
        if a: T+=[(j,v,{'armA':-12} if j!='armA' else {}) for v in np.linspace(lo,hi,13)]
    T+=[('th',v,FL) for v in np.linspace(-10,85,6)]+[('hand',v,{'armA':-12,**FL}) for v in(-18,20,65)]
    with Pool(3) as p: R=p.map(test,T,2)
    D={}
    for (j,v,o),t in zip(R,T):
        for x,y,w in o: D.setdefault((j,x,y,len(t[2])>2),[]).append((round(float(v)),w))
    for k,v in D.items(): print(k,v)
    print('检查姿势',len(T),'有干涉的组合',len(D))
