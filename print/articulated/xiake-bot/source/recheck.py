import motion as M,pickle,sys,numpy as np,json
i,n=map(int,sys.argv[1:3]); M.geo(); R={}
for c in M.CL[i::n]:
    o=pickle.load(open('/out/clips/%s.pkl'%c[0],'rb')); N=len(o['ts']); st=max(1,N//(30 if N<100 else 60)); H={}; idx=range(0,N,st); fr=0
    for k in idx:
        h=[(x,y,v) for x,y,v,adj in M.check((o,k))[1] if v>(150 if adj else 40)]; fr+=bool(h)
        for x,y,v in h: H[x+'×'+y]=round(max(H.get(x+'×'+y,0),v))
    print(c[0],'检查 %d 帧，碰撞 %d 帧'%(len(idx),fr),H or '',flush=True)
