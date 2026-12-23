"""地形和野外：岩石、悬崖、水体、蘑菇、花草、灌木、海滩、雪地和奇异植物"""
from kit import *
from plants import blob,leaf,grassb,trunk,crown,branch,GR,GD2,GL,SO,BK
from garden import flower
from living import sup
WH,RD,YL,GN,PU,PK,OR,BL,DK,CY='#f8f5ee','#d8402f','#f5c23a','#4c9458','#8a5ab0','#f49ab8','#ee8238','#4f7fc8','#262b34','#4fb0b4'
ST='#8f9490'; SND='#ecd9a4'
def dm(tag): return lambda *a,**k:item(*a[:3],k.pop('cat','nature'),a[3],**(dict(themes=('自然',tag),q=.0011,maxh=14)|k))
rk,cl,wa,mu,fl,bs,bc,sn,od=dm('岩石'),dm('悬崖'),dm('水体'),dm('蘑菇'),dm('花草'),dm('灌木'),dm('海滩'),dm('雪地'),dm('奇异')
cut=lambda m,y=0:(lambda n:n)(M(np.c_[m.v[:,0],np.maximum(m.v[:,1],y),m.v[:,2]],m.f,m.c))
def rc(k,r,p,sq=(1,1,1),c=ST,s=1,hull=None,a=0): k.add(cut(rock(r,c,s,sq).rot('y',a).at(*p)),hull)
# 岩石
@rk('rock-flat-slab','扁石板','Flat Rock','可以坐的扁平大石')
def _(k): rc(k,.75,(0,.15,0),(1.3,.36,1),s=3); rc(k,.22,(.85,.08,.3),(1,.7,1),tone(ST,.08),5); k.add(blob(.22,GR,2,(1.3,.25,1),.14,5,1).at(-.3,.42,.05),False)
@rk('rock-tall-spire','尖岩柱','Rock Spire','高耸的尖岩')
def _(k): rc(k,.75,(0,.55,0),(.85,1.2,.8),s=7); rc(k,.55,(.05,1.45,0),(.75,1.4,.7),tone(ST,.05),9,a=40); rc(k,.32,(.02,2.25,0),(.7,1.6,.7),tone(ST,-.05),4,a=80); rc(k,.32,(-.7,.18,.35),(1,.8,1),tone(ST,.08),2)
@rk('rock-stack-balanced','平衡石','Balanced Rocks','叠起来的大石块')
def _(k): y=0; [rc(k,r,(x,yy,0),sq,tone('#a8784f',t),s,a=a) for r,x,yy,sq,t,s,a in((.75,0,.32,(1.1,.62,1),0,3,0),(.42,.08,.95,(1,.8,1),.08,6,50),(.62,-.05,1.52,(1.25,.6,1.05),-.06,8,20))]
@rk('rock-arch-small','小石拱','Small Rock Arch','可穿过的石拱')
def _(k): P=[(-1.1,0,0),(-1.05,.8,0),(-.65,1.55,0),(0,1.85,0),(.65,1.6,0),(1.05,.85,0),(1.15,0,0)]; m=tube(P,[.48,.40,.36,.34,.36,.40,.50],ST,9,26); m.v=m.v+.09*np.c_[noise(m.v,2.4,1),noise(m.v,2.4,2),noise(m.v,2.4,3)]; k.add(cut(m),False); [k.h.__setitem__(n,[box(w,h,.75,ST,0).at(x,y,0).v]) for n,w,h,x,y in(('l',.8,1.5,-.98,0),('r',.8,1.5,1.0,0),('t',1.6,.6,0,1.5))]; [k.add(blob(r,GR,i,(1.4,.3,1),.14,5,1).at(x,y,0),False) for i,(x,y,r) in enumerate(((-.1,2.17,.28),(-.95,1.35,.16)))]
@rk('rock-crystal-geode','水晶晶洞','Geode Rock','裂开露出紫晶的岩石')
def _(k): m=rock(.8,ST,5,(1,.9,.8)).at(0,.55,0); m.v[:,2]=np.minimum(m.v[:,2],.18); k.add(cut(m)); k.add(sph(1,'#5a3a7a',18,8,(.50,.46,.06)).at(0,.60,.18),False); g=np.random.default_rng(4); [k.add(lathe([(r,0),(r*.9,h*.6),(0,h)],('e#b07aff','e#c89aff','e#9a5af0')[i%3],6).rot('x',90+g.uniform(-26,26)).rot('y',g.uniform(-26,26)).at(.40*math.sqrt((i+.5)/16)*math.sin(i*2.4),.60+.36*math.sqrt((i+.5)/16)*math.cos(i*2.4),.18),False) for i in range(16) for r,h in[(g.uniform(.05,.08),g.uniform(.12,.24))]]
@rk('rock-sandstone-layers','层叠砂岩','Layered Sandstone','条纹砂岩台地')
def _(k): g=np.random.default_rng(3); [k.add(cut(cyl(r,.24,c,n=11,b=.04,r2=r*.96).rot('y',i*17).sc(1,1,.8).at(0,.23*i,0)),f'{i}') for i,(r,c) in enumerate(zip((1.15,1.08,1.12,.98,1.02,.85),('#c87a4a','#dca06a','#b8683e','#e0ae7a','#c87a4a','#dca06a')))]
@rk('rock-mossy-cluster','青苔石群','Mossy Rock Cluster','长满青苔的石群')
def _(k): [(rc(k,r,(x,r*.42,z),(1,.8,1),tone(ST,t),s,a=a),k.add(blob(r*.72,(GR,'#7ab04a')[s%2],s,(1.05,.28,1),.12,3/r*.35,1).at(x,r*1.10,z),False)) for x,z,r,t,s,a in((0,0,.55,0,3,0),(.72,.18,.36,.06,5,30),(-.62,.25,.32,-.05,6,60),(.2,.62,.24,.08,8,10))]
@rk('rock-lava-basalt','玄武岩柱','Basalt Columns','六棱玄武岩柱群')
def _(k): g=np.random.default_rng(6); [k.add(cyl(.235,h,tone('#5a5e68',g.uniform(-.1,.12)),n=6,b=.02).rot('y',30).at(.41*(i+.5*(j%2)),0,.355*j),'b' if (i+j)%2==0 else False) for i in range(-2,3) for j in range(-1,2) for h in[g.uniform(.35,1.5)*(1.3-.25*abs(i))]]
@rk('rock-face-stone','笑脸石','Smiling Stone','带笑脸的圆石头')
def _(k): k.add(cut(blob(.42,'#a8a8a0',4,(1.1,.85,1),.04,3,3).at(0,.30,0))); [k.add(sph(1,DK,9,6,(.035,.05,.02)).at(s*.13,.36,.41),False) for s in(-1,1)]; k.add(tube([(-.09,.24,.425),(0,.20,.435),(.09,.24,.425)],.014,DK,6,10),False); [k.add(sph(1,'#e8a090',8,5,(.045,.028,.012)).rot('y',s*30).at(s*.22,.26,.365),False) for s in(-1,1)]; k.add(join([cyl(.012,.12,GN,n=5),leaf(.12,.07,GR,.2,.2,4).rot('x',-30).rot('y',70).at(0,.10,0),leaf(.12,.07,GR,.2,.2,4).rot('x',-30).rot('y',250).at(0,.10,0)]).at(0,.63,0),False)
# 悬崖
def cliff(k,W,H,D,c='#9a7a5a',top=GR,seed=1,x=0,z=0,n='c'):
    g=np.random.default_rng(seed); k.add(box(W,H,D,tone(c,-.12),.02).at(x,0,z),n); k.add(box(W+.06,.20,D+.06,top,.06).at(x,H-.06,z),False); m=int(W*H*2.6)
    for i in range(m): w=g.uniform(.35,.65); h=g.uniform(.22,.45); px=g.uniform(-W/2+w/2,W/2-w/2); py=g.uniform(.0,H-.35); k.add(box(w,h,.16,tone(c,g.uniform(-.10,.12)),.05).at(x+px,py,z+D/2),False)
    for i in range(int(W/.28)): k.add(box(.22,.12+.10*((i*7+seed)%3),.06,top,.03).at(x-W/2+.14+.28*i,H-.16-.10*((i*7+seed)%3),z+D/2+.05),False)
