import cairocffi as C, math, numpy as np
from PIL import Image
def hx(s): return tuple(int(s[i:i+2],16)/255 for i in(1,3,5))
# 色带: 每个部件占一列, v 沿部件长度渐变
STR={'skin':[(0,'#ffe3d0'),(1,'#ffd9c4')],
'hair':[(0,'#8a4527'),(.30,'#a4552e'),(.36,'#ab5a30'),(.39,'#e29a5c'),(.47,'#e8a566'),(.50,'#b05d2f'),(.66,'#b8622f'),(1,'#dc8a45')],
'cap':[(0,'#96502c'),(1,'#9a4f2b')],
'ear':[(0,'#a4552e'),(.7,'#9a4c2a'),(1,'#5f2d1c')],
'earin':[(0,'#ffc9b4'),(1,'#ffe9d2')],
'tail':[(0,'#a4552e'),(.35,'#c06a34'),(.72,'#d98440'),(.76,'#fbe6c4'),(1,'#fff3dc')],
'hood':[(0,'#f2ad2e'),(.5,'#f8bd43'),(1,'#fbc955')],
'cream':[(0,'#fff3df'),(1,'#f7e2c2')],
'short':[(0,'#5c463f'),(1,'#4d3933')],
'boot':[(0,'#8c3b2e'),(1,'#a94a38')],
'sole':[(0,'#4a2a22'),(1,'#4a2a22')],
'nut':[(0,'#e0a052'),(1,'#b86f2c')],
'nutcap':[(0,'#6d4227'),(1,'#835233')],
'leaf':[(0,'#4f9a4a'),(1,'#8ccf62')],
'wood':[(0,'#c98a52'),(1,'#b97842')],'woodtop':[(0,'#e0a76c'),(1,'#d99d60')],
'cup':[(0,'#fdf6ea'),(.55,'#fdf6ea'),(.56,'#6bb5a0'),(.72,'#6bb5a0'),(.73,'#fdf6ea'),(1,'#f3e8d6')],'water':[(0,'#8fd3ea'),(1,'#8fd3ea')],
'shaft':[(0,'#7a2a22'),(1,'#9c3a2c')],'steel':[(0,'#aebccb'),(1,'#f2f7fb')],'red':[(0,'#c81f2b'),(1,'#f0454a')],'gold':[(0,'#e8b23c'),(1,'#f6d26c')],'cush':[(0,'#4f8f87'),(1,'#6db3a6')]}
COL={k:(i+.5)/32 for i,k in enumerate(STR)}
def strips():
    a=np.zeros((512,1024,3),np.uint8); v=np.linspace(0,1,512)
    for i,st in enumerate(STR.values()):
        xs=[s[0] for s in st]; c=np.array([hx(s[1]) for s in st])
        a[:,i*32:(i+1)*32]=(np.stack([np.interp(v,xs,c[:,k]) for k in range(3)],1)*255+.5)[:,None]
    Image.fromarray(a).save('body.png')
