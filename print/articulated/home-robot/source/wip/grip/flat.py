import sys,json,time
import grip; from grip import *
# phone with rounded long and short edges; card square; hem = strip of thin hinged links with the shirt's weight at its far end. Long side along y, near edge at -y
OBJ['phoneR']=dict(g=[('box',(.032,.071,.004),(0,0,0),(0,0,0))]+[('cylinder',(.004,.071),(s*.032,0,0),(90,0,0)) for s in(-1,1)]+[('cylinder',(.004,.032),(0,s*.071,0),(0,90,0)) for s in(-1,1)],m=(.17,.23)); OBJ['cardR']=dict(g=[('box',(.027,.0428,.0005),(0,0,0),(0,0,0))],m=(.004,.006))
HL=dict(phoneR=.075,cardR=.0428,hem=0); TH=dict(phoneR=.008,cardR=.001,hem=.0012); HW=dict(phoneR=.036,cardR=.027)
NL=14; PF=8.; DBG=0
def strip(i,mass,mu,pos):
    s='';e=''
    for j in range(NL):
        p=pos if j==0 else (0,.010,0)
        s+=f'<body name="o{i}{"" if j==0 else "_"+str(j)}" pos="{f(*p)}">'+('<freejoint/>' if j==0 else '<joint type="hinge" axis="1 0 0" pos="0 -.005 0" stiffness="4e-6" damping="2e-6" armature="1e-7"/>')+f'<geom name="o{i}g{j}" class="obj" friction="{mu} .001 .0001" type="box" size=".035 .0049 .0006" mass=".0002"/>'; e+='</body>'
    s+=f'<body name="o{i}_w" pos="0 .025 .004"><joint type="hinge" axis="1 0 0" pos="0 -.02 -.004" damping="1e-5"/><geom name="o{i}gw" class="obj" friction="{mu} .001 .0001" type="box" size=".05 .018 .0045" mass="{mass}"/></body>'
    return s+e
_ox=grip.obj_xml
grip.obj_xml=lambda i,k,m,mu,p: strip(i,m,mu,p) if k=='hem' else _ox(i,k,m,mu,p)
OBJ['hem']=dict(g=[],m=(.10,.20)); 
def near(s,kind):
    if kind=='hem': return s.d.xpos[s.ob[0]]-[0,.005,0]
    p,R=s.opose(0); y=R[:,1]*(1 if R[1,1]>0 else -1); return p-y*HL[kind]
