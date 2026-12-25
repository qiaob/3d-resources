"""逐个动作：映射 + 碰撞 + 转速 + 重心，各自存盘。one.py i n [名字…]"""
import motion as M,sys,pickle,time,numpy as np
def main():
    i,n=map(int,sys.argv[1:3]); a=sys.argv[3:]; M.geo(); L=[c for c in M.CL if c[0] in a] if a else M.CL[i::n]
    for c in L:
        t=time.time(); o=M.retarget(c); N=len(o['ts']); st=3 if N>150 else 1 if N<60 else 2; H={}; fr=0; idx=range(0,N,st)
        for k in idx:
            hit=0
            for x,y,v,adj in M.check((o,k))[1]:
                if v>(150 if adj else 40): H[x+'×'+y]=max(H.get(x+'×'+y,0),v); hit=1
            fr+=hit
        s=M.stab(o); dt=o['ts'][1]-o['ts'][0]; V=np.abs(np.diff(o['X'],axis=0)).max(0)/dt; k=int((V/M.VM(o)).argmax()); o.update(vmax=float(V[k]),vj=o['names'][k],rt=M.retime(o),hits=H,stab=s,hitframes=fr/len(idx)); pickle.dump(o,open('/out/clips/%s.pkl'%c[0],'wb'))
        print(f"{c[0]:12s} {o['ts'][-1]:.2f}s 最快 {o['vj']}{V[k]:5.0f}°/s 真机 {o['rt'][-1]:.1f}s 兵器偏差 {np.median(o['err']) if len(o['err']) else 0:3.0f}° 重心在内 {100*(s>0).mean():3.0f}% 碰撞帧 {100*o['hitframes']:3.0f}%",{k:round(v) for k,v in sorted(H.items(),key=lambda x:-x[1])[:5]},'%.0fs'%(time.time()-t),flush=True)
main()
