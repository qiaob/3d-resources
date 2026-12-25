"""装配演示 GLB：关节树 + 每个零件一个节点；舵机是自己画的简化外形"""
import armp as A,numpy as np,json,pickle,sim as Z,os
import robot as B
from export import GLB
B.MAT.update(grey=('#8b949e',0,.6),servo=('#2a2d31',.2,.5),horn=('#c9ced3',.8,.35),steelp=('#c4ccd2',.5,.35),cream=('#ece5d8',0,.55),navy=('#34485c',0,.55),redp=('#c83c30',0,.5))
def st():
    r=A.rod; b=A.bx(-35.2,10.2,-12.4,12.4,-15.9,15.9); h=r((0,0,15.9),(0,0,18.7),10)+r((0,0,-15.9),(0,0,-17.7),10); return b-A.OUT(*[r((x,y,s*14),(x,y,s*20),1.25) for x,y in A.HR for s in(-1,1)]),h-A.OUT(*[r((x,y,s*14),(x,y,s*20),1.25) for x,y in A.HR for s in(-1,1)])
P=A.build(); P['sword']=P['sword'].translate((A.HXY[0],A.Y6+A.HXY[1],0)); on={**A.ON,'sword':'hand'}
col=dict(stand_post='grey',stand_head='grey',link_a='cream',link_b='navy',link_c='cream',link_d='cream',link_e='navy',hand_yoke='redp',palm='navy',palm_cover='cream',thumb='redp',sword='steelp')
g=GLB(); I={}; R={k:{c:[m]} for k,m in P.items() for c in[col.get(k,'navy' if k[-1]=='1' else 'cream')]}
b,h=st()
for n in('S1','S2','S3','S4'): F=getattr(A,n); R[n]=dict(servo=[A.tf(b,F)],horn=[A.tf(h,F)]); on[n]={'S1':'base','S2':'shoulder','S3':'armA','S4':'armB'}[n]
for n,(j,m) in A.servos().items():
    if n not in R: R[n]=dict(servo=[m]); on[n]=j
o={n:np.array(v[1],float) for n,v in A.J.items()}; o['base']=np.zeros(3); inf={}
for n,(p,_,a,lo,hi) in A.J.items():
    I[n]=g.node(name='j_'+n,translation=((o[n]-(o[p] if p else 0))/1000).round(6).tolist(),children=[])
    (g.j['nodes'][I[p]]['children'] if p else g.j['scenes'][0]['nodes']).append(I[n]); inf[n]=dict(axis=a,lo=lo,hi=hi)
for k,mm in R.items(): i=g.node(name=k,mesh=g.mesh(k,mm,o[on[k]])); g.j['nodes'][I[on[k]]]['children'].append(i)
for n in g.j['nodes']:
    if n.get('children')==[]: del n['children']
os.makedirs('/out/armpage',exist_ok=True); print('GLB KB',g.save('/out/armpage/arm.glb')//1024)
cl={c['name']:c for c in pickle.load(open('/out/clips.pkl','rb'))}; nm=dict(shoulder='Rshoulder',armA='RarmA',armB='RarmB',forearm='Rforearm',wrist='Rwrist',hand='Rhand'); C={}
for n in('SwordIdle','SwordSlash1','SwordSlash2','SwordStab','AxeSwing'):
    c=cl[n]; T=c['rt'][-1]; k=max(12,int(T*24)); C[n]=dict(t=round(float(T),3),q=[[round(float(np.clip(Z.track(c,t)[c['names'].index(w)],*A.J[j][3:])),1) for j,w in nm.items()] for t in np.linspace(0,T,k)])
lo=P['stand_post'].bounding_box()[1]; json.dump(dict(joints=inf,clips=C,order=list(nm),floor=lo),open('/out/armpage/data.json','w'),separators=(',',':')); print({k:v['t'] for k,v in C.items()},'地面',lo)