@cl('cliff-straight','悬崖直段','Cliff Straight','草顶悬崖直段',origin='grid')
def _(k): cliff(k,2,2,2)
@cl('cliff-corner-outer','悬崖外角','Cliff Outer Corner','草顶悬崖外角',origin='grid')
def _(k): cliff(k,2,2,2,seed=3); g=np.random.default_rng(5); [k.add(box(.16,h,w,tone('#9a7a5a',g.uniform(-.1,.12)),.05).at(1.0,py,pz),False) for w,h,py,pz in[(g.uniform(.35,.65),g.uniform(.22,.45),g.uniform(0,1.6),g.uniform(-.7,.7)) for _ in range(10)]]; [k.add(box(.06,.12+.10*((i*5)%3),.22,GR,.03).at(1.05,1.84-.10*((i*5)%3),-.86+.28*i),False) for i in range(7)]
@cl('cliff-corner-inner','悬崖内角','Cliff Inner Corner','草顶悬崖内角',origin='grid')
def _(k): cliff(k,2,2,1,seed=4,z=-.5,n='a'); k.add(box(1,2,1,tone('#9a7a5a',-.12),.02).at(-.5,0,.5),'b'); k.add(box(1.06,.20,1.06,GR,.06).at(-.5,1.94,.5),False); gg=np.random.default_rng(3); [k.add(box(w,h,.16,tone('#9a7a5a',gg.uniform(-.1,.12)),.05).at(px,py,1.0),False) for w,h,px,py in[(gg.uniform(.3,.5),gg.uniform(.22,.42),gg.uniform(-.75,-.25),gg.uniform(0,1.55)) for _ in range(5)]]; [k.add(box(.22,.12+.10*((i*7)%3),.06,GR,.03).at(-.86+.28*i,1.84-.10*((i*7)%3),1.05),False) for i in range(4)]; g=np.random.default_rng(8); [k.add(box(.16,h,w,tone('#9a7a5a',g.uniform(-.1,.12)),.05).at(0,py,pz),False) for w,h,py,pz in[(g.uniform(.3,.5),g.uniform(.22,.45),g.uniform(0,1.6),g.uniform(.25,.75)) for _ in range(6)]]
@cl('cliff-snow','雪顶悬崖','Snow Cliff','积雪悬崖段',origin='grid')
def _(k): cliff(k,2,2,2,'#8a98a8','#f4f8fb',6)
@cl('cliff-desert','沙漠悬崖','Desert Cliff','沙岩悬崖段',origin='grid')
def _(k): cliff(k,2,2,2,'#c88a54','#ecd09a',7)
@cl('cliff-stairs','山崖石阶','Cliff Stairs','通往崖顶的石阶',origin='grid')
def _(k): cliff(k,2,2,.6,seed=9,z=-.7,n='c'); [k.add(box(1.2,.25*(i+1),.26,tone('#a8a094',.05*(i%2)),.02).at(0,0,.95-.24*i),f's{i}') for i in range(7)]; [rc(k,.30,(s*.80,.18,.3),(1,.9,1.3),tone('#9a7a5a',.05),4+s) for s in(-1,1)]
@cl('cliff-cave-hole','山洞崖壁','Cliff with Cave','带山洞的悬崖',origin='grid')
def _(k): c='#9a7a5a'; [k.add(box(.55,2,2,tone(c,-.12),.02).at(s*.725,0,0),f'{s}') for s in(-1,1)]; k.add(box(.92,.65,2,tone(c,-.12),.02).at(0,1.35,0),'t'); k.add(box(.9,1.36,.05,'#1f1a18',0).at(0,0,-.6),False); k.add(box(2.06,.20,2.06,GR,.06).at(0,1.94,0),False); [rc(k,.24,(-.52*math.cos(a),.55+.78*math.sin(a),1.0),(1,1,.7),tone(c,(-.05,.08)[i%2]),i,False) for i,a in enumerate(np.linspace(-.5,PI+.5,11))]; [k.add(box(.22,.12+.10*((i*7)%3),.06,GR,.03).at(-.86+.28*i,1.84-.10*((i*7)%3),1.05),False) for i in range(7)]
# 水体
@wa('waterfall-tall','高瀑布','Tall Waterfall','从崖顶落下的瀑布',maxh=10)
def _(k): cliff(k,2.6,3,1.2,seed=11); k.add(ext([(-.45,0),(.45,0),(.40,.8),(-.40,.8)],.06,'#8ad4ee',.01).rot('x',-90).at(0,3.18,.55),False); m=box(.86,3.05,.12,'#8ad4ee',.03).at(0,.05,.78); k.add(m,False); [k.add(box(.05,.9+.4*(i%3),.02,WH,0).at(-.34+.115*i,.7+.3*((i*3)%4)*.5,.845),False) for i in range(7)]; k.add(sph(1,'#6ac4e4',24,6,(1.1,.06,.7)).at(0,.03,1.2),False); [k.add(sph(r,WH,8,6).at(x,.06,.88+z),False) for x,z,r in((-.4,.02,.13),(-.15,.08,.16),(.15,.05,.15),(.4,.02,.12))]
@wa('spring-hot','温泉','Hot Spring','冒热气的石砌温泉',themes=('自然','水体','日式'))
def _(k): k.add(cyl(1.0,.10,'#7ad0d8',n=28,b=0).at(0,.10,0),'w'); [rc(k,r,(1.08*math.cos(a),r*.45,1.0*math.sin(a)),(1,.8,1),tone(ST,t),i,a=i*50) for i,(a,r,t) in enumerate(zip(np.arange(13)*TAU/13,(.26,.22,.28,.24,.20,.27,.23,.26,.21,.28,.24,.22,.25),(0,.08,-.05)*5))]; [k.add(tube([(x,.2,z),(x+.06,.45,z),(x-.05,.70,z),(x+.03,.95,z)],[.02,.05,.045,.004],'g#f4f8fb',7,16),False) for x,z in((-.35,.1),(.2,-.25),(.4,.25))]; k.add(join([cyl(.16,.03,WL_,n=16),cyl(.05,.10,WH,n=10).at(.03,.03,0)]).at(-.25,.20,.45),False)
WL_='#b0804e'
@wa('stream-stepping','溪流踏石','Stream with Stones','有踏脚石的溪流段',origin='grid')
def _(k): k.add(box(2,.30,2,'#9a7a5a',.01).at(0,-.36,0)); k.add(box(2,.02,1.1,'#6ac4e4',0).at(0,-.055,0),False); [k.add(box(2,.10,.46,GR,.03).at(0,-.07,s*.77),f'g{s}') for s in(-1,1)]; [rc(k,.22,(x,-.05,z),(1.1,.5,1),tone(ST,.05*(-1)**i),i,f's{i}') for i,(x,z) in enumerate(((-.1,-.38),(.1,.0),(-.05,.38)))]; [k.add(box(.30,.004,.02,WH,0).at(x,-.04,z),False) for x,z in((-.6,-.2),(.6,.25),(-.65,.3),(.55,-.3))]; [k.add(join([cyl(.008,.35,GN,n=4).rot('z',4*i-6) for i in range(4)]+[cyl(.018,.09,'#7a4a2a',n=7).at(.0,.32,0)]).at(x,-.02,z),False) for x,z in((-.8,-.58),(.75,.6))]
@wa('puddle-rain','雨水坑','Rain Puddle','路面小水坑')
def _(k): k.add(ext([((.55+.10*math.sin(3*a)+.06*math.cos(5*a))*math.cos(a),(.42+.08*math.cos(2*a))*math.sin(a)) for a in np.arange(26)*TAU/26],.012,'#8ac8e0',.003).rot('x',-90).at(0,.006,0)); [k.add(torus(r,.005,WH,22,4).sc(1,1,.8).at(x,.013,z),False) for x,z,r in((-.15,.05,.10),(-.15,.05,.05),(.20,-.08,.07))]
@wa('geyser','间歇泉','Geyser','喷发的间歇泉')
def _(k): k.add(cut(lathe([(.75,0),(.55,.10),(.32,.25),(.20,.28),(.14,.15),(0,.12)],'#c8b89a',16).warp(lambda v:v+.05*np.c_[noise(v,3,1),0*v[:,0],noise(v,3,3)]))); k.add(torus(.52,.05,'#e8a04a',22,5,.5).at(0,.11,0),False); k.add(lathe([(.10,.18),(.13,.9),(.20,1.6),(.12,1.9),(0,2.0)],'g#d8f0f8',14),False); [k.add(sph(r,'#f4fafc',9,6).at(x,y,z),False) for x,y,z,r in((0,1.85,0,.22),(.18,1.65,.08,.15),(-.18,1.70,-.05,.16),(.05,2.05,-.08,.15),(-.08,1.55,.16,.12))]
# 蘑菇
def shroom(h,r,cap,dots=0,stem='#f4ead4',s=1): return join([lathe([(.30*r,0),(.22*r,h*.4),(.26*r,h)],stem,12),lathe([(.26*r,h*.96),(r,h*.90),(r*1.05,h*.98),(r*.75,h+r*.45),(r*.3,h+r*.66),(0,h+r*.70)],cap,18)]+[sph(1,WH,8,4,(r*.13,r*.03,r*.13)).rot('x',t).rot('y',a).at(R_*r*math.sin(math.radians(a)),h+y*r,R_*r*math.cos(math.radians(a))) for a,t,R_,y in((0,42,.80,.40),(72,40,.82,.38),(144,44,.80,.40),(216,40,.82,.38),(288,42,.80,.40),(30,12,.30,.665)) if dots])
@mu('mushroom-fly-agaric','毒蝇伞','Fly Agaric','三朵红白蘑菇')
def _(k): [k.add(shroom(h,r,RD,1).rot('z',t).at(x,0,z),f'{x}') for x,z,h,r,t in((0,0,.22,.15,0),(.18,.06,.13,.09,-10),(-.14,.10,.09,.065,12))]; grassb(k,8,.20,.10,(GR,GL),2,.012)
@mu('mushroom-morel','羊肚菌','Morel Mushrooms','蜂窝帽羊肚菌')
def _(k): [k.add(join([cyl(.032*s,.09*s,'#f0e4c8',n=10,r2=.026*s),blob(.055*s,'#a87a4a',i,(.9,1.35,.9),.20,34/s,2).at(0,.145*s,0)]).at(x,0,z),f'{i}') for i,(x,z,s) in enumerate(((0,0,1.2),(.11,.04,.85),(-.09,.07,.7)))]
@mu('mushroom-shelf','层孔菌','Shelf Fungus','长在树桩上的层孔菌')
def _(k): k.add(cyl(.24,.55,BK,n=14,r2=.21)); k.add(cyl(.20,.008,'#d8b078',n=14,b=0).at(0,.548,0),False); [k.add(join([sph(1,c,14,6,(.13*s,.030*s,.11*s)),sph(1,'#f4e0b8',14,4,(.115*s,.016*s,.10*s)).at(0,-.018*s,.004)]).at(0,y,.21).rot('y',a),False) for i,(y,a,s,c) in enumerate(((.16,0,1.1,'#d8803a'),(.28,28,.95,'#e09a4a'),(.40,-8,.85,'#d8803a'),(.22,-70,.9,'#e09a4a'),(.36,95,.9,'#d8803a')))]; k.add(blob(.12,GR,3,(1.4,.3,1),.14,9,1).at(.05,.56,0),False)
@mu('mushroom-ring-fairy','仙女环','Fairy Ring','围成圈的小蘑菇')
def _(k): k.add(cyl(.78,.03,GL,n=26,b=.01)); [k.add(shroom(.09+.03*(i%3),.055+.012*(i%2),('#f4c8a0','#e8a0b0','#f0e0c0')[i%3]).at(.62,.02,0).rot('y',i*30),False) for i in range(12)]; [k.add(sph(.012,'e#fff4a0',6,4).at(x,y,z),False) for x,y,z in((.1,.25,.1),(-.2,.35,-.05),(.05,.45,-.2),(.25,.3,-.15))]
@mu('mushroom-tower-blue','蓝光巨菇','Blue Glow Mushrooms','发光的高蘑菇',themes=('自然','蘑菇','奇异'))
def _(k): [k.add(join([tube([(0,0,0),(b,h*.5,0),(0,h,0)],[.075*s,.05*s,.045*s],'#c8d8e8',10,14),lathe([(.05*s,h-.02),(.26*s,h-.06),(.27*s,h-.02),(.16*s,h+.10*s),(0,h+.14*s)],'e#6ab8ff',18)]+[sph(1,'e#c8f0ff',7,4,(.03*s,.008,.03*s)).at(.17*s*math.cos(a),h+.075*s,.17*s*math.sin(a)) for a in np.arange(5)*TAU/5]).at(x,0,z),f'{x}') for x,z,h,s,b in((0,0,1.15,1.2,.06),(.32,.12,.75,.9,-.05),(-.28,.18,.55,.75,.04))]
@mu('mushroom-puffball','马勃菌','Puffballs','圆滚滚的马勃菌')
def _(k): [k.add(cut(blob(r,'#f4ecdc',i,(1,.92,1),.03,12,2).at(x,r*.80,z)),f'{i}') for i,(x,z,r) in enumerate(((0,0,.16),(.24,.08,.10),(-.18,.14,.08)))]; grassb(k,10,.28,.10,(GR,GL),4,.012)
# 花草
def patch(id,zh,en,desc,mk,n=9,R=.32,h=(.22,.36),gr=1,th=('自然','花草')):
    @fl(id,zh,en,desc,themes=th)
    def _(k):
        g=np.random.default_rng(len(id)); gr and grassb(k,14,R*.95,.14,(GR,GL),3,.014)
        for i in range(n): a=i*2.39996; r=R*math.sqrt((i+.5)/n); H=g.uniform(*h); t=g.uniform(-10,10); k.add(mk(H,i,g).rot('z',t).at(r*math.sin(a),0,r*math.cos(a)),'p' if i<5 else False)
