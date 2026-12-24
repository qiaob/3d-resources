"""农场幼崽和剪过毛的绵羊"""
from quad import *
from animals import farm,horn,SPOT
from birds import bird,bird_clips
def nost(c,x,r,col,dy=.012,dz=-.006): [c.bind(sph(1,col,8,6,(r,r*.9,r*.5)).at(s*x,c.tip[1]+dy,c.tip[2]+dz),'Head',hull=False) for s in(-1,1)]
@farm('calf','小牛','Calf','黑白花小牛犊')
def _(c): quad(c,.36,.42,.155,hr=.150,neck=(.12,.10),lr=.045,col='#fbf8f2',belly='#fbf8f2',hoof='#4a4248',snout=(.082,.066,.055),sncol='#f2b8ae',nose=None,ears=('side',1.0),earc='#3a343c',tail=('down',.62),eyer=.027,eyex=.60,pat=SPOT('#3a343c',9,6.0,.24),neckr=.68); hc=c.hc; nost(c,.032,.010,'#a86a66',.016); [c.bind(sph(1,'#e8dcc0',9,6,(.016,.018,.016)).at(*(hc+V(s*.062,.132,-.01))),'Head',hull=False) for s in(-1,1)]; c.bind(blob(.032,'#3a343c',2,(1,1.4,1),.12,4,2).at(*c.tail[3]),'Tail3',hull=False); quad_clips(c,.95,.48,tailwag=22)
@farm('calf-highland','棕毛小牛','Brown Calf','一身棕毛的小牛犊')
def _(c): quad(c,.33,.42,.165,hr=.155,neck=(.10,.10),lr=.047,col='#c47a42',belly='#d8965c',hoof='#4a3630',snout=(.082,.066,.050),sncol='#f0c8a8',nose=None,ears=('side',1.0),earc='#b06a36',tail=('down',.6),eyer=.026,eyex=.60,neckr=.72); hc=c.hc; nost(c,.032,.010,'#a8705a',.016); [c.bind(blob(r,q,i,(1,.8,1),.14,4,2).at(*(hc+V(x,y,z))),'Head',hull=False) for i,(x,y,z,r,q) in enumerate(((0,.135,.05,.062,'#d88c50'),(.05,.125,.03,.048,'#c47a42'),(-.05,.125,.03,.048,'#c47a42'),(0,.105,.105,.042,'#d88c50')))]; c.bind(blob(.034,'#a86030',2,(1,1.4,1),.12,4,2).at(*c.tail[3]),'Tail3',hull=False); quad_clips(c,.95,.48,tailwag=22)
def wool(c,r,W,k):
    y0=c.info['y0']; c.bind(blob(r,W[0],3,(.98,.94,1.36),.07,6,3).at(0,y0+r*.12,0),'Hips','Chest',r=.08,hull='body'); [c.bind(sph(r*.32,W[i%2],9,6).at(r*.86*math.cos(a)*math.cos(e),y0+r*.15+r*.84*math.sin(e),z*r),'Hips' if z<0 else 'Chest',hull=False) for i,(a,e,z) in enumerate((aa,ee,zz) for zz in(-.95,-.3,.35,.9) for aa in(0,PI) for ee in(-.3,.35,.95))]; hc=c.hc; [c.bind(sph(q*k,W[0],9,6).at(*(hc+V(x,y,z)*k)),'Head',hull=False) for x,y,z,q in((0,.098,-.01,.052),(.050,.083,-.02,.040),(-.050,.083,-.02,.040),(0,.076,.042,.034))]
@farm('lamb','小羊羔','Lamb','白脸小羊羔')
def _(c): quad(c,.17,.23,.085,hr=.090,neck=(.08,.055),lr=.022,col='#f0d8c4',belly='#f0d8c4',hoof='#6a5550',snout=(.040,.036,.028),sncol='#f6e4d4',nose='#e0a098',ears=('side',.95),inner='#eab0a8',tail='pom',tailc='#fffaf0',eyer=.017,eyex=.56,neckr=.72); wool(c,.115,('#fffaf0','#f6eee0'),.80); quad_clips(c,.70,.36,tailwag=24)
@farm('sheep-sheared','剪毛后的绵羊','Sheared Sheep','刚剪完毛的绵羊，体型和绵羊一致，剪毛后替换用')
def _(c):
    quad(c,.22,.42,.128,hr=.115,neck=(.12,.10),lr=.034,col='#4a4048',belly='#4a4048',hoof='#2f2a30',snout=(.060,.055,.05),sncol='#5a4e56',nose=None,ears=('side',.95),inner='#c9a0a0',tail='pom',tailc='#f4e8dc',eyer=.019,eyex=.58,neckr=.7); y0=c.info['y0']; hc=c.hc
    c.bind(tube([(0,y0+.004,z) for z in(-.345,-.31,-.21,0,.18,.27,.32)],[.02,.092,.136,.133,.138,.112,.03],'#f6e2d6',18,24),'Hips','Chest',r=.12,hull='body'); [c.bind(torus(.1365,.0045,'#e4cabc',22,5).rot('x',90).at(0,y0+.004,z),'Hips' if z<0 else 'Chest',hull=False) for z in(-.16,-.05,.06,.15)]; [c.bind(sph(r,'#fbf6ea',10,7).at(*(hc+V(x,y,z))),'Head',hull=False) for x,y,z,r in((0,.095,-.01,.048),(.042,.082,-.01,.034),(-.042,.082,-.01,.034))]; quad_clips(c,.95,.46,tailwag=10)
