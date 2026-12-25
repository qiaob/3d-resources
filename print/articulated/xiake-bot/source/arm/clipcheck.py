"""把一个挥剑动作逐帧放到可打印零件上查干涉（含剑、真实舵机、插头）。用法：clipcheck.py 动作名"""
import armp as A,numpy as np,pickle,sim as Z,sys,time
nm=dict(shoulder='Rshoulder',armA='RarmA',armB='RarmB',forearm='Rforearm',wrist='Rwrist',hand='Rhand'); t0=time.time()
FIST={**{n+'_1':80 for n in A.FZ},**{n+'_2':90 for n in A.FZ},'th':85}
P=A.build(); S={**A.servos(),**A.plugs()}; I=np.linalg.inv; G0=A.fk(FIST)
own={**{k:(A.ON[k],m) for k,m in P.items() if k!='sword'},**S}; B={}
handj={'hand','th'}|{n+k for n in A.FZ for k in('_1','_2')}
B['手']=('hand',A.OUT(*[m.transform((I(G0['hand'])@G0[j])[:3]) for k,(j,m) in own.items() if j in handj]))
B['剑']=('hand',P['sword'].translate((A.HXY[0],A.Y6+A.HXY[1],0)))
for j in('base','shoulder','armA','armB','forearm','wrist'): B[j]=(j,A.OUT(*[m for k,(jj,m) in own.items() if jj==j]))
n0=sum(m.num_tri() for j,m in B.values()); B={k:(j,m.simplify(.02)) for k,(j,m) in B.items()}; print('三角形',n0,'→',sum(m.num_tri() for j,m in B.values())); ks=list(B)
c={c['name']:c for c in pickle.load(open('/out/clips.pkl','rb'))}[sys.argv[1]]; ix={k:c['names'].index(w) for k,w in nm.items()}; D={}; N=40
for t in np.linspace(0,c['rt'][-1],N):
    v=Z.track(c,t); G=A.fk({k:float(np.clip(v[i],*A.J[k][3:])) for k,i in ix.items()}); X={k:m.transform(G[j][:3]) for k,(j,m) in B.items()}; bb={k:np.array(m.bounding_box()) for k,m in X.items()}
    for i,x in enumerate(ks):
        for y in ks[i+1:]:
            if {x,y}=={'手','剑'} or (bb[x][:3]>bb[y][3:]).any() or (bb[y][:3]>bb[x][3:]).any(): continue
            w=(X[x]^X[y]).volume()
            if w>3: D.setdefault((x,y),[]).append(round(w))
print(sys.argv[1],'干涉：',{k:'%d/%d 帧，最多 %d mm3'%(len(v),N,max(v)) for k,v in D.items()} or '无','%.0fs'%(time.time()-t0))