st=lambda h,c=GN,r=.006:cyl(r,h,c,n=5,b=0)
lf2=lambda h,L=.12,w=.035:[leaf(L,w,GR,.3,.2,3).rot('x',-50).rot('y',a).at(0,h,0) for a in(30,210)]
patch('flowers-bluebell','风铃草','Bluebells','垂头的蓝色风铃草',lambda h,i,g:join([tube([(0,0,0),(0,h*.7,0),(.03,h,0),(.07,h*.96,0)],.005,GN,5,12)]+[lathe([(.004,-.01),(.017,-.034),(.020,-.034),(.016,-.012),(.006,0)],('#6a7ae0','#8a9af0')[j%2],7).at(.02+.022*j,h*(.98-.03*j)-.005,0) for j in range(3)]+lf2(.01)))
patch('flowers-cosmos','波斯菊','Cosmos','细长花茎的波斯菊',lambda h,i,g:join([st(h),flower(.055,(PK,WH,'#c84a8a')[i%3],YL,8).rot('x',18).at(0,h,0)]+lf2(h*.4,.08,.012)),h=(.35,.55))
patch('flowers-thistle','蓟花','Thistle','带刺紫色蓟花',lambda h,i,g:join([st(h,'#7a9a6a',.009),sph(.030,'#6a8a5a',9,6).at(0,h,0),lathe([(.020,0),(.034,.045),(.0,.040)],'#b05ac8',9).at(0,h+.015,0)]+[leaf(.13,.045,'#7a9a6a',.2,.3,3).rot('x',-20).rot('y',a).at(0,h*q,0) for a,q in((20,.2),(200,.35),(110,.5))]),n=6,h=(.30,.50))
patch('flowers-foxglove','毛地黄','Foxglove','粉色铃花穗毛地黄',lambda h,i,g:join([st(h,GN,.008)]+[lathe([(.004,-.01),(.016,-.038),(.020,-.040),(.014,-.014),(.006,0)],(PK,'#c86ab8')[i%2],7).rot('x',-52).rot('y',j*130).at(.012*math.sin(math.radians(j*130)),h*(.45+.05*j),.012*math.cos(math.radians(j*130))) for j in range(11)]+[leaf(.18,.07,GR,.3,.2,3).rot('x',-24).rot('y',a).at(0,.03,0) for a in(0,120,240)]),n=5,h=(.6,.85))
patch('flowers-snowdrop','雪滴花','Snowdrops','白色雪滴花',lambda h,i,g:join([tube([(0,0,0),(0,h*.8,0),(.02,h,0),(.04,h*.93,0)],.004,GN,5,12),*[leaf(.040,.018,WH,-.15,.1,3).rot('x',70).rot('y',a).at(.04,h*.93,0) for a in(0,120,240)],sph(.007,GN,6,4).at(.04,h*.93,0)]+lf2(.0,.12,.018)),h=(.14,.22),th=('自然','花草','雪地'))
patch('flowers-daffodil','水仙花','Daffodils','黄色喇叭水仙',lambda h,i,g:join([st(h),*[leaf(.050,.032,YL,-.05,.1,3).rot('x',-80).rot('z',a).rot('x',0).at(0,h,.0) for a in range(0,360,60)],lathe([(.010,0),(.018,.022),(.024,.034),(.020,.034),(.008,.008)],OR,10).rot('x',90).at(0,h,.008)]+lf2(.0,.24,.022)),h=(.28,.40))
patch('grass-pampas','蒲苇','Pampas Grass','羽毛状蒲苇草',lambda h,i,g:join([st(h,'#c8b87a',.006),lathe([(0,0),(.035,.06),(.030,.20),(0,.34)],'#f0e4c8',7).at(0,h-.08,0)]+[leaf(.55,.018,('#a8b86a','#8aa850')[j%2],.9,.1,5).rot('x',-66).rot('y',j*90+i*30).at(0,0,0) for j in range(3)]),n=8,R=.22,h=(.9,1.3),gr=0)
patch('grass-wheat-wild','野麦草','Wild Wheat Grass','金黄野草丛',lambda h,i,g:join([st(h,'#d8b85a',.004),lathe([(0,0),(.011,.02),(.009,.07),(0,.10)],'#e8c86a',6).at(0,h-.02,0)]),n=26,R=.30,h=(.35,.60),gr=0)
patch('clover-patch','三叶草','Clover Patch','一片三叶草，藏着一株四叶',lambda h,i,g:join([st(h,GN,.004)]+[sph(1,('#5aa84a','#4a983f')[i%2],8,4,(.020,.004,.017)).at(0,0,.018).rot('y',a).at(0,h,0) for a in (range(0,360,120) if i!=4 else range(0,360,90))]),n=30,R=.30,h=(.05,.10),gr=0)
# 灌木
@bs('bush-hydrangea-big','绣球花丛','Hydrangea Bush','蓝紫大绣球花丛')
def _(k): crown(k,[(0,.36,0,.42),(.40,.28,.08,.30),(-.38,.28,-.05,.32)],GD2,12); [k.add(blob(.12,c,i,(1,.8,1),.18,16,2).at(x,y,z),False) for i,(x,y,z,c) in enumerate(((.05,.74,.18,'#7a8af0'),(-.25,.62,.22,'#a88af0'),(.32,.58,.24,'#6aa8f0'),(.55,.48,.10,'#a88af0'),(-.50,.52,.12,'#7a8af0'),(.0,.50,.40,'#f0a0d0'),(-.05,.72,-.20,'#6aa8f0')))]
@bs('bush-holly','冬青丛','Holly Bush','红果冬青丛',themes=('自然','灌木','圣诞'))
def _(k): crown(k,[(0,.34,0,.40),(.32,.26,.05,.28),(-.32,.26,-.05,.30)],'#2f6a3f',14); g=np.random.default_rng(4); [k.add(join([sph(.022,RD,7,5).at(dx,0,0) for dx in(-.016,.016)]+[sph(.022,RD,7,5).at(0,.02,0)]).at(.42*math.sin(a)*q,.36+.30*math.sqrt(max(0,1-q*q)),.38*math.cos(a)*q),False) for a,q in((i*2.4,math.sqrt((i+1)/15)) for i in range(14))]
@bs('bush-thorn','荆棘丛','Thorn Bush','暗色荆棘丛',themes=('自然','灌木','恐怖'))
def _(k): g=np.random.default_rng(5); [(lambda P:(k.add(tube(P,[.028,.024,.018,.006],'#5a4a4a',6,18),'t' if i<5 else False),[k.add(lathe([(.010,0),(0,.05)],'#7a6a5a',4).rot('x',g.uniform(40,120)).rot('y',g.uniform(0,360)).at(*CubicSpline(np.linspace(0,1,4),np.array(P))(t)),False) for t in(.25,.4,.55,.7,.85)]))([(.12*math.sin(a),0,.12*math.cos(a)),(.30*math.sin(a+.4),h,.30*math.cos(a+.4)),(.50*math.sin(a+.9),h*1.05,.50*math.cos(a+.9)),(.62*math.sin(a+1.3),h*.45,.62*math.cos(a+1.3))]) for i,(a,h) in enumerate(zip(np.arange(10)*TAU/10,g.uniform(.3,.65,10)))]
@bs('bush-blueberry','蓝莓丛','Blueberry Bush','结满蓝莓的矮丛')
def _(k): crown(k,[(0,.30,0,.36),(.28,.24,.05,.25),(-.28,.24,-.05,.26)],'#5a9a50',16); [k.add(sph(.026,('#3f4f9a','#5a6ab8')[i%2],8,6).at(.40*math.sin(i*2.4)*q,.32+.28*math.sqrt(max(0,1-q*q)),.36*math.cos(i*2.4)*q),False) for i in range(26) for q in[math.sqrt((i+1)/27)]]
@bs('hedge-flowering-low','开花矮篱','Flowering Low Hedge','开小花的矮树篱',origin='grid')
def _(k): k.add(box(2,.55,.5,GD2,.09)); g=np.random.default_rng(3); [k.add(sph(1,tone(GD2,g.uniform(.02,.16)),6,3,(.06,.05,.015)).at(g.uniform(-.92,.92),g.uniform(.06,.50),s*.25),False) for s in(-1,1) for _ in range(22)]; [k.add(flower(.040,(PK,WH,YL)[i%3],YL if i%3!=2 else OR,5).rot('x',90 if s else 0).at(g.uniform(-.9,.9),g.uniform(.12,.46) if s else .55,.265 if s else g.uniform(-.2,.2)),False) for i in range(22) for s in[i%2]]
# 海滩
@bc('beach-driftwood','漂流木','Driftwood','沙滩漂流木')
def _(k): c='#b8a48a'; k.add(cut(tube([(-.8,.10,0),(-.3,.14,.06),(.3,.12,-.04),(.85,.16,.10)],[.09,.12,.10,.05],c,10,24))); [k.add(tube(P,r,c,7,10),False) for P,r in(([(-.2,.16,.05),(-.1,.36,.16),(.05,.50,.20)],[.05,.035,.010]),([(.35,.14,-.03),(.50,.28,-.18),(.70,.32,-.26)],[.045,.03,.008]))]; k.add(blob(.8,SND,3,(1.3,.06,.7),.08,2,2),False)
@bc('beach-shell-conch','海螺','Conch Shell','粉口大海螺')
def _(k): T=np.linspace(0,1,44); R_=lambda t:.075*(1-t)**1.1; k.add(cut(tube([(.13-.24*t**.8,.105+R_(t)*math.cos(TAU*4*t),R_(t)*math.sin(TAU*4*t)) for t in T],[.085*(1-t)+.004 for t in np.linspace(0,1,10)],'#f2dcc0',12,110)),False); k.h['c']=[lathe([(.0,-.24),(.15,.10),(.08,.22)],SND,10).rot('z',-90).at(0,.105,0).v]; k.add(sph(1,'#f0a0a8',14,8,(.080,.080,.055)).rot('y',18).at(.165,.10,.055),False); k.add(sph(1,'#f2dcc0',14,9,(.060,.050,.050)).at(.215,.055,.0),False); [k.add(lathe([(.013,0),(0,.042)],'#e8c8a0',6).rot('z',20-14*i).at(.075-.034*i,.250-.034*i,0),False) for i in range(4)]
@bc('beach-crab-hole','沙洞和螃蟹','Crab Burrow','沙洞边的小螃蟹')
def _(k): k.add(cut(lathe([(.34,0),(.20,.08),(.12,.10),(.09,.04),(0,.03)],SND,18))); k.add(cyl(.085,.004,'#8a6a42',n=14,b=0).at(0,.045,0),False); k.add(join([sph(1,'#e0583a',14,8,(.055,.032,.042)).at(0,.045,0)]+[join([cyl(.004,.022,'#e0583a',n=5),sph(.009,DK,6,4).at(0,.024,0)]).at(s*.020,.070,.022) for s in(-1,1)]+[tube([(s*.05,.045,.02),(s*.09,.06,.045),(s*.075,.05,.085)],[.010,.012,.020],'#e0583a',7,10) for s in(-1,1)]+[tube([(s*.045,.04,z),(s*.085,.05,z*1.6),(s*.10,.0,z*2)],[.007,.006,.003],'#c84a30',5,8) for s in(-1,1) for z in(-.02,.0,.012)]).at(.17,.04,.16),'c')
@bc('beach-footprints','沙滩脚印','Sand Footprints','沙地上的一串脚印',origin='grid')
def _(k): k.add(box(2,.08,2,SND,.01).at(0,-.08,0)); [k.add(join([sph(1,tone(SND,-.14),12,4,(.055,.004,.12))]+[sph(1,tone(SND,-.14),7,3,(.014,.004,.016)).at(-.042+.021*j,0,.135-.006*abs(j-1)) for j in range(5)]).at(s*.11,.001,-.75+.38*i),False) for i in range(5) for s in[(-1)**i]]
@bc('beach-tide-pool','潮汐水洼','Tide Pool','有海星和海葵的潮池')
def _(k): k.add(cyl(.62,.10,'#5ac0d8',n=24,b=0),'w'); [rc(k,r,(.70*math.cos(a),r*.4,.66*math.sin(a)),(1,.75,1),tone('#8a8078',t),i,a=i*40) for i,(a,r,t) in enumerate(zip(np.arange(10)*TAU/10,(.22,.18,.24,.20,.19,.23,.18,.22,.2,.21),(0,.08,-.06)*4))]; k.add(join([leaf(.09,.05,OR,.05,.1,3,.4).rot('y',a) for a in range(0,360,72)]).at(.22,.11,.15),False); k.add(join([lathe([(.05,0),(.045,.05)],PU,10)]+[tube([(.03*math.cos(a),.05,.03*math.sin(a)),(.06*math.cos(a),.10,.06*math.sin(a))],[.008,.003],PK,5) for a in np.arange(8)*TAU/8]).at(-.20,.08,-.12),False); k.add(sph(1,'#f0c8b0',10,5,(.05,.018,.04)).at(-.05,.11,.28),False)
# 雪地
@sn('snow-pile-shoveled','铲雪堆','Shoveled Snow Pile','插着雪铲的雪堆')
def _(k): k.add(cut(blob(.62,'#f4f8fb',4,(1.2,.72,1),.10,2.6,3).at(0,.18,0))); k.add(join([cyl(.016,.75,WL_,n=7).at(0,.12,0),box(.26,.30,.02,RD,.01).at(0,-.16,0),tube([(-.06,.86,0),(.06,.86,0)],.014,RD,7)]).rot('z',-16).rot('x',-10).at(.2,.72,.1),False)
@sn('snow-ice-lake','冰湖地块','Frozen Lake Tile','有裂纹的冰面',origin='grid')
def _(k): k.add(box(2,.25,2,'#e8f0f6',.02).at(0,-.27,0)); k.add(ext([((.86+.05*math.sin(3*a))*math.cos(a),(.80+.06*math.cos(4*a))*math.sin(a)) for a in np.arange(28)*TAU/28],.03,'#a8dcf0',.004).rot('x',-90).at(0,-.012,0),False); [k.add(join([box(.008,.003,L,WH,0).at(0,0,L/2)]).rot('y',a).at(x,.005,z),False) for x,z,a,L in((0,0,20,.5),(0,0,130,.42),(0,0,255,.45),(.17,.47,70,.22),(-.32,-.12,300,.2))]
@sn('snow-igloo-blocks','雪砖堆','Snow Bricks','码好的雪砖')
def _(k): [k.add(box(.42,.22,.26,('#f0f6fa','#e2ecf4')[(i+j)%2],.03).at(-.44+.44*i+.22*(j%2),.21*j,0),f'{i}{j}') for j in range(3) for i in range(3-(j%2))]
@sn('ice-floe','浮冰','Ice Floe','漂浮的冰块')
def _(k): k.add(ext([((.95+.12*math.sin(2*a+1)+.06*math.cos(5*a))*math.cos(a),(.72+.08*math.cos(3*a))*math.sin(a)) for a in np.arange(12)*TAU/12],.28,'#c8ecf8',.05).rot('x',-90).at(0,.14,0)); k.add(ext([((.90+.12*math.sin(2*a+1)+.06*math.cos(5*a))*math.cos(a),(.67+.08*math.cos(3*a))*math.sin(a)) for a in np.arange(12)*TAU/12],.05,WH,.02).rot('x',-90).at(0,.29,0),False)
@sn('iceberg','冰山','Iceberg','蓝白冰山',maxh=16)
def _(k): [k.add(cut(rock(r,c,s,sq).at(x,y,z))) for r,c,s,sq,x,y,z in((1.4,'#c8e8f4',4,(1,1.35,.85),0,.9,0),(.95,'#dff2fa',7,(.9,1.5,.8),.9,.6,.2),(.8,'#b8dcee',9,(1.1,1.0,.9),-.95,.4,.25))]; k.add(cyl(2.0,.04,'#7ac4e0',n=26,b=0),False)
# 奇异植物
@od('plant-eye-stalk','眼球草','Eyestalk Plant','长眼睛的怪草',themes=('自然','奇异','恐怖'))
def _(k): [k.add(join([tube([(0,0,0),(b,h*.5,b*.5),(0,h,0)],[.030,.020,.018],'#7a9a5a',8,14),sph(.055,WH,14,10).at(0,h+.04,0),sph(1,c,10,7,(.026,.026,.014)).at(0,h+.045,.046),sph(1,DK,7,5,(.011,.016,.010)).at(0,h+.045,.056)]+[leaf(.08,.05,'#8a5a8a',.2,.2,3).rot('x',-10).rot('y',a).at(0,h-.005,0) for a in(0,120,240)]).rot('y',r).at(x,0,z),f'{x}') for x,z,h,b,r,c in((0,0,.55,.08,0,OR),(.22,.06,.36,-.06,30,'#6ab0e0'),(-.20,.08,.42,.05,-25,'#7ac05a'))]; [k.add(leaf(.24,.09,'#5a7a4a',.3,.2,4).rot('x',-16).rot('y',a).at(0,.01,0),False) for a in range(0,360,60)]
@od('plant-spiral-fern','螺旋蕨','Spiral Fern','卷曲的巨大蕨芽',themes=('自然','奇异'))
def _(k): [k.add(tube([(0,0,0),(-.05*s,.35*s,0),(0,.70*s,0)]+[(.16*s-(.16*s)*(1-t*.88)*math.cos(TAU*1.6*t),.70*s+(.16*s)*(1-t*.88)*math.sin(TAU*1.6*t)*1.0,0) for t in np.linspace(.12,1,14)],[.055*s,.050*s,.045*s,.035*s,.020*s],c,9,60).rot('y',a).at(x,0,z),f'{x}') for x,z,s,a,c in((0,0,1.3,0,'#6ab05a'),(.30,.10,.9,140,'#7ac06a'),(-.26,.14,.75,220,'#5aa04a'))]
@od('plant-lantern-pods','灯笼果','Lantern Pods','发光灯笼果植物',themes=('自然','奇异'))
def _(k): k.add(tube([(0,0,0),(.05,.5,0),(-.02,.95,0),(.12,1.25,0)],[.035,.028,.022,.012],'#5a7a4a',8,20),'t'); [(k.add(tube([(x0,y0,0),((x0+x)/2,y0+.08,z/2),(x,y0-.02,z)],.010,'#5a7a4a',5,8),False),k.add(lathe([(0,-.14),(.035,-.12),(.055,-.07),(.035,-.02),(0,0)],'e#ffb04a',8).at(x,y0-.02,z),False)) for x0,y0,x,z in((.05,.55,.28,.10),(.02,.75,-.26,.08),(0,.95,.20,-.18),(.05,1.10,-.15,-.15),(.12,1.24,.30,.0))]; [k.add(leaf(.22,.10,GR,.2,.2,4).rot('x',-20).rot('y',a).at(.02,y,0),False) for a,y in((60,.3),(200,.42),(320,.65),(100,.88))]
@od('plant-crystal-flower','水晶花','Crystal Flower','晶莹的水晶花',themes=('自然','奇异'))
def _(k): k.add(tube([(0,0,0),(.03,.25,0),(0,.48,0)],[.022,.016,.014],'#4a8a8a',8,12),'s'); [k.add(lathe([(0,0),(.030,.05),(0,.17)],('e#8fe0ff','e#c0a0ff')[i%2],5).rot('x',42 if i<6 else 14).rot('y',i*60+(30 if i>=6 else 0)).at(0,.48,0),False) for i in range(9)]; k.h['f']=[sph(.15,CY,8,5).at(0,.55,0).v]; k.add(sph(.030,'e#fff4c0',9,6).at(0,.51,0),False); [k.add(lathe([(0,0),(.028,.06),(0,.18)],'#4a9a9a',5).rot('x',62).rot('y',a).at(0,.04,0),False) for a in(20,140,260)]
@od('plant-cotton-cloud','棉云草','Cloud Cotton','长云朵的草',themes=('自然','奇异','童话'))
def _(k): [k.add(join([st(h,GN,.010)]+[sph(r,WH,10,7).at(x,h+y,z) for x,y,z,r in((0,.03,0,.075),(.06,.0,.02,.055),(-.06,.0,-.02,.058),(.0,.0,.06,.05))]).at(px,0,pz),f'{px}') for px,pz,h in((0,0,.55),(.22,.08,.38),(-.20,.12,.45))]; [k.add(leaf(.18,.05,GR,.3,.2,3).rot('x',-40).rot('y',a).at(0,.02,0),False) for a in range(0,360,72)]
