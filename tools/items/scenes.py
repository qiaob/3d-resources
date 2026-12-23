"""用库里的物品拼好的小场景（切面布景）。只做摆放，物品本身见各自目录"""
from kit import *
import kit
from plants import blob,grassb,GR,GL,SO
import rooms
WH,DK,GY='#f4f1ea','#262b34','#9aa4b0'
SOLO={'floor','wall'}
def load(i):
    """取一件物品的网格和碰撞点，按它在库里的原点摆正"""
    r=REG[i]; k=Item(); r['fn'](k); P=k.p; A=np.concatenate([m.v for m in P]); o=r['origin']
    if o=='base': s=V(-(A[:,0].min()+A[:,0].max())/2,-A[:,1].min(),-(A[:,2].min()+A[:,2].max())/2)
    elif o=='wall': s=V(-(A[:,0].min()+A[:,0].max())/2,-(A[:,1].min()+A[:,1].max())/2,-A[:,2].min())
    elif o=='hang': s=V(0,-A[:,1].max(),0)
    else: s=V(0,0,0)
    return [m.at(*s) for m in P],{q:[v+s for v in x] for q,x in k.h.items()},r
def put(k,L):
    for n,(i,x,y,z,*e) in enumerate(L):
        a=e[0] if e else 0; s=e[1] if len(e)>1 else 1; P,H,r=load(i); T=lambda m:m.sc(s,s,s).rot('y',a).at(x,y,z); [k.add(T(m),False) for m in P]; tv=lambda v:T(M(v,[(0,0,0)],WH)).v
        if not H: continue
        if r['cat']=='buildings' or max(np.ptp(np.concatenate([m.v for m in P]),axis=0))>1.9:
            for q,x_ in H.items(): k.h[f'{n}_{q}']=[tv(v) for v in x_]
        else: k.h[f'{n}']=[tv(v) for x_ in H.values() for v in x_]
def scn(id,zh,en,desc,themes,L,base=None):
    if not base and id!='scene-street-corner': L=[(i,-x,y,z,-(e[0] if e else 0),*e[1:]) for i,x,y,z,*e in L]   # 侧墙放右边，默认机位看得见里面
    def fn(k):
        if base: base(k)
        put(k,L)
    item(id,zh,en,'scenes',desc,themes=themes,origin='keep',maxh=16,q=.0016,note='布景用到的每件物品在库里都有单独的模型，可以自己重新摆')(fn)
def room(fl,back,left,h=0): return [(fl,x,0,z) for x in(-1,1) for z in(-1,1)]+[(w,x,h,-2.1) for x,w in zip((-1,1),back)]+[(w,-2.1,h,z,90) for z,w in zip((1,-1),left)]+[('wall-corner-interior',-2.1,h,-2.1)]
def ground(c,w=4.4,d=4.4,g=0):
    def f(k):
        k.add(box(w,.30,d,SO,.03).at(0,-.32,0)); k.add(box(w,.10,d,c,.03).at(0,-.10,0),False)
        if g: grassb(k,g,w*.46,.16,(GR,GL),3)
    return f
