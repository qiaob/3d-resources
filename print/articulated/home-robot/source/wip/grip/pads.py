import k5x; from k5x import *
PADN='old 3 mm slope' if os.environ.get('PAD')=='old' else 'new 9 mm slope'
# gripped, lifted, held still; then the thing is pulled away steadily, 25 N/s, until it slides or leaves
def puller(cut,dirn,out):
    def fin(s,G,c,seed):
        pc,R,W,g=G; s.gc=g; s.place(pc-R[:,2]*.08,R,g); s.step(30); s.move(pc,R,.6,7); c=Cl(); m,d=s.m,s.d; b=s.ob[0]
        s.ctrl=c; s.step(700); F=s.touchforce(); f0=.5*(F[1]+F[-1])
        if min(F[1],F[-1])<.02: return dict(ok=False,why='没夹到',F=f0,pull=0,tilt=0)
        kp=s.kp; s.move(s.target[0]+[0,0,.12],R,1.2); s.step(150); u=np.array([0,0,-1.]) if dirn=='down' else R[:,2].copy()
        if cut: s.power=False; s.slip=np.random.default_rng(seed+9).uniform(7,8); s.step(200)
        # follow the point of the thing that lies between the pads; sideways escape is pulled at that point, lengthwise at the middle
        Rb=d.xmat[b].reshape(3,3); loc=Rb.T@(d.xpos[s.hb]+R[:,2]*s.zc(d.qpos[s.jq['ga']])-d.xpos[b])
        pt=lambda:d.xpos[b]+d.xmat[b].reshape(3,3)@loc
        rel=lambda:pt()-d.xpos[s.hb]
        p0=rel(); o=s.ctrl; st=dict(P=0.)
        def ct(ss): o(ss); f_=u*st['P']; d.xfrc_applied[b,:3]=f_; d.xfrc_applied[b,3:]=np.cross(pt()-d.xipos[b],f_) if dirn=='out' else 0
        s.ctrl=ct; pk=0.; last=0.; done=False; s.Fm=400; s.Tm=40
        for i in range(3200):
            st['P']=i*.05*2; s.step(4); mv=(rel()-p0)@u; F=s.touchforce(); v=(mv-last)/.008; last=mv
            if v<.01: pk=st['P']
            if mv>.030 or F[1]+F[-1]<.05: done=True; break
        d.xfrc_applied[b]=0; return dict(ok=done,why='' if done else '320 N 还拉不出',F=f0,pull=pk,tilt=0)
    return fin
def mugpull(i,dirn,cut=False):
    o=k4x.finish; k4x.finish=puller(cut,dirn,None)
    try: return handle(i,0,1.62)
    finally: k4x.finish=o
def botpull(i,where,dirn,cut=False):
    o=k5x.judge; k5x.judge=puller(cut,dirn,None)
    try: return bottle(i,where,None,m=.5 if where=='body' else 1.,mu=.45 if where=='body' else None)
    finally: k5x.judge=o
def mugcarry(i,wet,cut=None):
    o=k4x.finish; got={}
    def fin(s,G,c,seed):
        c=setup(cut,0,True,np.random.default_rng(seed+5)); w=[0.]; c0=c.__call__
        def yaw(): Q=s.d.xmat[s.hb].reshape(3,3)@got['R'].T; q=s.d.xmat[s.ob[0]].reshape(3,3); a=math.atan2(Q[1,0],Q[0,0]); b=math.atan2(q[1,0],q[0,0]); return abs(math.degrees((b-a+math.pi)%(2*math.pi)-math.pi))
        got['R']=G[1].copy()
        class M:
            def __getattr__(m,k): return getattr(c,k)
            def __setattr__(m,k,v): setattr(c,k,v)
            def __call__(m,ss):
                c(ss)
                if c.on: w[0]=max(w[0],yaw())
        r=judge(s,G,M(),seed); return dict(r,yaw=w[0])
    k4x.finish=fin
    try: return handle(i,wet,1.62)
    finally: k4x.finish=o
A=dict(
 rod=[(f'13 mm soft rod {h} no power',lambda i,h=h:rod(i,h)) for h in('side','end','front','deep')],
 mug=[('full mug handle dry 14N',lambda i:mugcarry(i,0)),('full mug handle wet 14N',lambda i:mugcarry(i,1)),('mug pulled down',lambda i:mugpull(i,'down')),('mug pulled out past the tips',lambda i:mugpull(i,'out')),('mug pulled out past the tips, no power',lambda i:mugpull(i,'out',True)),('full mug handle dry, power cut hand',lambda i:mugcarry(i,0,'hand'))],
 ring=[('1 kg bottle neck ring',lambda i:bottle(i,'ring',None)),('1 kg bottle neck ring pulled lengthwise',lambda i:botpull(i,'ring','down')),('1 kg bottle neck ring pulled lengthwise, no power',lambda i:botpull(i,'ring','down',True)),('1 kg bottle neck ring, power cut hand',lambda i:bottle(i,'ring','hand')),('1 kg bottle neck ring, power cut all',lambda i:bottle(i,'ring','all'))],
 body=[('0.5 kg bottle body',lambda i:bottle(i,'body',None,m=.5,mu=.45)),('0.5 kg bottle body power cut hand',lambda i:bottle(i,'body','hand',m=.5,mu=.45)),('0.5 kg bottle body pulled lengthwise',lambda i:botpull(i,'body','down')),('0.5 kg bottle body pulled out past the tips',lambda i:botpull(i,'body','out'))],
 phone=[('phone down',lambda i:phone(i,'down',False,'k5'))])
if __name__=='__main__':
    n=int(sys.argv[1]); fo=open('out/k5pads.jsonl' if n>=60 else 'out/tst.jsonl','a')
    for w in sys.argv[2].split(','):
        for nm,fn in A[w]:
            t=time.time(); r=[]
            for i in range(n): r.append(fn(i)); fo.write(json.dumps(dict(r[-1],pad=PADN,case=nm,i=i),ensure_ascii=False,default=float)+'\n')
            fo.flush(); show(PADN+' | '+nm,r,t)
