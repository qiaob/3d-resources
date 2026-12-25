import sys,json
from grip import *
LAST=[]
# thumb nail laid flat under a thin thing on a table: thumb down, hand nearly level
def lay(kind,seed,ang,push,gap=.022):
    rng=np.random.default_rng(seed*31+7); o=OBJ[kind]; m=rng.uniform(*o['m']); mu=rng.uniform(.3,.9); R,z,P=restpose(kind,rng.normal(0,.1)+rng.choice([0,1.5708])); s=Scene([(kind,m,mu,(0,0,z),R)],des=CAND); s.step(120)
    P=s.ocloud(0)[0]; edge=P[:,1].min(); e=rng.normal(0,1,2)*[.002/1.41,.001]; a=D(ang)
    ap=np.array([0,math.cos(a),-math.sin(a)]); up=np.array([0,math.sin(a),math.cos(a)]); Rg=np.c_[np.cross(up,ap),up,ap]  # thumb is on -y, below
    g=math.asin(gap/2/(L)); 
    LAST.clear()
    # thumb nail tip = pc + ap*tipz - up*(gap/2 ... )
    def pcfor(tip): return tip-ap*.023+up*(L*math.sin(s.gc_g))
    s.gc_g=g; start=np.array([0,edge-.012+e[0],.0004+.0]); q=pcfor(start)
    s.gc=g; s.place(q-ap*.0+[0,0,.03],Rg,g); s.step(20); s.move(q-[0,0,.0010],Rg,.5); s.move(q+[0,.012+push,-.0010],Rg,.8)
    def log(l):
        c=s.d.contact; LAST.append((l,'obj',(s.ocloud(0)[0].mean(0)*1e3).round(1).tolist(),'err',((s.d.qpos[s.hq:s.hq+3]-(s.target[0]-s.target[1][:,2]*s.zc(s.d.qpos[s.jq['ga']])))*1e3).round(1).tolist(),sorted({(s.m.body(s.m.geom_bodyid[a]).name,s.m.body(s.m.geom_bodyid[b]).name) for a,b in c.geom if s.ghand[a]!=s.ghand[b]})))
    log('in'); s.gc=0; tip=s.target[0]+ap*.023-up*(L*math.sin(g))
    for _ in range(120): gg=s.d.qpos[s.jq['ga']]; s.hold((tip-ap*.023+up*(L*math.sin(gg)),Rg)); s.step(6)
    log('closed'); F=s.touchforce(); t=s.target[0].copy(); s.move(t+[0,0,.12],Rg,1.2); s.step(300); s.dbg=(F,s.gap()); log('up'); LAST.append([F,round(s.gap()*1e3,1),s.ocloud(0)[0].mean(0).round(3).tolist(),t.round(3).tolist()]); return bool(s.ocloud(0)[0][:,2].min()>.03)
if __name__=='__main__':
    for kind in('card','phone'):
        for ang in(30,38):
            for push in(.010,.018): L_=[lay(kind,i,ang,push) for i in range(25)]; print('lay',kind,ang,push,sum(L_),len(L_),LAST,flush=True)
