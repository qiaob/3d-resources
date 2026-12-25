"""A 上半身固定，按真机时长跟踪每个动作：误差、扭矩、饱和"""
from sim import *
def one(a):
    C,W,c=a; s=Sim(C,W,fixed=True,wp=c['wp']); q0=dict(zip(c['names'],c['X'][0])); s.set(q0); ix=[c['names'].index(n) for n in s.names]; T=c['rt'][-1]; E=[]; N=int(max(T,2.)*250)
    for i in range(125): s.step(c['X'][0][ix],4)
    s.T=[]
    for i in range(N): s.step(track(c,i/250)[ix],4); E.append(np.degrees(s.d.qpos[s.qa])-track(c,i/250)[ix])
    E=np.abs(np.array(E)); T_=np.abs(np.array(s.T))/s.lim; big=[i for i,n in enumerate(s.names) if typ(n)!='2g']; arm=[i for i in big if s.names[i][1:] in M.ARM]
    rms=np.sqrt((T_**2).mean(0)); k=arm[int(rms[arm].argmax())]; p=arm[int(T_[:,arm].max(0).argmax())]
    return c['name'],np.sqrt((E[:,arm]**2).mean()),E[:,arm].max(),s.names[p],T_[:,p].max(),s.names[k],rms[k]
if __name__=='__main__':
    C,W=comps(); print('兵器 g',{k:round(1000*sum(x[0] for x in v),1) for k,v in W.items()},'整机 g %.0f'%(1000*sum(x[0] for v in C.values() for x in v)),'单臂 g %.0f'%(1000*sum(x[0] for l,v in C.items() for x in v if l[0]=='L' and l[1:] in M.ARM+M.FN)))
    cl=pickle.load(open('/out/clips.pkl','rb'))
    with Pool(3) as p:
        for r in p.imap(one,[(C,W,c) for c in cl if c['name'] not in('Walk','Kick')]): print('%-12s 跟踪误差均方根 %.1f° 最大 %.0f° | 峰值扭矩 %s %.0f%% | 持续扭矩最高 %s %.0f%%'%(r[0],r[1],r[2],r[3],100*r[4],r[5],100*r[6]),flush=True)
