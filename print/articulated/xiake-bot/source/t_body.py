"""B 整机放在地上：只播放关节动作 / 加一个简单的脚踝平衡 / 推一下"""
from sim import *
def run(a,rec=None):
    C,W,c,bal,push=a; s=Sim(C,W,fixed=False,wp=c['wp'],rec=rec is not None); fell=None; q0=dict(zip(c['names'],c['X'][0])); s.set(q0,c['root'][0]+np.array([0,1.,0]),c['PE'][0]); ix=[c['names'].index(n) for n in s.names]; nm=s.names; k={n:i for i,n in enumerate(nm)}
    T=max(3.,c['rt'][-1])+1.5; b=s.d.body('pelvis'); I=np.zeros(2); foot=[s.m.body(x).id for x in('Lfoot','Rfoot')]; P=s.m.body('pelvis').id; Rt=[]
    for i in range(int(T*250)):
        t=max(0,i/250-1.); qd=track(c,t)[ix].copy()
        if bal:
            # 重心相对两脚中点的偏移 → 脚踝和胯的修正（真机上由 IMU 和关节角估算）
            cm=s.d.subtree_com[P]; v=s.d.subtree_linvel[P] if s.d.subtree_linvel[P].any() else s.d.qvel[:3]; w=np.array([max(0.05,1-20*max(0,s.d.xpos[f_][1]-.022)) for f_ in foot]); mid=(s.d.xpos[foot]*w[:,None]).sum(0)/w.sum(); R=b.xmat.reshape(3,3); fw=R[:,2].copy(); fw[1]=0; fw/=np.linalg.norm(fw); lf=np.cross([0,1,0],fw); e=cm-mid; ex,ez=e@lf,e@fw-.003; vx,vz=s.d.qvel[:3]@lf,s.d.qvel[:3]@fw
            pz=np.degrees(ez*4.5+vz*.55); px=np.degrees(ex*3.+vx*.4)
            for q in'LR': qd[k[q+'ankle']]+=np.clip(pz,-18,18); qd[k[q+'foot']]+=np.clip(-px,-12,12); qd[k[q+'hipB']]+=np.clip(-px*.4,-8,8)
        s.d.xfrc_applied[P,:3]=[0,0,push] if push and 1.5<i/250<1.6 else 0
        s.step(qd,4)
        if b.xpos[1]<.2 or b.xmat.reshape(3,3)[1,1]<.5:
            fell=fell or i
            if rec is not None and i<fell+350: continue
            if rec is not None: rec.append(s)
            return c['name'],bal,push,'第 %.1f 秒摔倒'%(i/250),0,''
        Rt.append(1)
    if rec is not None: rec.append(s)
    T_=np.abs(np.array(s.T))/s.lim; leg=[i for i,n in enumerate(nm) if n[1:] in M.LEG]; r=np.sqrt((T_**2).mean(0)); j=leg[int(r[leg].argmax())]; return c['name'],bal,push,'没有摔倒',r[j],nm[j]
if __name__=='__main__':
    import glob; C,W=comps(); cl={f.split('/')[-1][:-4]:pickle.load(open(f,'rb')) for f in glob.glob('/out/clips/*.pkl')}; a,n=int(sys.argv[1]),int(sys.argv[2]); J=[(C,W,cl['Idle'],b,p) for b in(0,1) for p in(0,3,6,10,15)]+[(C,W,c,b,0) for k,c in sorted(cl.items()) if k!='Idle' for b in(0,1)]
    for j in J[a::n]: r=run(j); print('%-12s 平衡%s 推力%2d N：%s %s'%(r[0],'开' if r[1] else '关',r[2],r[3],'腿部持续扭矩 %s %.0f%%'%(r[5],100*r[4]) if r[4] else ''),flush=True)