SF=[]; REP=4; BEV=.0015; UP=0.; TILT=0.; HAND=grip.K4; CLOSED=False; NM=None; RP=[]
def one(kind,meth,nails,seed,gm=0):
    rng=np.random.default_rng(seed*97+13); m=rng.uniform(*OBJ[kind]['m']); mt=rng.uniform(.2,.5); mp=rng.uniform(.5,1.); mn=rng.uniform(.2,.4); d=rng.uniform(.04,.12); th=TH[kind]; hl=HL[kind]
    a=rng.normal(0,D(2)); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); E=-hl-(d if meth in('edge','hook') else .4)
    env=f'<geom name="table" class="env" type="box" size=".5 .5 .015" pos="0 {E+.5} -.015"/>'; gapw=rng.uniform(0,.003)
    if meth=='stop': env+=(f'<geom class="env" type="box" size=".03 .01 .012" pos="0 {hl+.01+gapw+.0015} .0125"/>' if kind!='hem' else '<body name="press" pos="0 .055 .02"><joint type="slide" axis="0 0 1" damping="2"/><geom class="env" type="box" size=".03 .012 .012" mass=".4"/></body>')
    des=dict(HAND) if nails==2 else {} if nails else dict(tip='std',tipz=.017)
    if nails!=2: des['gmin']=gm
    s=Scene([(kind,m,mt,(0,0,th/2+.0005),None if kind=='hem' else R)],env,des,False); M=s.m; tz=s.des['tipz']
    for g in range(M.ngeom):
        nm=M.body(M.geom_bodyid[g]).name
        if M.geom(g).name=='table' or (M.geom_contype[g]==1 and s.gobj[g]<0): M.geom_friction[g,0]=.05 if nm!='press' else .8
        if s.gpad[g]: M.geom_priority[g]=1; M.geom_friction[g,0]=mp
        if s.gpad[g] and M.geom_type[g]==mj.mjtGeom.mjGEOM_MESH and M.mesh(M.geom_dataid[g]).name.startswith('nail'): M.geom_friction[g,0]=mn
    if NM: s.ctrl=NM
    s.step(200); err=lambda k=.002: rng.normal(0,k/1.41,2)
    def out(ok,why): return dict(gmin=gm,kind=kind,meth=meth,nails=nails,seed=seed,ok=bool(ok),why='' if ok else why,mt=mt,mp=mp,mn=mn)
    def fin(why):
        f=s.touchforce(); SF.append(.5*(f[1]+f[-1]))
        t=s.target[0].copy(); R_=s.target[1]; s.move(t+[0,0,.02],R_,.5); s.move(t+[0,0,.12],R_,.8); s.step(150)
        if DBG: print('   fin held',held(s,0),s.touchforce(),'near',(near(s,kind)*1e3).round(),'hand',(s.target[0]*1e3).round(),'gap %.1f'%(s.gap()*1e3))
        z=near(s,kind)[2] if kind=='hem' else s.opose(0)[0][2]; return out(held(s,0) and z>.05,why)
    down=np.array([0,0,-1.])
    if meth=='down':
        n0=near(s,kind); e=err()
        if kind=='hem': y=np.array([0,1.,0]); W=.030; c=n0+[e[0],.010+e[1],0]
        else: y=np.array([1.,0,0]); W=2*HW[kind]; c=s.opose(0)[0]+[e[0],e[1],0]
        Rg=np.c_[np.cross(y,down),y,down]; g=math.asin(min(.1,W+(.012 if kind!='hem' else 0))/(2*L)); pc=np.array([c[0],c[1],tz+.0005+UP]); a_=D(TILT); Rg=Rg if not TILT else (lambda y,ap:np.c_[np.cross(y,ap),y,ap])(np.array([math.cos(a_),0,-math.sin(a_)]),np.array([-math.sin(a_),0,-math.cos(a_)])); s.gc=g; s.place(pc+[0,0,.05],Rg,g); s.step(20); s.move(pc-[0,0,.004],Rg,1.,2.5); s.gc=0; s.step(500); return fin('夹不住：从边上滑过去')
    if meth in('edge','hook'):
        n0=near(s,kind); e=err(); y=np.array([1.,0,0]); Rg=np.c_[np.cross(y,down),y,down]; g=.02; s.gc=0
        py=n0[1]+(1.25*hl if kind!='hem' else .035)+e[1] if meth=='edge' else n0[1]+2*hl+.018+abs(e[1])
        zt=(th if meth=='edge' else 0)+tz; pc=np.array([n0[0]+e[0],py,zt]); 
        if nails==2 and meth=='edge' and not CLOSED: # two rubber fingers press, thumb held clear above
            th_=D(20); g=D(30); y=np.array([math.cos(th_),0,-math.sin(th_)]); ap=np.array([-math.sin(th_),0,-math.cos(th_)]); Rg=np.c_[np.cross(y,ap),y,ap]; pc=np.array([n0[0]+e[0],py,th])-ap*(.023 if HAND['tip']=='k4' else .023 if HAND['tip']=='k5' else .017)-y*(L*math.sin(g)); s.gc=g
        off_=pc-np.array([n0[0],n0[1],0]); Fp=PF if meth=='edge' else 1.5; goal=(.026 if kind!='hem' else .058); reps=0
        while True:
            nn=near(s,kind); reps+=1; go=(nn[1]-(E-goal))+(.010 if kind!='hem' else .010)+(e[1]+.016 if meth=='hook' else 0) if reps>1 else d+.036+e[1]+(.016 if meth=='hook' else 0)+(.032 if kind=='hem' else 0)
            pc=np.array([nn[0],nn[1],0])+off_+[0,rng.normal(0,.001),0]
            s.place(pc+[0,0,.04],Rg,g); s.step(30); s.move(pc+[0,0,.002],Rg,.6); s.move(pc-[0,0,Fp/1500],Rg,.3); s.move(pc-[0,go,Fp/1500],Rg,max(.4,(go+.004)/.08)); s.move(s.target[0]+[0,0,.05],Rg,.4); s.step(150)
            nn=near(s,kind); oh=E-nn[1]
            if meth=='hook' or reps>=REP or (kind!='hem' and s.opose(0)[0][2]<-.02) or (oh>=.018 if kind!='hem' else nn[2]<-.034): break
        n1=near(s,kind); oh=E-n1[1]; RP.append(reps)
        if DBG: print('   d %.0f moved %.0f overhang %.0f mt %.2f mp %.2f mn %.2f'%(d*1e3,(n0[1]-n1[1])*1e3,oh*1e3,mt,mp,mn),s.touchforce())
        if kind!='hem' and s.opose(0)[0][2]<-.02: return out(0,'掉下桌子')
        if (oh<.018 if kind!='hem' else n1[2]>-.034): return out(0,'没滑出来：指尖打滑')
        e=err(); a=D(8); ap=np.array([0,math.cos(a),-math.sin(a)]); up=np.array([0,math.sin(a),math.cos(a)]); Rg=np.c_[np.cross(up,ap),up,ap]; g=math.asin(.030/(2*L)); s.gc=g
        zc=0.
        if kind=='hem': zc=(s.d.xpos[s.ob[0]+1][2]) # it hangs down; the camera sees where
        tip=np.array([n1[0]+e[0],min(n1[1]+.024+e[1],E-.003),(th/2 if kind!='hem' else zc)+rng.normal(0,.001)]); pc=tip-ap*tz
        if kind=='hem': # it hangs over the edge: come from below, pointing up
            a=D(-82); ap=np.array([0,math.cos(a),-math.sin(a)]); up=np.array([0,math.sin(a),math.cos(a)]); Rg=np.c_[np.cross(up,ap),up,ap]; g=math.asin(.024/(2*L)); s.gc=g; c=n1+[e[0],e[1],.015]; pc=c-ap*tz
        s.place(pc-ap*.06,Rg,g); s.step(30); s.move(pc,Rg,.9); s.gc=0; s.step(450); t=s.target[0].copy(); 
        if not held(s,0): return out(0,'滑出来了，但没夹到')
        s.move(t-[0,.07,0],Rg,.8)
        if DBG: print('   pulled held',held(s,0),s.touchforce(),'near',(near(s,kind)*1e3).round(),'hand',(s.target[0]*1e3).round(),'gap %.1f'%(s.gap()*1e3))
        if kind=='hem': s.move(s.target[0]+[0,0,.10],Rg,1.)
        return fin('夹到后滑掉')
    if meth=='stop':
        n0=near(s,kind); e=err(); a=D(32); ap=np.array([0,math.cos(a),-math.sin(a)]); up=np.array([0,math.sin(a),math.cos(a)]); Rg=np.c_[np.cross(up,ap),up,ap]; g=math.asin(.024/(2*L)); s.gc=g
        off=lambda gg:-ap*tz+up*(L*math.sin(gg)+.0002); tip=np.array([n0[0]+e[0],n0[1]-.012+e[1],.0002]); s.place(tip+off(g)+[0,0,.02],Rg,g); s.step(20); s.move(tip+off(g)-[0,0,.001],Rg,.5); s.move(tip+[0,.012+.012,-.001]+off(g),Rg,.8); t0=tip+[0,.024,-.0005]; s.gc=0
        for _ in range(110): s.hold((t0+off(s.d.qpos[s.jq['ga']]),Rg)); s.step(6)
        if not held(s,0): return out(0,'指尖没钻到下面')
        return fin('夹到后滑掉')
if __name__=='__main__':
    tag,n,kinds,meths,gm=sys.argv[1:6]; fo=open(f'out/{tag}.jsonl','a')
    for k in kinds.split(','):
        for me in meths.split(','):
            for na in((2,) if gm=='k4' else (1,0)):
                if me=='hook' and k=='hem': continue
                t=time.time(); SF.clear(); RP.clear(); r=[one(k,me,na,i,0 if gm=='k4' else int(gm)) for i in range(int(n))]; w={}
                for x in r: w[x['why']]=w.get(x['why'],0)+1; fo.write(json.dumps(x,ensure_ascii=False,default=float)+'\n')
                fo.flush(); print(tag,'gmin',gm,k,me,'K4' if na==2 else 'nails' if na else 'plain','%d/%d'%(sum(x['ok'] for x in r),len(r)),w,'pushes %.1f'%(np.mean(RP) if RP else 0),'T %.2f side %.1f N'%(DES['T'],np.median(SF) if SF else 0),'%.0fs'%(time.time()-t),flush=True)
