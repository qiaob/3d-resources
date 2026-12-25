"""把物理仿真算出来的运动录成动画：不是照着画的，是重力、扭矩、打滑一起算出来的"""
from t_stress import *
import t_body
def clip(name,s,wp,note,fell):
    Q=np.array(s.rec); N=len(Q); m=s.m; t=np.arange(N)*.032; X=np.degrees(np.array([Q[:,m.joint(n).qposadr[0]] for n in s.all]).T); q=Q[:,3:7]
    return dict(name=name,names=s.all,X=X,root=Q[:,:3]*1000,PE=np.c_[q[:,1:],q[:,0]],ts=t,rt=t,loop=False,wp=wp,vmax=0,vj='',hitframes=0,hits={},stab=np.ones(N),err=[],sim=True,fell=fell,note=note)
def job(a):
    C,W,k,c=a; r=[]
    if k=='SimWalk': o=trial((C,W,k,{**real},3),r); return clip(k,r[0],None,'带误差和延迟，14 步',not o[2])
    if k=='SimWeak': o=trial((C,W,k,dict(CASES)['  全部叠加（重+弱+推3N）'],2),r); return clip(k,r[0],None,'更重、更弱，还被推一下',not o[2])
    nm,b,p={'SimPush':('Idle',1,10),'SimSlash':('SwordSlash1',1,0),'SimSpear':('SpearThrust',1,0),'SimWalkRaw':('Walk',1,0),'SimKick':('Kick',1,0)}[k]; o=t_body.run((C,W,c[nm],b,p),r); return clip(k,r[0],c[nm]['wp'],o[3],'摔倒' in o[3] and '没有' not in o[3])
if __name__=='__main__':
    C,W=comps(); import glob; c={x['name']:x for x in(pickle.load(open(f,'rb')) for f in glob.glob('/out/clips/*.pkl'))}; J=[(C,W,k,c) for k in(sys.argv[1:] or('SimWalk','SimPush','SimSlash','SimKick'))]
    R=[job(j) for j in J]
    for r in R: print(r['name'],'%.1f s'%r['rt'][-1],r['note'],'摔倒' if r['fell'] else '站住','末尾骨盆',r['root'][-1].round())
    old=pickle.load(open('/out/simclips.pkl','rb')) if sys.argv[1:] else []; new={r['name']:r for r in R}; pickle.dump([new.pop(o['name'],o) for o in old]+list(new.values()),open('/out/simclips.pkl','wb')) # 只重录指定的几段时，其余保留
