"""用建造套件、资源点、作物阶段拼的布景：木屋、茅草屋、石塔、铁皮工坊、采集场、初始家园"""
from kit import *
from scenes import scn
from scenes5 import slab
G_='#8cc06a'
def hut(t,x,z,y=.30,w=1,front=('wall-doorway',),side='wall-window',hip=False,door=70):
    """w 块宽、2 块深的房子，中心在 (x,z)；front 是正面从左到右每块墙"""
    L=[]; X=[x+2*i-(w-1) for i in range(w)]; P=lambda p,a,b,c,r=0:L.append((f'base-{t}-{p}',a,b,c,r))
    for a in X:
        for s in(1,-1): P('foundation',a,y,z+s)
        P('wall',a,y,z-2,180)
        if not hip: P('roof',a,y+2.5,z+1); P('roof',a,y+2.5,z-1,180)
    for a,f in zip(X,front):
        P(f,a,y,z+2)
        if f=='wall-doorway' and door is not None: P('door',a-.5,y,z+2,-door)
    for s in(1,-1):
        P(side,x+s*w,y,z+1,90*s); P('wall',x+s*w,y,z-1,90*s)
        if not hip: P('gable',x+s*w,y+2.5,z+1,90); P('gable',x+s*w,y+2.5,z-1,-90)
    if hip: [P('roof-corner',x+a,y+2.5,z+b,r) for a,b,r in((1,1,0),(1,-1,90),(-1,-1,180),(-1,1,270))]
    return L
scn('scene-base-thatch-hut','茅草小屋','Thatch Starter Hut','茅草套件拼的第一间屋子',('户外','求生','建造'),hut('thatch',0,-.6)+[('base-thatch-stairs',0,.30,2.4) if 0 else ('campfire-stage-2-lit',1.9,0,2.1),('stockpile-wood-low',-2.4,0,1.6,90,.8),('bench-sawmill',2.6,0,-.2,-90,.8)],slab(7,6.2,G_))
scn('scene-base-wood-cabin','木头小屋','Wooden Cabin','木头套件拼的两开间小屋',('户外','建造','农场'),hut('wood',0,-.8,w=2,front=('wall-window','wall-doorway'))+[('bin-shipping',3.2,0,1.5,-90,.9),('stockpile-wood-full',-3.3,0,-.8,90,.9),('tree-birch-1-full',3.6,0,-2.6,0,.8),('sprinkler-tier-1',-1.6,0,2.4)],slab(9.4,7.4,G_))
scn('scene-base-stone-keep','石头角楼','Stone Keep','石头套件拼的四坡顶角楼',('户外','建造','求生'),hut('stone',0,-.4,w=2,front=('wall-doorway','wall-window'),hip=True)+[('totem-land-claim',2.9,0,2.0,0,1),('node-stone-1-full',-3.1,0,1.9,20,.8),('furnace-smelter',3.3,0,-.4,-70,.9)],slab(8.8,7.2,'#a8b088'))
scn('scene-base-iron-workshop','铁皮工坊','Iron Workshop','铁皮套件拼的工坊，边上是熔炼炉和切石台',('户外','建造','工业'),hut('iron',-.6,-.8,w=2,front=('wall-doorway','wall-window'))+[('bench-stonecutter',2.6,0,1.2,-30,.9),('furnace-smelter',2.9,0,-1.2,-60),('stockpile-stone-mid',-3.0,0,1.9,40,.75)],slab(8.4,7.2,'#b0a890','#8a8272'))
rows=lambda c,xs,z,s:[(f'soil-planted-1m' if s=='1-sprout' else 'soil-watered-1m',x,0,z) for x in xs]+[(f'grow-{c}-{s}',x,.0,z) for x in xs]
scn('scene-homestead-field','初始农田','Starter Field','同一块地上能看到发芽、长大、成熟三个阶段',('户外','农场'),rows('carrot',(-2.5,-1.5),1.5,'1-sprout')+rows('carrot',(-.5,.5),1.5,'2-young')+rows('carrot',(1.5,2.5),1.5,'3-ripe')+rows('corn',(-2.5,-1.5),.5,'1-sprout')+rows('corn',(-.5,.5),.5,'2-young')+rows('corn',(1.5,2.5),.5,'3-ripe')+rows('tomato',(-2.5,-1.5),-.5,'1-sprout')+rows('tomato',(-.5,.5),-.5,'2-young')+rows('tomato',(1.5,2.5),-.5,'3-ripe')+[('canal-straight-1m',x,.13,-1.5,90) for x in(-2.5,-1.5,-.5,.5,1.5,2.5)]+[('bin-shipping',-2.3,0,-2.5,0,.8),('stockpile-grain-mid',.2,0,-2.6,0,.8),('scarecrow',2.4,0,-2.5,0,.8)],slab(6.8,6.4,G_))
scn('scene-gathering-grounds','采集场','Gathering Grounds','树、矿石、浆果丛和它们采过之后的样子',('户外','求生','采集'),[('tree-oak-1-full',-2.8,0,-1.9),('tree-pine-2-notched',-.9,0,-2.2),('tree-oak-3-stump',.5,0,-1.7),('tree-oak-4-log',1.9,0,-2.0,20),('node-copper-1-full',-2.7,0,.3),('node-iron-2-half',-1.2,0,.2),('node-gold-1-full',.3,0,.2),('node-stone-3-depleted',1.7,0,.1),('bush-red-berry-ripe',2.9,0,.4),('node-herb-patch',-2.7,0,1.9),('node-loose-stones',-1.3,0,1.9),('node-branches',.1,0,1.9),('mat-stone',1.3,0,1.8),('mat-fiber',2.0,0,2.0),('node-reeds',3.0,0,1.8)],slab(7.6,6,G_))
scn('scene-survival-outpost','求生据点','Survival Outpost','窝棚、吊锅、净水架和晾肉架',('户外','求生'),[('shelter-lean-to',-1.3,0,-1.4),('bed-leaves',-1.3,.02,-1.25,90,.8) if 0 else ('campfire-tripod-pot',-.6,0,.9,0,.9),('filter-water',1.5,0,-1.5),('rack-meat-dry',2.4,0,.2,-60),('trap-snare',2.0,0,1.9),('stockpile-wood-mid',-2.7,0,.8,90,.75),('signal-pyre',.6,0,-2.2,20,.7),('canteen-water',-1.3,0,1.8,20,1.2),('axe-tier-stone',.65,.33,1.75) if 0 else ('trap-fish-basket',.7,0,2.0,30)],slab(6.8,5.8,G_))
