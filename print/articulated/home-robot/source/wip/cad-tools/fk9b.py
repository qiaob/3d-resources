import json,base64,re,numpy as np,fcl
class Rob:
    def __init__(s,f):
        d=json.load(open(f));s.n=[re.sub(r'^main\.asm#','',b['id']) for b in d['bodies']];s.i={n:k for k,n in enumerate(s.n)}
        s.M0=[np.array(b['matrix'],float).reshape(4,4) for b in d['bodies']]
        if abs(s.M0[-1][3,3]-1)>1e-6 or np.any(np.abs(s.M0[-1][3,:3])>1e-6): s.M0=[m.T for m in s.M0]
        s.mesh={}
        for k,q in d['shapes'].items():
            P=np.frombuffer(base64.b64decode(q['positions']),'<f4').reshape(-1,3).astype(float);I=np.frombuffer(base64.b64decode(q['indices']),'<u4').reshape(-1,3).astype(int);s.mesh[k]=(P,I)
        s.shape=[b['shape'] for b in d['bodies']]
        L=d['plan']['linkage'];s.J=L['joints'];s.H=L['hinges'];s.C=L['closes'];s.names=[j['name'] for j in d['joints']];s.val0={j['name']:j['value'] for j in d['joints']};s.lim={j['name']:j['limits'] for j in d['joints']}
        s.free0=0
        s.free=[k for k,h in enumerate(s.H) if h['free']]
        s.hn={};nm=iter(s.names)
        for k,h in enumerate(s.H):
            s.hn[k]=next(nm,None)
        s.off={k:(s.val0[s.hn[k]]-s.val0[s.hn[h['follows'][0]]]*h['follows'][1]) if h['follows'] else 0 for k,h in enumerate(s.H)}
        fr=lambda f:np.array([[*x] for x in zip(f['x'],f['y'],f['z'],f['o'])]+[[0,0,0,1]],float)
        s.edges=[(j['ends'][0]['body'] or 0,j['ends'][1]['body'] or 0,fr(j['ends'][0]['frame']),fr(j['ends'][1]['frame']),j['hinges'],j['same_way']) for j in s.J]
        done={0};s.order=[]
        ed=list(s.edges)
        while ed:
            r=[]
            for e in ed:
                if e[0] in done and e[1] not in done: s.order.append((e,0));done.add(e[1])
                elif e[1] in done and e[0] not in done: s.order.append((e,1));done.add(e[0])
                elif e[0] in done: pass
                else: r.append(e)
            if len(r)==len(ed): break
            ed=r
        s.missing=[s.n[k] for k in range(len(s.n)) if k not in done]
        # rigid groups
        g=list(range(len(s.n)))
        def f(x):
            while g[x]!=x:x=g[x]
            return x
        for e in s.edges:
            if e[4]['start']==e[4]['end']: g[f(e[1])]=f(e[0])
        s.g=[f(x) for x in range(len(s.n))]
    def fk(s,v):
        T=[None]*len(s.n);T[0]=s.M0[0]
        for (a,b,A,B,h,sw),rev in s.order:
            m=np.eye(4)
            for k in range(h['start'],h['end']):
                H=s.H[k];x=v[s.hn[k]] if not H['follows'] else v[s.hn[H['follows'][0]]]*H['follows'][1]+s.off[k]
                if s.kind(k)=='T':
                    c,q=np.cos(np.radians(x)),np.sin(np.radians(x));t=np.eye(4);t[:2,:2]=[[c,-q],[q,c]]
                else: t=np.eye(4);t[2,3]=x
                m=m@t
            if not sw: m=m@np.diag([1,-1,-1,1])
            if rev: T[a]=T[b]@B@np.linalg.inv(m)@np.linalg.inv(A)
            else: T[b]=T[a]@A@m@np.linalg.inv(B)
        return T
    def kind(s,k):
        w=s.H[k]['way'];w=w if isinstance(w,str) else list(w)[0]
        return 'T' if w.startswith('Turn') else 'S'
