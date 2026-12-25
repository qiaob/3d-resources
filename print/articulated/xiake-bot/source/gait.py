"""比较步态：gait.py i n 种子… 输出每种步态没摔的次数、膝盖摆幅和最快转速"""
from t_stress import *
G=[('旧：抬16 双撑.3 蹲14',dict(lift=16,ds=.3,crouch=14,soft=0.)),('现在：抬12 双撑.2 蹲24 磨圆',{}),('抬8',dict(lift=8)),('0.6 秒一步',dict(gait=(.6,40)))]
if __name__=='__main__':
    i,n=map(int,sys.argv[1:3]); C,W=comps()
    for nm,o in G[i::n]:
        t0=time.time(); ok=0;  K=[]; E=[]; E2=[]
        for sd in map(int,sys.argv[3:]):
            if len(E2)-ok>=4: break
            r=[]; x=trial((C,W,nm,{**real,**o},sd),r); ok+=x[2]; s=r[0]; E2.append(round(len(s.T)/1000,1))
            if x[2]: Q=np.degrees(np.array(s.rec)[:,[s.m.joint(q+'shin').qposadr[0] for q in'LR']])[50:-50]; K.append((Q.min(),Q.max(),np.abs(np.diff(Q,axis=0)).max()/.032)); E.append(x[3:])
        print(nm,'没摔 %d/%d'%(ok,len(sys.argv)-3),E2,*( ['膝 %.0f..%.0f° 最快 %.0f°/s'%tuple(np.mean(K,0)),'扭矩 %.2f 功率 %.0fW 速度 %.3f'%tuple(np.array(E).mean(0)*[1,1,.001])] if K else []),'%.0fs'%(time.time()-t0),flush=True)
