"""压力测试：把真机上会有的毛病加进走路仿真"""
from t_walk import *
import sim as SM_
def power(s,q):
    e=np.radians(q)-s.d.qpos[s.qa]; w=s.d.qvel[s.va]; V=s.U*np.clip(np.degrees(e)/s.err,-1,1); I=np.clip((V-s.kt*w)/s.R,-s.lim/s.kt,s.lim/s.kt); return max(0,float((V*I).sum()))
def gait(Ts,sl,n,lift,ds,crouch,soft,sway):
    """规划一次步态：时间、重心、脚步和关节角。结果缓存，各种子共用"""
    import hashlib,os; f='/out/gait-%s.pkl'%hashlib.md5(repr((Ts,sl,n,lift,ds,crouch,soft,sway,M.lim(M.LEG,'L')[1].tolist())).encode()).hexdigest()[:10]
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    t,cx,cz,ft,cr=plan(Ts,sl,n,sway,lift=lift,ds=ds,crouch=crouch,soft=soft); Q=ik(cx,cz,ft,cr)
    o=(t,cx,cz,ft,cr,Q); pickle.dump(o,open(f+'.%d'%os.getpid(),'wb')); os.replace(f+'.%d'%os.getpid(),f); return o
def trial(a,rec=None):
    C,W,name,o,seed=a; rng=np.random.default_rng(seed); Ts,sl=o.get('gait',(.5,40)); n=14; ds=o.get('ds',.2); t,cx,cz,ft,cr,Q=gait(Ts,sl,n,o.get('lift',12),ds,o.get('crouch',24),o.get('soft',.06),o.get('sway',.95)); C={k:[(m*o.get('mass',1),c,s) for m,c,s in v] for k,v in C.items()}; s=Sim(C,W,fixed=False,rec=rec is not None); rec is not None and rec.append(s); s.lim=s.lim*o.get('torque',1); s.U=s.U*o.get('volt',1)
    if 'slope' in o: g=np.radians(o['slope']); s.m.opt.gravity[:]=9.81*np.array([0,-np.cos(g),-np.sin(g)])
    if 'mu' in o: s.m.geom_friction[:,0]=o['mu']
    k={n_:i for i,n_ in enumerate(s.names)}; base={'LarmA':15.,'RarmA':-15.,'Lforearm':-35.,'Rforearm':-35.}; q0={n_:0. for n_ in s.all}; q0.update(base); q0.update({r+M.LEG[j]:Q[r][0,j] for r in'LR' for j in range(6)}); s.set(q0,(cx[0],POS['pelvis'][1]-cr+.5,cz[0]+10.9),(0,0,0,1)); P=s.m.body('pelvis').id; vx=np.gradient(cx,DT); vz=np.gradient(cz,DT)
    bias=rng.uniform(-1,1,len(s.names))*o.get('zero',0); cb=rng.uniform(-1,1,2)*o.get('est',0); H=[]; pc=None; vf=np.zeros(3); cmd=None; dly=int(o.get('delay',0)/4); per=o.get('per',1); pw=[]; push=o.get('push',0); tp=1.2+Ts*rng.uniform(4,8); dr=rng.uniform(0,2*np.pi)
    for i in range(len(t)):
        cm=s.d.subtree_com[P]*1000; v=(cm-pc)/DT if pc is not None else np.zeros(3); pc=cm.copy(); vf=vf+.25*(v-vf); H.append((pc,vf.copy()))
        if i%per==0:
            c_,v_=H[max(0,len(H)-1-dly)]; e=c_[[0,2]]-[cx[i],cz[i]]+cb+rng.normal(0,o.get('noise',0),2); ve=v_[[0,2]]-[vx[i],vz[i]]
            gz=np.clip(np.degrees(e[1]*4.+ve[1]*.5)*7e-4,-14,14); gx=np.clip(np.degrees(e[0]*2.5+ve[0]*.35)*7e-4,-9,9); q=np.zeros(len(s.names)); [q.__setitem__(k[a_],v2) for a_,v2 in base.items()]
            for r in'LR':
                for j in range(6): q[k[r+M.LEG[j]]]=Q[r][i,j]
                if ft[r][i,1]<1: q[k[r+'ankle']]+=gz; q[k[r+'foot']]-=gx
            cmd=q+bias
        s.d.xfrc_applied[P,:3]=push*np.array([np.sin(dr),0,np.cos(dr)]) if push and tp<t[i]<tp+.1 else 0
        pw.append(power(s,cmd)); s.step(cmd,4)
        if s.d.body('pelvis').xpos[1]<.2: return name,seed,False,0,0,0
    T_=np.abs(np.array(s.T))/s.lim; leg=[i for i,n_ in enumerate(s.names) if n_[1:] in M.LEG]; return name,seed,True,np.sqrt((T_[1200:-1200][:,leg]**2).mean(0)).max(),np.mean(pw[300:-300]),s.d.body('pelvis').xpos[2]*1000/(n*Ts)
real=dict(delay=20,per=5,zero=1.,est=4,noise=1)
CASES=[('理想',{}),('控制50Hz+延迟20ms+零位误差1°',real),('  再加重 30%',{**real,'mass':1.3}),('  再降扭矩 30%、降压 10%',{**real,'torque':.7,'volt':.9}),('  地面滑 0.4',{**real,'mu':.4}),('  上坡 3°',{**real,'slope':3}),('  下坡 3°',{**real,'slope':-3}),('  推 3N',{**real,'push':3}),('  推 6N',{**real,'push':6}),('  推 10N',{**real,'push':10}),('  零位误差 2°',{**real,'zero':2.}),('  延迟 40ms',{**real,'delay':40}),('  大步 60mm/0.5s',{**real,'gait':(.5,60)}),('  快步 60mm/0.35s',{**real,'gait':(.35,60)}),('  极限 80mm/0.35s',{**real,'gait':(.35,80)}),('  全部叠加（重+弱+推3N）',{**real,'mass':1.3,'torque':.7,'volt':.9,'push':3})]
if __name__=='__main__':
    C,W=comps(); a,n=int(sys.argv[1]),int(sys.argv[2]); J=[(C,W,n_,o,sd) for sd in range(6) for n_,o in CASES if (sd==0 or n_!='理想') and (len(sys.argv)<4 or n_.strip() in sys.argv[3:])]
    for j in J[a::n]: r=trial(j); print(r[0].strip()+'|%d|%d|%.2f|%.0f|%.3f'%(r[1],r[2],r[3],r[4],r[5]/1000),flush=True)