W1,W2,WD_,WF='wall-plain-interior','wall-interior-window','wall-interior-door','wall-curtain-big-window'
scn('scene-bedroom','温馨卧室','Cozy Bedroom','床、衣柜、书桌齐全的卧室一角',('室内','日常'),room('floor-herringbone',(W2,W1),('wall-wallpaper-floral',WF))+[('double-bed',.45,0,-.95),('nightstand',-.75,0,-1.72),('desk-lamp',-.75,.55,-1.72),('round-rug',.4,.0,.9),('wardrobe',1.62,0,-1.70 if 0 else -.0,-90) if 0 else ('vanity-table',-1.62,0,1.1,90),('floor-lamp',1.72,0,-1.72),('teddy-bear',.45,.62,-.7),('beanbag',1.35,0,1.35,-30),('picture-frame',1.0,1.75,-1.99),('waste-basket',-1.75,0,.25)])
scn('scene-kitchen','家庭厨房','Home Kitchen','灶台、冰箱、餐桌的厨房一角',('室内','厨房'),room('floor-checker',('wall-subway-tile','wall-subway-tile'),(W2,'wall-subway-tile'))+[('fridge',-1.55,0,-1.62),('kitchen-counter',-.35,0,-1.68),('stove-oven',.95,0,-1.68),('range-hood',.95,2.05,-1.99),('square-table',.2,0,.55),('wooden-chair',.2,0,1.35,180),('wooden-chair',-.75,0,.55,90),('wooden-chair',1.15,0,.55,-90),('bread-basket',.0,.76,.45),('teapot',.42,.76,.7),('waste-basket',1.75,0,-1.0),('pendant-lamp',.2,2.75,.55)])
scn('scene-living-room','现代客厅','Living Room','沙发、电视、茶几的客厅一角',('室内','日常'),room('floor-herringbone',(WF,W1),('wall-wallpaper-stripe','wall-wallpaper-stripe'))+[('sofa',-1.45,0,0,90),('coffee-table',.05,0,0,90),('rug',.0,0,0,90),('monstera-pot',-1.6,0,-1.6),('bookshelf',1.3,0,-1.78),('arc-floor-lamp',-1.55,0,1.45,45),('armchair',.45,0,1.45,180),('teacup-set',.05,.44,.2),('open-book',.05,.44,-.25,30),('wall-clock',.62,2.1,-1.99) if 0 else ('picture-frame',-1.99,1.8,-.0,90)])
scn('scene-classroom','小学教室','Classroom','黑板、讲台和课桌椅',('室内','学校'),room('floor-wood',('wall-chalkboard','wall-chalkboard'),(W2,W2))+[('lectern',1.2,0,-1.25),('desk-globe',1.45,.99,-1.25),('student-desk-set',-1.1,0,.1,180),('student-desk-set',.1,0,.1,180),('student-desk-set',1.3,0,.1,180),('student-desk-set',-1.1,0,1.35,180),('student-desk-set',.1,0,1.35,180),('student-desk-set',1.3,0,1.35,180)])
scn('scene-bathroom','浴室','Bathroom','浴缸、马桶和洗手台',('室内','卫浴'),room('floor-bath-mosaic',('wall-bath-tile','wall-bath-tile'),('wall-bath-tile',W2))+[('bathtub',-1.45,0,-.6,90),('toilet',1.45,0,-1.55),('washbasin',.35,0,-1.68),('towel-rack',.35 if 0 else 1.45,1.7,-1.99),('laundry-basket',-1.6,0,1.3),('washing-machine',1.6,0,.2,-90),('rubber-duck',-1.45,.52,-.3,120),('toilet-paper',.95,.8,-1.99),('round-rug',.2,0,.5,0,.7)])
scn('scene-study','图书馆角落','Library Corner','整面书墙、书桌和台灯',('室内','学校'),room('floor-carpet',('wall-bookshelf-builtin','wall-bookshelf-builtin'),('wall-bookshelf-builtin','wall-wood-panel'))+[('writing-desk',.5,0,-.2),('master-chair',.5,0,-.95) if 0 else ('office-chair',.5,0,-.95),('desk-lamp',.95,.76,-.25),('open-book',.35,.76,-.1),('desk-globe',-.1,.76,-.3),('ladder-step',-1.35,0,-1.3,45),('armchair',-1.25,0,1.0,60),('grandfather-clock',1.65,0,1.3,-90),('candelabra',-1.6,0,.1)])
scn('scene-hospital','病房','Hospital Ward','病床、监护仪和屏风',('室内','医院'),room('floor-marble',(W2,W1),(W1,WD_))+[('hospital-bed',.6,0,-.9),('nightstand',-.35,0,-1.7),('vase',-.35,.55,-1.7),('patient-monitor',1.65,0,-1.6),('iv-stand',-.05,0,-.4),('ward-screen',-.6,0,.9,60),('wheelchair',1.35,0,1.25,-140)])
scn('scene-tavern','冒险者酒馆','Adventurer Tavern','吧台、酒桶和壁炉的酒馆',('室内','奇幻'),room('floor-wood',('cottage-wall','cottage-wall-window'),('cottage-wall-cross','cottage-wall'))+[('bar-counter',-.55,0,-1.15),('barrel-tap',1.4,0,-1.45),('barrel',1.55,0,-.7) ,('round-table',.75,0,.9),('round-stool',.0,0,.9),('round-stool',1.5,0,.9),('round-stool',.75,0,1.65),('wooden-tankard',.6,.75,.8),('roast-turkey',.85,.75,1.0),('weapon-wall-rack',-1.99,1.75,.9,90),('lantern-hand',1.0,.75,.65) if 0 else ('candle',1.05,.75,.7),('notice-board',-1.2,0,1.75,30) if 0 else ('sack-grain',-1.6,0,1.55)])
scn('scene-witch-room','女巫小屋内景','Witch Workshop','坩埚、药水架和占卜桌',('室内','奇幻'),room('floor-wood',('wall-wood-panel','wall-bookshelf-builtin'),('wall-wood-panel','wall-wood-panel'))+[('witch-cauldron',-.2,0,.3),('alchemy-set',-1.35,0,-1.45),('astrology-table',1.2,0,1.0),('magic-mirror',-1.55,0,.2,70),('magic-broom',-.25,0,-1.75),('skull-pile',1.6,0,-.4),('mushroom-glow',-1.5,0,1.5),('jack-o-lantern',.15,0,1.6),('spellbook',-.9,0,1.3,20),('cobweb',-1.2,2.3,-1.95) if 0 else ('candelabra',.75,0,-1.5)])
scn('scene-spaceship-bridge','飞船舰桥','Spaceship Bridge','指挥台和全息桌',('室内','科幻'),[('scifi-floor',x,0,z) for x in(-1,1) for z in(-1,1)]+[('scifi-wall-panel',x,0,-2.1) for x in(-1,1)]+[('scifi-wall-panel',-2.1,0,1,90),('scifi-door',-2.1,0,-1,90),('mission-control-desk',.2,0,-1.2),('hologram-table',.3,0,1.1),('cryo-pod',-1.45,0,1.35,90) if 0 else ('energy-core',-1.5,0,1.45),('robot-helper',1.55,0,.3,-60)])
scn('scene-campsite','林间营地','Forest Campsite','帐篷、篝火和松树',('户外','露营'),[('camping-tent',-1.1,0,-1.0,35),('campfire',.55,0,.6),('fallen-log',.55,0,1.65,5),('camping-chair',1.65,0,.45,-90),('pine-tree',1.4,0,-1.55,0,.62),('pine-tree',-1.75,0,.9,40,.45),('backpack',-.35,0,.15,25),('lantern-hand',-.75,0,.45),('boulder',-1.6,0,1.75,0,.6),('mushroom-cluster',1.75,0,-.6),('tall-grass',-.1,0,-1.85),('cooler-box',1.2,0,1.75,150)],ground('#8fc05a',g=46))
scn('scene-farm','农场一角','Farm Corner','菜畦、稻草人和鸡舍',('户外','农场'),[('chicken-coop',-1.25,0,-1.25),('crop-cabbage',.6,0,-.9),('crop-carrot',.6,0,.1),('crop-tomato',1.75,0,-.4) ,('scarecrow',1.45,0,-1.6),('hay-bale',-1.35,0,1.2,20,.7),('picket-fence',-1.1,0,-2.1),('picket-fence',.9,0,-2.1),('watering-can',-.3,0,.75,40),('milk-churns',-.55,0,1.5),('sunflower',-2.0,0,.2),('sunflower',2.0,0,1.5)],ground('#8fc05a',g=30))
scn('scene-playground','儿童乐园','Playground','滑梯、秋千和沙坑',('户外','校园'),[('playground-slide',-1.55,0,-1.2,0),('swing-set',1.35,0,-1.55),('sandbox',1.45,0,1.35),('seesaw',-1.2,0,1.75,8),('sand-castle',1.6,.12,1.2) ,('flower-pot',-2.5,0,2.4),('park-bench',2.7,0,-.1,-90),('round-tree',-2.45,0,.3,0,.55),('trash-can',2.75,0,2.3)],ground('#a8d06a',6.2,5.4,30))
scn('scene-beach','海滩假日','Beach Holiday','椰子树、阳伞和躺椅',('户外','海滩'),[('coconut-palm',-1.6,0,-1.3,0,.85),('parasol-set',.5,0,-.6),('beach-chair',1.55,0,-.3,-20),('sand-castle',-.9,0,1.1),('beach-ball',.2,0,1.35),('surfboard',1.75,0,-1.7,-15),('seashells',-1.6,0,1.7),('coconut-drink',.95,0,.55,0,1.5),('swim-ring',1.3,0,1.45,20)],lambda k:(k.add(box(4.6,.30,4.6,'#d8b878',.03).at(0,-.32,0)),k.add(box(4.6,.10,4.6,'#f0dca8',.03).at(0,-.10,0),False),k.add(box(4.6,.02,.75,'#7fd0e0',0).at(0,-.005,2.0) if 0 else blob(.5,'#e6cc90',2,(2.6,.12,1.2),.05,2,3).at(-.2,-.02,-1.6),False)))
scn('scene-zen-garden','中式庭院','Chinese Courtyard','月亮门、锦鲤池和盆景',('户外','古风'),[('moon-gate',.0,0,-2.0),('koi-pond',.55,0,.2),('bamboo-clump',-1.55,0,-1.2,0,.6),('stone-lantern',-1.4,0,.45),('bonsai-pine',1.85,0,-1.35,0,.9),('stepping-stones',-1.2,0,1.6),('stone-bench',1.5,0,1.75),('lotus',-.0,.05,.2,0,.4) if 0 else ('fern',-1.95,0,1.8)],ground('#9cc070',g=24))
scn('scene-graveyard','万圣墓园','Halloween Graveyard','墓碑、枯树和南瓜灯',('户外','万圣节'),[('spooky-tree',-1.35,0,-1.2,0,.75),('gravestone',.2,0,-1.0),('cross-gravestone',1.2,0,-1.1),('open-grave',.9,0,.85,0,.8),('jack-o-lantern',-.7,0,.4,-10),('jack-o-lantern',-1.05,0,.65,20,.7),('ghost-lantern-post',-1.75,0,1.4),('iron-fence',-1.05,0,-2.05),('iron-fence',.95,0,-2.05),('skull-pile',1.75,0,1.6),('gravestone',1.95,0,-.1,-12)],ground('#6f8a55',g=30))
scn('scene-street-corner','街角咖啡座','Street Corner Cafe','橱窗、路灯和露天桌椅',('户外','城市'),[('sidewalk-tile',x,0,z) for x in(-1,1) for z in(-1,1)]+[('facade-shopfront',-1,.15,-1.75),('facade-stucco-round-door',1,.15,-1.75),('vintage-lamp',-1.75,.15,1.55),('round-table',.5,.15,.6,0,.8),('wooden-chair',-.25,.15,.6,90),('wooden-chair',1.25,.15,.6,-90),('coffee-cup-paper',.4,.76,.55),('cake-slice',.65,.76,.7),('planter-box',-1.0,.15,-1.2) if 0 else ('flower-pot',.05,.15,-1.4),('letter-box',1.75,.15,-1.3) if 0 else ('trash-can',1.75,.15,1.5)])
scn('scene-forge','铁匠工坊','Blacksmith Workshop','锻造炉、铁砧和淬火桶',('室内','奇幻'),room('floor-stone',('stone-wall-module','stone-wall-window'),('stone-wall-module','wall-exposed-brick'))[:-1]+[('forge-furnace',-1.1,0,-1.35),('anvil',.2,0,.1),('quenching-barrel',1.15,0,-1.45),('blacksmith-table',1.45,0,.4,-90),('grindstone',-1.45,0,.75,60),('armor-stand',-.2,0,-1.6) if 0 else ('coal-pile',.25,0,-1.5),('ingot-stack',.3,0,1.5),('weapon-wall-rack',-1.99,1.75,.9,90)])