@farm('piglet','猪崽','Piglet','圆滚滚的小猪崽')
def _(c): quad(c,.085,.19,.082,hr=.088,neck=(.03,.04),lr=.022,col='#fbc4c4',belly='#fdd8d4',hoof='#a8787a',snout=(.036,.031,.026),sncol='#f4a4a8',nose=None,ears=('point',.75),inner='#ee9aa0',tail=('pig',1.),eyer=.0135,eyex=.50,neckr=.88); nost(c,.013,.0060,'#b0686e',.004,.001); quad_clips(c,.62,.34,tailwag=26)
@farm('piglet-spotted','花猪崽','Spotted Piglet','带黑斑的小猪崽')
def _(c): quad(c,.085,.19,.082,hr=.088,neck=(.03,.04),lr=.022,col='#f6d4c8',belly='#fbe4da',hoof='#8a6a68',snout=(.036,.031,.026),sncol='#f0a8a4',nose=None,ears=('flop',.62),earc='#5a4a50',inner='#ee9aa0',tail=('pig',1.),eyer=.0135,eyex=.50,neckr=.88,pat=SPOT('#5a4a50',4,17,.26)); nost(c,.013,.0060,'#a8686a',.004,.001); quad_clips(c,.62,.34,tailwag=26)
@farm('foal','小马驹','Foal','长腿小马驹')
def _(c):
    quad(c,.52,.48,.145,hr=.140,neck=(.23,.14),lr=.047,col='#c08a54',belly='#d8a874',sock='#fbf3e6',hoof='#4a3a34',snout=(.066,.063,.105),sncol='#c08a54',nose=None,ears=('point',.80),tail=('horse',.52),tailc='#6a4430',eyer=.025,eyex=.60,headsq=(.88,.98,1.),neckr=.60); hc=c.hc;nk=c.bones['Neck'][1]; c.bind(tube([hc+V(0,.115,.04),hc+V(0,.115,-.07),(hc+nk)/2+V(0,.085,-.115),nk+V(0,.08,-.13)],[.022,.036,.036,.010],'#6a4430',9,18,flat=1.4,normal=(1,0,0)),'Neck','Head',r=.10,hull=False); c.bind(sph(1,'#fbf3e6',10,7,(.020,.042,.009)).rot('x',-18).at(0,hc[1]+.03,hc[2]+.124),'Head',hull=False); nost(c,.028,.010,'#6a4430',.016,-.018); quad_clips(c,.92,.46,tailwag=20)
@farm('goat-kid','小山羊','Goat Kid','刚冒角的小山羊')
def _(c): quad(c,.21,.25,.078,hr=.088,neck=(.11,.065),lr=.021,col='#d8a878',belly='#f6ead8',sock='#6a4a3a',hoof='#4a3a36',snout=(.038,.036,.038),sncol='#f6ead8',nose='#8a5a54',ears=('side',.98),tail=('stub',1.),eyer=.0165,eyex=.58,neckr=.66); hc=c.hc; [c.bind(horn([hc+V(s*.028,.076,.0),hc+V(s*.033,.108,-.008)],[.012,.004],'#c8b898'),'Head',hull=False) for s in(-1,1)]; quad_clips(c,.68,.34,tailwag=22)
@farm('duckling','小鸭子','Duckling','跟着鸭妈妈的小黄鸭')
def _(c): bird(c,.022,.043,1.22,12,(.034,.018),.032,col='#ffdf6a',wing='#f4c84a',beak=None,nr=.72,span=.6,tail=(.020,.020,42),eyer=.0070,toes=False,lr=.0042,legx=.46,wingw=.45); hc=c.hc; c.bind(sph(1,'#f08a2a',12,8,(.013,.0058,.020)).at(0,hc[1]-.007,hc[2]+.036),'Head',hull=False); c.tip=hc+V(0,-.007,.052); bird_clips(c,.45,waddle=12,fly=False)
