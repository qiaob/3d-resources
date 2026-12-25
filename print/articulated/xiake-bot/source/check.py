"""整机几何检查：check.py zero | sweep <组>。用真实舵机外形；同一对零件只报最大重叠"""
import sys,time,itertools,numpy as np,bot as B,parts as Q
from manifold3d import Manifold
IDX={'x':0,'y':1,'z':2}; PR,_=Q.load(); SOLID={k:(Q.T[k][0],m) for k,m in PR.items()}; SOLID.update({'#'+n:(B.ST[n][0],B.real(n)) for n in B.ST})
def mat(a,d,o): t=np.radians(d); c,s=np.cos(t),np.sin(t); i=IDX[a]; j,k=(i+1)%3,(i+2)%3; R=np.eye(3); R[j,j]=R[k,k]=c; R[j,k]=-s; R[k,j]=s; M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.array(o)-R@np.array(o); return M
def fk(q):
    G={}
    for n,p,o,a,lo,hi in B.JOINTS: M=mat(a,q.get(n,0),o) if a else np.eye(4); G[n]=G[p]@M if p else M
    return G
def pairs(S,skip,tol): 
    ks=list(S); bb={k:np.array(m.bounding_box()) for k,m in S.items()}; out={}
    for a,b in itertools.combinations(ks,2):
        if skip(a,b) or (bb[a][:3]>=bb[b][3:]).any() or (bb[b][:3]>=bb[a][3:]).any(): continue
        v=(S[a]^S[b]).volume()
        if v>tol: out[a,b]=v
    return out
ln=lambda k:SOLID[k][0]
def zero():
    g=fk({'LarmA':10,'RarmA':-10}); r=pairs({k:m.transform(g[l][:3]) for k,(l,m) in SOLID.items() if l[0]!='R'},lambda a,b:a[0]==b[0]=='#',.3); print('站姿重叠',{k:round(v,1) for k,v in sorted(r.items(),key=lambda x:-x[1])})
G={'hip':(['pelvis','LhipA','LhipB','Lthigh'],['LhipA','LhipB','Lthigh']),'leg':(['LhipB','Lthigh','Lshin'],['Lthigh','Lshin']),'ankle':(['Lthigh','Lshin','Lankle','Lfoot'],['Lshin','Lankle','Lfoot']),'neck':(['torso','neck','head'],['neck','head']),'waist':(['pelvis','torso','LhipA'],['torso','LhipA']),'sho':(['torso','Rshoulder','RarmA'],['Rshoulder','RarmA'])}
def sweep(g,part=0,of=1,simp=.03):
    L,J=G[g]; S0={k:(l,m.simplify(simp)) for k,(l,m) in SOLID.items() if l in L}; n={'hip':(3,5,7),'leg':(6,7),'ankle':(4,5,5),'neck':(5,5),'waist':(7,3),'sho':(9,5)}[g]; ax=[np.linspace(B.JD[j][4],B.JD[j][5],k) for j,k in zip(J,n)]; R={}; PO={}; T=time.time(); N=0
    for c in list(itertools.product(*ax))[part::of]:
        q=dict(zip(J,c)); Gm=fk(q); r=pairs({k:m.transform(Gm[l][:3]) for k,(l,m) in S0.items()},lambda a,b:ln(a)==ln(b),1.5); N+=1
        for k,v in r.items():
            if v>R.get(k,0): R[k]=v; PO[k]=tuple(np.round(c).astype(int))
    print(g,part,'姿势',N,'%.0fs'%(time.time()-T)); [print('  ',k,'%.0f mm3'%v,dict(zip(J,PO[k]))) for k,v in sorted(R.items(),key=lambda x:-x[1])[:14]]
if __name__=='__main__': zero() if sys.argv[1]=='zero' else sweep(sys.argv[2],*map(int,sys.argv[3:5]))
