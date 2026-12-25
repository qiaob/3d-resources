"""D 走路：线性倒立摆规划重心，脚步逆解成关节角，再放进物理仿真，加简单的重心反馈"""
from sim import *
from scipy.linalg import solve_banded
from scipy.optimize import least_squares
DT=.004; HZ=.267
def plan(Ts,sl,n,sway,lift=16.,ds=.3,crouch=14.,soft=0.):
    """返回每 4 ms 的重心和两脚目标（mm）。soft：把抬脚曲线的拐角磨圆多少秒"""
    pre=1.2; T=pre*2+n*Ts; N=int(T/DT); foot={'L':np.zeros((N,3)),'R':np.zeros((N,3))}; px=np.zeros(N); pz=np.zeros(N); z={'L':0.,'R':0.}; side='L'
    for i in range(n):
        a=int((pre+i*Ts)/DT); b=int((pre+(i+1)*Ts)/DT); sw='R' if side=='L' else 'L'; st=sl*(1 if 0<i<n-1 else .5); tgt=z[side]+ (st if n-1>i else 0)
        d0=int((b-a)*ds/2); u=np.clip((np.arange(b-a)-d0)/(b-a-2*d0),0,1); s=u*u*(3-2*u); foot[sw][a:b,2]=z[sw]+(tgt-z[sw])*s; h=np.sin(np.pi*u); w=np.hanning(int(soft*250)+2)[1:-1] if soft else [1.]; foot[sw][a:b,1]=lift*np.convolve(np.pad(h,len(w)),w/np.sum(w),'same')[len(w):-len(w)]*((u>0)&(u<1)); foot[side][a:b,2]=z[side]; px[a:b]=(1 if side=='L' else -1)*48*sway; pz[a:b]=z[side]+5; z[sw]=tgt
        for q in'LR': foot[q][b:,2]=z[q]
        side=sw
    e=int((pre+n*Ts)/DT); s0=int(pre/DT); pz[:s0]=6; pz[e:]=(z['L']+z['R'])/2+6; k=max(3,int(ds*Ts/DT)); ker=np.ones(k)/k
    f=lambda p:np.convolve(np.pad(p,k,mode='edge'),ker,'same')[k:-k]; px,pz=f(px),f(pz); r=HZ/9.81/DT**2; A=np.zeros((3,N)); A[0,1:]=-r; A[1]=1+2*r; A[2,:-1]=-r; A[1,0]=A[1,-1]=1; A[0,1]=0; A[2,-2]=0
    return np.arange(N)*DT,solve_banded((1,1),A,px),solve_banded((1,1),A,pz),foot,crouch
def ik(cx,cz,foot,crouch):
    N=len(cx); st=5; Q={}
    for s,q in(('L',1),('R',-1)):
        x=np.array([0,0,-14,28,-14,0.]); lo,hi=M.lim(M.LEG,s); out=[]
        for i in range(0,N,st):
            pel=np.array([cx[i],POS['pelvis'][1]-crouch,cz[i]+10.9]); tp=np.array([POS[s+'foot'][0],POS[s+'foot'][1]+foot[s][i,1],foot[s][i,2]])
            def fn(v): K=M.fkc(v,M.LEG,s)[-1]; return np.r_[(K[1]-POS['pelvis']+pel-tp)/10,2*(K[0][:,1]-[0,1,0]),2*(K[0][:,2]-[0,0,1])]
            x=least_squares(fn,np.clip(x,lo+.1,hi-.1),bounds=(lo,hi),x_scale=20,max_nfev=12).x; out.append(x)
        Q[s]=np.array(out)
    return {k:np.array([np.interp(np.arange(N),np.arange(0,N,st),v[:,j]) for j in range(6)]).T for k,v in Q.items()}
def walk(a):
    C,W,Ts,sl,sway,fb,mass=a; n=14; t,cx,cz,ft,cr=plan(Ts,sl,n,sway); Q=ik(cx,cz,ft,cr); C={k:[(m*mass,c,s) for m,c,s in v] for k,v in C.items()}; s=Sim(C,W,fixed=False); k={n_:i for i,n_ in enumerate(s.names)}; base={'LarmA':15.,'RarmA':-15.,'Lforearm':-35.,'Rforearm':-35.}
    def des(i): q=dict(base); q.update({r+M.LEG[j]:Q[r][i,j] for r in'LR' for j in range(6)}); return q
    q0={n_:0. for n_ in s.all}; q0.update(des(0)); s.set(q0,(cx[0],POS['pelvis'][1]-cr+.5,cz[0]+10.9),(0,0,0,1)); P=s.m.body('pelvis').id; vx=np.gradient(cx,DT)/1000; vz=np.gradient(cz,DT)/1000; pc=None
    for i in range(len(t)):
        q=np.zeros(len(s.names)); [q.__setitem__(k[a_],v) for a_,v in des(i).items()]; cm=s.d.subtree_com[P].copy(); v=(cm-pc)/DT if pc is not None else np.zeros(3); pc=cm; ex=cm[0]-cx[i]/1000; ez=cm[2]-cz[i]/1000; dx=v[0]-vx[i]; dz=v[2]-vz[i]
        gz=np.clip(fb*np.degrees(ez*4.+dz*.5),-14,14); gx=np.clip(fb*np.degrees(ex*2.5+dx*.35),-9,9)
        for r in'LR':
            if ft[r][i,1]<1: q[k[r+'ankle']]+=gz; q[k[r+'foot']]-=gx
        s.step(q,4)
        if s.d.body('pelvis').xpos[1]<.2: return Ts,sl,sway,fb,mass,t[i],False,0,0,''
    T_=np.abs(np.array(s.T))/s.lim; leg=[i for i,n_ in enumerate(s.names) if n_[1:] in M.LEG]; r=np.sqrt((T_[300:-300]**2).mean(0)); j=leg[int(r[leg].argmax())]; return Ts,sl,sway,fb,mass,t[-1],True,s.d.body('pelvis').xpos[2]*1000,r[j],s.names[j]
if __name__=='__main__':
    C,W=comps(); J=[(C,W,Ts,sl,sw,fb,1.) for sl in(0,20,40) for Ts in(.35,.5,.7) for sw in(.75,.95,1.15) for fb in(.5,1.)]
    with Pool(3) as p:
        for r in p.imap_unordered(walk,J): print('步时%.2f 步长%2d 摆幅%.2f 反馈%.1f 重量×%.1f：'%r[:5],'走完 前进 %.0f mm 腿部持续扭矩 %s %.0f%%'%(r[7],r[9],100*r[8]) if r[6] else '%.1f 秒摔倒'%r[5],flush=True)
