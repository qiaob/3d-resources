/* 有人在家：独立检查，不用程序自己的限速函数。每 0.05 秒量一次“人到机身或手臂的空隙”（人按半径 0.15 米，机身 0.2 米）
   node person.js a b ；DIR 选程序目录，环境变量 DESIGN=95e0 用旧设计，默认 K4
   严格 = 一越线就算；宽限 = 越线 0.5 秒后还没做到才算（0.2 秒发现 + 0.3 秒刹停） */
const D=process.env.DIR||'.';require(D+'/world.js');require(D+'/brain.js');const {World,SPEC}=TidyWorld,{Runner}=TidyBrain;const [a,b]=[+process.argv[2],+process.argv[3]],GR=.5;
const seg=(p,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz||1e-9,u=Math.max(0,Math.min(1,((p.x-a[0])*dx+(p.z-a[1])*dz)/L));return Math.hypot(p.x-a[0]-dx*u,p.z-a[1]-dz*u)};
const hand=(r,k,A)=>{const y=r.yaw+r.waist,sn=Math.sin(y),cs=Math.cos(y),s=k==='right'?1:-1,x=r.x+cs*s*SPEC.shoulderSide-sn*SPEC.shoulderFwd,z=r.z-sn*s*SPEC.shoulderSide-cs*SPEC.shoulderFwd;return[[x,z],[x+A.x*cs+A.z*sn,z-A.x*sn+A.z*cs]]};
(async()=>{const V={},M={sec:0,near15:0,near05:0,minMove:9,minAny:9,v15:0,v15hi:0,v05:0,mast15:0,arm15:0,arm05:0,high15:0,up15:0,asks:0,strong:0,strong05:0,cbNew:0,cbNear:0,heavy:0},hit=(k,s,late,x)=>{const v=V[k]||=[0,0,new Set(),0];v[0]++;if(late){v[1]++;v[2].add(s)}v[3]=Math.max(v[3],x||0);if(process.env.DBG&&!/800/.test(k))console.log(s,late?'迟':'',k,(+x).toFixed(2),dbg())};let dbg=()=>'';
for(let s=a;s<=b;s++){let w,q=null,t15=0,t05=0,big=false,strongIds=new Set(),cbOn=false;dbg=()=>w.t.toFixed(2)+' 看到空隙 '+w.gapSeen().toFixed(2)+' '+JSON.stringify(w.personAt())+' '+JSON.stringify(w.r).slice(0,150)+' away '+w.person.away+' '+JSON.stringify(w.vel);const snap=()=>{const r=w.r,H={};for(const k of ['right','left'])H[k]=hand(r,k,r.arm[k]);return{t:w.t,x:r.x,z:r.z,yaw:r.yaw,waist:r.waist,lift:r.lift,legs:r.legs,H,ay:{right:r.arm.right.y+r.lift,left:r.arm.left.y+r.lift},len:['right','left'].map(k=>Math.hypot(r.arm[k].x,r.arm[k].y,r.arm[k].z))}};
const chk=()=>{const c=snap(),o=q;q=c;const dt=c.t-(o?o.t:0);if(!o||dt<1e-3)return;M.sec+=dt;const P=w.personAt();const held=[w.hold.right,w.hold.left].filter(Boolean),duo=w.duo(),two=duo?2:1;for(const h of new Set(held)){if(h.mass>(h.full?.55:.5*two)+1e-9){if(!strongIds.has(h.id)){strongIds.add(h.id);M.strong++}}}
const far=c.len.filter(v=>v>SPEC.short+.012).length;if(!P){t15=t05=0;return}
const gap=Math.min(Math.hypot(P.x-c.x,P.z-c.z)-.2,seg(P,...c.H.right),seg(P,...c.H.left))-.15;M.minAny=Math.min(M.minAny,gap);t15=gap<1.5?t15+dt:0;t05=gap<.5?t05+dt:0;if(t15)M.near15+=dt;if(t05)M.near05+=dt;const l15=t15>GR,l05=t05>GR;
const v=Math.hypot(c.x-o.x,c.z-o.z)/dt,up=(c.lift-o.lift)/dt;let hv=0;for(const k of ['right','left'])hv=Math.max(hv,Math.hypot(c.H[k][1][0]-o.H[k][1][0]-(c.x-o.x),c.H[k][1][1]-o.H[k][1][1]-(c.z-o.z),c.ay[k]-o.ay[k]-(c.lift-o.lift))/dt);
if(v>.005)M.minMove=Math.min(M.minMove,gap);
if(t15){if(l15){M[c.lift>.03?'v15hi':'v15']=Math.max(M[c.lift>.03?'v15hi':'v15'],v);M.mast15=Math.max(M.mast15,Math.abs(up));M.arm15=Math.max(M.arm15,hv)}
 if(v>(c.lift>.03?.155:.305))hit(c.lift>.03?'1.5 米内、升降柱没落底，走得快过 0.15':'1.5 米内走得快过 0.3',s,l15,v);
 if(Math.abs(up)>.083)hit('1.5 米内升降快过 80 毫米/秒',s,l15,Math.abs(up));if(up>.003&&c.lift>.165)hit('1.5 米内还在往 160 mm 以上升',s,l15,c.lift);
 if(c.lift>.165){M.up15+=dt}if(c.lift>.81){M.high15+=dt;M.highMax=Math.max(M.highMax||0,t15);if(!t05&&up>-.003&&!c.len.some((v,i)=>v<o.len[i]-1e-4))hit('1.5 米内升降柱高过 800 mm，却没在收手或下降',s,l15,c.lift)}
 if(hv>.26)hit('1.5 米内手挥得快过 0.25（含转腰、转身）',s,l15,hv)}
if(t05){if(l05){M.v05=Math.max(M.v05,v);M.arm05=Math.max(M.arm05,hv)}if(v>.01)hit('0.5 米内还在走',s,l05,v);if(hv>.02)hit('0.5 米内手还在动',s,l05,hv);if(Math.abs(up)>.003)hit('0.5 米内升降柱还在动',s,l05,Math.abs(up));if(held.some(h=>h.mass>(h.full?.55:.5*two)+1e-9)){M.strong05+=dt;hit('0.5 米内用大力夹',s,l05,1)}}
};
w=new World({noDrops:!!process.env.FAST,seed:s,charge:80,person:true,wait:async(sec,cb)=>{const n=Math.max(1,Math.ceil(sec/.05-1e-6));for(let i=1;i<=n;i++){cb&&cb(i/n);chk()}}});
/* 配重手：伸出去之前，量人到它要扫过的线 */
for(const f of ['armBg','armTo']){const old=w[f].bind(w);w[f]=(k,p,...x)=>{if(p&&p.p===-180&&p.e===0){const G=TidyWorld.armFK(p,k==='right'?1:-1).G;p={...p};const p0=p;M.cbNew++;const P=w.personAt();if(P){const d=seg(P,...hand(w.r,k,{x:G[0],z:G[2]}))-.15;if(d<1.5){M.cbNear++;hit('配重手伸出时，人离它扫过的线不到 1.5 米',s,true,1.5-d)}}}return old(k,p,...x)}}
const r=new Runner(w),e=await r.rule(),z=w.score();M.asks+=w.asks||0;M.retreats=(M.retreats||0)+(w.retreats||0);console.log(s,e,z.ok+'/'+z.total,(w.t/60).toFixed(1),'分钟，等人',((w.by.people||0)/60).toFixed(1),'请人让开',w.asks||0)}
for(const k in M)M[k]=+M[k].toFixed(3);console.log('量到',JSON.stringify(M));console.log('违反 [严格次数, 宽限后次数, 种子, 最大值]',JSON.stringify(Object.entries(V).map(([k,v])=>[k,v[0],v[1],[...v[2]],+v[3].toFixed(2)]),null,0).replace(/\],\[/g,'],\n['))})().catch(e=>{console.error(e);process.exit(1)});