S=512
def face():
    sf=C.ImageSurface(C.FORMAT_ARGB32,S*4,S*3); c=C.Context(sf); c.set_line_cap(1); c.set_line_join(1)
    def cell(i,j): c.identity_matrix(); c.reset_clip(); c.rectangle(i*S,j*S,S,S); c.clip(); c.translate(i*S,j*S); c.scale(S,S)
    dark=hx('#3d1d18')
    def eye(side): # side=1 外眼角在右
        def X(x): return x if side>0 else 1-x
        def shape():
            c.move_to(X(.16),.42); c.curve_to(X(.24),.12,X(.70),.06,X(.86),.40)
            c.curve_to(X(.90),.66,X(.80),.90,X(.54),.91); c.curve_to(X(.28),.92,X(.17),.70,X(.16),.42); c.close_path()
        shape(); c.set_source_rgb(1,.99,.98); c.fill()
        c.save(); shape(); c.clip()
        c.save(); c.translate(X(.53),.53); c.scale(.285,.40); c.arc(0,0,1,0,7); c.restore()
        g=C.LinearGradient(0,.14,0,.93)
        for t,h in[(0,'#0f3b3a'),(.35,'#187060'),(.7,'#46c08a'),(1,'#c8f7a8')]: g.add_color_stop_rgb(t,*hx(h))
        c.set_source(g); c.fill_preserve(); c.set_source_rgb(*hx('#0d302f')); c.set_line_width(.03); c.stroke()
        c.save(); c.translate(X(.53),.52); c.scale(.12,.19); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*hx('#08211f')); c.fill()
        g=C.LinearGradient(0,.1,0,.42); g.add_color_stop_rgba(0,.15,.05,.12,.55); g.add_color_stop_rgba(1,.15,.05,.12,0); c.set_source(g); c.paint()
        c.restore()
        c.set_source_rgb(1,1,1)
        for x,y,a,b in[(.40,.35,.105,.125),(.67,.70,.05,.06),(.60,.80,.022,.027)]:
            c.save(); c.translate(x,y); c.scale(a,b); c.arc(0,0,1,0,7); c.restore(); c.fill()
        c.set_source_rgb(*dark)
        c.move_to(X(.10),.47); c.curve_to(X(.20),.08,X(.70),.0,X(.87),.32); c.line_to(X(.985),.26); c.line_to(X(.925),.40); c.line_to(X(.98),.42); c.line_to(X(.89),.50)
        c.curve_to(X(.78),.17,X(.32),.17,X(.10),.47); c.fill()
        c.set_line_width(.022); c.move_to(X(.40),.92); c.curve_to(X(.5),.95,X(.64),.94,X(.72),.88); c.stroke()
    cell(0,0); eye(-1); cell(1,0); eye(1)
    c.set_source_rgb(*dark)
    cell(2,0); c.set_line_width(.07); c.move_to(.12,.56); c.curve_to(.25,.80,.72,.82,.88,.54); c.stroke()
    c.set_line_width(.045); c.move_to(.80,.68); c.line_to(.93,.74); c.move_to(.68,.75); c.line_to(.76,.86); c.stroke()
    cell(3,0); c.set_line_width(.085); c.move_to(.12,.68); c.curve_to(.28,.26,.72,.26,.88,.68); c.stroke()
    # 嘴
    cell(0,1); c.set_line_width(.055); c.move_to(.20,.42); c.curve_to(.24,.62,.46,.62,.5,.44); c.curve_to(.54,.62,.76,.62,.80,.42); c.stroke()
    cell(1,1)
    def m(): c.move_to(.18,.30); c.curve_to(.35,.38,.65,.38,.82,.30); c.curve_to(.84,.72,.66,.90,.5,.90); c.curve_to(.34,.90,.16,.72,.18,.30); c.close_path()
    m(); c.set_source_rgb(*hx('#8c2b33')); c.fill(); c.save(); m(); c.clip(); c.save(); c.translate(.5,.92); c.scale(.25,.24); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*hx('#ff8a86')); c.fill()
    c.rectangle(.36,.28,.28,.13); c.set_source_rgb(1,1,1); c.fill(); c.restore(); m(); c.set_source_rgb(*dark); c.set_line_width(.045); c.stroke()
    cell(2,1); c.save(); c.translate(.5,.55); c.scale(.16,.21); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*hx('#8c2b33')); c.fill_preserve(); c.set_source_rgb(*dark); c.set_line_width(.05); c.stroke()
    cell(0,2); c.set_source_rgb(*hx('#6d3420')); c.move_to(.1,.62); c.curve_to(.3,.36,.7,.32,.92,.52); c.curve_to(.7,.46,.35,.50,.1,.62); c.set_line_width(.06); c.fill_preserve(); c.stroke()
    cell(1,2); g=C.RadialGradient(.5,.5,0,.5,.5,.48); g.add_color_stop_rgba(0,1,.45,.42,.62); g.add_color_stop_rgba(.5,1,.45,.42,.38); g.add_color_stop_rgba(1,1,.45,.42,0); c.set_source(g); c.paint()
    cell(2,2); c.save(); c.translate(.5,.5); c.scale(.2,.13); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgba(*hx('#e58d78'),.9); c.fill()
    sf.flush(); a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(S*3,S*4,4)[...,[2,1,0,3]].astype(float)
    al=a[...,3:]/255; rgb=np.where(al>0,a[...,:3]/np.maximum(al,1e-6),0)
    # 透明处填充深色, 避免 mipmap 白边
    rgb=np.where(al>0,rgb,np.array([110,60,50.])); rgb[S*2:, S:S*2]=np.array([255,115,107])
    Image.fromarray(np.concatenate([rgb.clip(0,255),a[...,3:]],2).astype(np.uint8)).save('face.png')
if __name__=='__main__': strips(); face()
