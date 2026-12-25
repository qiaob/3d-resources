import k5x; from k5x import *
# closed hardback on a table: press with the two rubber fingertips, draw it over the edge, look, repeat; then pinch the overhang with one hand and carry it level
def tiltof(s): return math.degrees(math.acos(min(1,max(-1,s.d.xmat[s.ob[0]].reshape(3,3)[2,2]))))
SHORT=False; FAR=None
def book(seed,mr,N,d=None,T=1.62,dbg=0,hang=0,want=(.040,.060)):
    rng=np.random.default_rng(seed*89+23); m=rng.uniform(*mr); th=rng.uniform(.015,.035); hx=rng.uniform(.095,.12); hy=rng.uniform(.065,.085); mt=rng.uniform(.2,.5); mp=rng.uniform(.5,1.); d0=rng.uniform(.02,.25); hx,hy=(hy,hx) if SHORT else (hx,hy); d=d0 if d is None else d
    a=rng.normal(0,D(2)); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); E=-hy-d; OBJ['bkE']=dict(g=[('box',(hx,hy,th/2),(0,0,0),(0,0,0))],m=(m,m)); CL['bkE']=cloud('bkE')
    s=Scene([('bkE',m,mt,(0,0,th/2+.0005),R)],f'<geom name="table" class="env" type="box" size=".5 .5 .015" pos="0 {E+.5} -.015"/>',grip.VARS['k5n14' if T>1 else 'k5'],False); M=s.m; tz=s.des['tipz']; stiff(s)
    for g in range(M.ngeom):
        if M.geom(g).name=='table': M.geom_friction[g,0]=.05
        if s.gpad[g]: M.geom_priority[g]=1; M.geom_friction[g,0]=mp
    s.step(200); near=lambda:(lambda p,R_:p-R_[:,1]*hy)(*s.opose(0)); r=dict(m=m,th=th,mt=mt,mp=mp,d=d,N=N,seed=seed,F=0,tilt=0); goal=.5*sum(want); th_=D(20); g=D(30); y=np.array([math.cos(th_),0,-math.sin(th_)]); ap=np.array([-math.sin(th_),0,-math.cos(th_)]); Rg=np.c_[np.cross(y,ap),y,ap]; reps=0; pk=[0.,0.]
    class Mon:
        def __call__(c,ss): F=ss.touchforce(); pk[0]=max(pk[0],F[1])
    while True:
        n=near(); reps+=1; go=(n[1]-(E-goal)); top=th
        # press between the book's middle and its far edge, but never beyond the table's edge at the end of the stroke
        py=max(s.opose(0)[0][1],E+go+.030); pc=np.array([n[0]+rng.normal(0,.002),py+rng.normal(0,.002),top])-ap*tz-y*(L*math.sin(g)); s.gc=g
        s.place(pc+[0,0,.04],Rg,g); s.step(30); s.move(pc+[0,0,.002],Rg,.5); s.move(pc-[0,0,N/s.kp],Rg,.3); s.ctrl=Mon(); s.move(pc-[0,go,N/s.kp],Rg,max(.4,abs(go)/.08)); s.ctrl=None; s.move(s.target[0]+[0,0,.05],Rg,.4); s.step(120)
        oh=E-near()[1]
        if dbg: print('   push',reps,'go %.0f overhang %.0f mm'%(go*1e3,oh*1e3))
        if oh>=want[0]-.002 or reps>=4 or s.opose(0)[0][2]<0: break
    r.update(push=reps,over=oh*1e3,press=pk[0])
    if s.opose(0)[0][2]<0 or tiltof(s)>10: return dict(r,ok=False,why='推过头掉下桌')
    if oh<want[0]-.002: return dict(r,ok=False,why='推不动：指尖打滑')
    # look again, 2 mm error; pinch from outside, fingers on top, thumb below
    n=near(); W=th; e=rng.normal(0,.0014,3); up=np.array([0,0,1.]); ap2=np.array([0,1.,0]); R2=jig(np.c_[np.cross(up,ap2),up,ap2],rng); g2=math.asin((W+.016)/(2*L)); tip=min(.0355,oh-.003); pc=np.array([n[0]+e[0],n[1]+tip-tz+e[1],s.opose(0)[0][2]+e[2]*.7]); s.d.qvel[:]=0
    c=Cl(); st=(lambda G:judge(s,G,c,seed))((pc,R2,0,g2)); r.update(ok=st['ok'],why=st['why'],F=st['F'],slid=st['slid'],end=tiltof(s),tilt=st['tilt']); 
    if r['ok'] and r['tilt']>25: r['ok']=False; r['why']='夹住但垂下超过25度'
    return r
def show2(nm,r,t):
    w={}
    for x in r:
        if x['why']: w[x['why']]=w.get(x['why'],0)+1
    ok=[x for x in r if x['ok']] or [dict(tilt=0,slid=0,push=0)]; tl=sorted(x['tilt'] for x in ok); b=[]
    for lo,hi in((.0,.08),(.08,.15),(.15,.26),(.26,.5)):
        q=[x for x in r if lo<=x['d']<hi]; b.append('%d-%d mm %d/%d'%(lo*1e3,hi*1e3,sum(x['ok'] for x in q),len(q)))
    print('K5 book edge',nm,'short side to the edge' if SHORT else 'long side to the edge','starts 400 mm away' if FAR else '','%d/%d'%(sum(x['ok'] for x in r),len(r)),w,'press %.0f N (measured top %.1f) pushes mean %.1f max %d'%(r[0]['N'],np.median([x['press'] for x in r]),np.mean([x['push'] for x in r]),max(x['push'] for x in r)),'side %.1f N'%np.median([x['F'] for x in ok if 'F' in x] or [0]),'tilt med %.0f p90 %.0f worst %.0f'%(tl[len(tl)//2],tl[int(.9*(len(tl)-1))],tl[-1]),'slid worst %.0f mm'%max(x['slid'] for x in ok),'start from edge:',b,'%.0fs'%(time.time()-t),flush=True)
if __name__=='__main__':
    tag,n,Ns,ms=sys.argv[1:5]; SHORT='short' in sys.argv; FAR=.40 if 'far' in sys.argv else None; fo=open(f'out/{tag}.jsonl','a'); dbg='d' in sys.argv[5:]
    for q in ms.split(','):
        mr=dict(light=(.2,.45),heavy=(.45,1.0))[q]
        for N in map(float,Ns.split(',')):
            t=time.time(); r=[]
            for i in range(int(n)):
                r.append(book(i,mr,N,FAR,dbg=dbg)); fo.write(json.dumps(dict(r[-1],mr=q),ensure_ascii=False,default=float)+'\n')
                if dbg: print({k:(round(v,2) if isinstance(v,float) else v) for k,v in r[-1].items()},flush=True)
            fo.flush(); show2(q+' %.2f-%.2f kg'%mr,r,t)
