/* 穿模检查：只看此刻的样子，不管规划怎么想。每个部位都用真实外壳的半径量，深过 1 cm 就记一次。
   允许的接触（按名字）：手指碰着正在拿放的东西和它下面的台面（不超过 1 cm）；手里的东西在敞口的筐、桶里；手伸进自己的收纳筐；垂下来的布 */
if(!globalThis.TidyWorld)require('./world.js');const {World,SPEC,SOLID,SELF,HINGE,LEG,SQ,HOUSE,armShell,boxDist,segDist,HELD,mastBoxes}=TidyWorld;const hyp=Math.hypot;
const near=(b,x,z,m)=>{const a=Math.max(b[0]-x,0,x-b[1]),c=Math.max(b[4]-z,0,z-b[5]);return a*a+c*c<m*m};
module.exports=function(w,lim=.01){const r=w.r,out={},B=SOLID.filter(b=>near(b,r.x,r.z,1.5)),ta=r.yaw+r.waist,sn=Math.sin(ta),cs=Math.cos(ta),yn=Math.sin(r.yaw),yc=Math.cos(r.yaw),Y=SPEC.shoulderLow+r.lift,wn=Math.sin(r.waist),wc=Math.cos(r.waist);
const hit=(p,part,who)=>{if(p>lim){const k=part+'｜'+who;if(!(out[k]>p))out[k]=p}};
const mst=mastBoxes(r.lift);const over=w.lanes&&w.tray&&['right','left'].map(k=>k);
const caps=['right','left'].map(k=>{const sg=k==='right'?1:-1,o=w.duo()?null:w.hold[k];return armShell(r.q[k],sg,o&&o.kind).map(([n,a,b,R])=>[n,[a[0]+sg*.099,a[1],a[2]-.06],[b[0]+sg*.099,b[1],b[2]-.06],R])});
/* 支脚：从收着到撑开 */
const P=(x,y,z)=>[r.x+x*yc+z*yn,y,r.z-x*yn+z*yc],feet=[[1,-1],[-1,-1],[1,1],[-1,1]].map(([a,b])=>{const g=r.legs*(b<0&&r.legMode==='square'?SQ:135)*Math.PI/180,y=b<0?.028:.062;return[P(a*HINGE[0],y,b*HINGE[1]),P(a*(HINGE[0]+LEG*Math.sin(g)),r.legs>.9?.02:y,b*HINGE[1]-b*LEG*Math.cos(g))]});
if(r.legs>.01&&!SPEC.noLegs)for(const [a,b] of feet)for(let i=0;i<=8;i++){const x=a[0]+(b[0]-a[0])*i/8,y=a[1]+(b[1]-a[1])*i/8,z=a[2]+(b[2]-a[2])*i/8;for(const q of B)hit(.014-boxDist(x,y,z,q),'支脚',q.who)}
for(const [i,C] of caps.entries())for(const [n,a,b,R] of C){const m=Math.max(1,Math.ceil(hyp(a[0]-b[0],a[1]-b[1],a[2]-b[2])/.02));for(let j=0;j<=m;j++){const u=j/m,x=a[0]+(b[0]-a[0])*u,y=a[1]+(b[1]-a[1])*u,z=a[2]+(b[2]-a[2])*u,X=r.x+x*cs+z*sn,Z=r.z-x*sn+z*cs,H=y+Y,rx=x*wc+z*wn,rz=-x*wn+z*wc;
 hit(R-H,n,'地面');for(const q of B)if(!(n==='手里的东西'&&q.bin))hit(R-boxDist(X,H,Z,q),n,q.who);
 for(const q of SELF.torso)hit(R-boxDist(x,y,z,q),n,'自己的躯干');for(const q of SELF.base)hit(R-boxDist(rx,H,rz,q),n,'自己的车身');if(w.tray&&n!=='手指'&&n!=='手里的东西')hit(R-boxDist(rx,H,rz,SELF.tray),n,'自己的筐');if(n!=='上臂'||SELF.mast)for(const q of mst)hit(R-boxDist(rx,H,rz,q),n,'升降柱');
 if(r.legs>.9&&!SPEC.noLegs)for(const f of feet)hit(R+.014-segDist(X,H,Z,f[0],f[1]),n,'自己的支脚');
 if(!i)for(const c of caps[1])hit(R+c[3]-segDist(x,y,z,c[1],c[2]),n,'另一只手臂')}}
/* 两只手端着的东西 */
if(w.duo())for(const [y,z,R] of w.duoShape(r.q.right,{kind:w.hold.right.kind,om:w.om})){const X=r.x+z*sn,Z=r.z+z*cs;hit(R-y-Y,'两手端着的东西','地面');for(const q of B)if(!q.bin)hit(R-boxDist(X,y+Y,Z,q),'两手端着的东西',q.who);for(const q of SELF.torso)hit(R-boxDist(0,y,z,q),'两手端着的东西','自己的躯干');for(const q of SELF.base)hit(R-boxDist(0,y+Y,z,q),'两手端着的东西','自己的车身')}
/* 车身、躯干、头、升降柱、筐 */
for(const [q,wst,y0] of [...SELF.base.map(q=>[q,0,0]),...(w.tray?[[SELF.tray,0,0]]:[]),...SELF.torso.map(q=>[q,1,Y]),...(SELF.mast?mst.map(q=>[q,0,0]):[])]){const s=wst?sn:yn,c=wst?cs:yc;for(const x of [q[0],0,q[1]])for(const z of [q[4],(q[4]+q[5])/2,q[5]])for(const y of [q[2],(q[2]+q[3])/2,q[3]]){const X=r.x+x*c+z*s,Z=r.z-x*s+z*c;for(const b of B)hit(-boxDist(X,y+y0,Z,b),wst?'躯干和头':'车身',b.who)}}
return out};

/* 装进检查脚本：每 0.05 秒看一次，累计每类的秒数和最深处 */
module.exports.tally=(lim)=>{const S={};let bad=0,max=0;return{see(w,s,dt=.05){const c=module.exports(w,lim);let any=0;for(const k in c){any=1;const v=S[k]||=[0,0,new Set()];v[0]+=dt;v[1]=Math.max(v[1],c[k]);v[2].add(s);max=Math.max(max,c[k])}if(any)bad+=dt;return any},out:()=>({sec:+bad.toFixed(2),deepest:+(max*100).toFixed(1),list:Object.entries(S).sort((a,b)=>b[1][1]-a[1][1]).map(([k,v])=>[k,+v[0].toFixed(2),+(v[1]*100).toFixed(1),[...v[2]]])})}};
