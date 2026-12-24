"""18 个完整角色：5 个年龄段 × 男女，外加 8 个农场、求生、采集、建造职业。用法：python characters.py --style anime|chibi [--vrm] -o out [id ...]"""
import argparse,json
from pathlib import Path
import numpy as np
import make,bodies,hair,anims
from outfit import Wear,LIFT
def doudou(w):  # 幼儿男
    w.top('#f6d365',sleeve=.42,stripes=('#f6d365','#fff3cf'),v1=.88,ease=0,flare=0,v0=.20); w.pants('#4f79a8',v1=.50,off=(.026,.022,.022),waist=.38,cuff='#d9e4ef'); w.bib('#4f79a8',.022,v0=.33,buckle='#f2c14e'); w.socks('#ffffff',v0=.48); w.shoes('#d9583f',toe='#fff6ea',lace='#ffffff')
def nuonuo(w):  # 幼儿女
    w.top('#fff7f0',sleeve=.55,v0=.27,v1=.88,cuff='#f3b6bd',ease=0,flare=0); w.top('#ef9aa6',sleeve=0,off=.018,v0=.24,v1=.80,cover=False,flare=0); w.skirt('#ef9aa6',.60,flare=.055,off=.022,trim='#fff1f0'); w.socks('#fff7f0',v0=.10); w.shoes('#c8566a',top=.66); w.collar('#f3b6bd',gap=.02); w.buttons('#fff7f0',(.52,.62,.72),.021)
    for p in hair.make.ties: w.bow('#e25d72',0,w=.042,head=lambda P,N,p=p:p)
def xiaoman(w):  # 儿童男
    w.pants('#b79a6a',v1=.31,off=(.014,.018,.026),cuff='#a5885a'); w.top('#3f9b8c',sleeve=.40,cuff='#f3f0e6',v1=.875,hemc='#f3f0e6',ease=.014); w.shell(w.tor&(w.v>.36)&(w.v<.46),.0275,'#f3f0e6',smooth=2,cover=False,hem=.003); w.socks('#ffffff',v0=.44,band='#3f9b8c'); w.shoes('#2f4858',toe='#ffffff',lace='#ffffff')
def duoduo(w):  # 儿童女
    w.top('#ffffff',sleeve=.60,cuff='#e8edf5',v1=.875,ease=0,flare=0,v0=.315); w.collar('#ffffff',gap=.03); w.skirt('#4a6fa5',.56,flare=.060,off=.024,v0=.34,band='#3a5a8a'); w.bib('#4a6fa5',.019,v0=.25,v1=.60,buckle='#f2c14e'); w.bow('#e8504f',.026,v=.85,w=.045); w.socks('#ffffff',v0=.40); w.shoes('#5a2f2a',top=.70)
    for p in hair.make.ties: w.ball(lambda P,N,p=p:p,.017,'#e8504f',head=1)
def ache(w):  # 少年男
    w.pants('#5d6470',off=(.010,.015,.020)); w.top('#ffffff',sleeve=.985,cuff='#eef1f5',v1=.875,cuffw=.06); w.collar('#ffffff'); w.tie('#a33b45',.019); w.top('#27344d',sleeve=.90,off=.021,open=.040,v0=.085,v1=.885,ease=.006); w.shell(w.tor&(w.v>.42)&(w.v<.885)&(w.fc>.040)&(w.fc<.090),.0245,'#1b2538',smooth=1,cover=False,hem=.004); w.socks('#2b2f38',v0=.52); w.shoes('#4a3026',sole='#2c211d',top=.66,chunk=.6)
def xiaoyu(w):  # 少年女
    w.top('#ffffff',sleeve=.985,cuff='#ffffff',v1=.875,ease=0,flare=0,v0=.22); w.collar('#ffffff'); w.skirt('#3d4f73',.53,flare=.072,off=.006,v0=.27,pleat=.8,color2='#33425f'); w.top('#e9d8b4',sleeve=0,off=.019,flare=.018,ease=.012,v0=.135,v1=.86,vneck=.075,hemc='#7d3b46'); w.bow('#a8394a',.024,v=.83,w=.050); w.socks('#2d3550',v0=.335); w.shoes('#4b2c25',sole='#2c1d19',top=.69,chunk=.6)
    for p in hair.make.ties: w.bow('#a8394a',0,w=.045,head=lambda P,N,p=p:p)
def chenyu(w):  # 成年男
    w.pants('#38506e',off=(.009,.013,.019),cuff='#5f7c9e'); w.top('#f1efe9',sleeve=.45,v1=.875); w.top('#7c5a3c',sleeve=.96,off=.024,open=.055,v0=.115,v1=.895,ease=.010,hemc='#5e432c',cuff='#5e432c',cuffw=.06); w.collar('#5e432c',v0=.87,v1=.95,gap=.055,off=(.024,.034)); w.shoes('#5b4030',sole='#e9dfcf',top=.50,off=.012,lace='#e9dfcf')
def linwan(w):  # 成年女
    w.top('#f3e7d3',sleeve=.97,off=.014,v0=.30,v1=.99,cuff='#e6d5ba',ease=.0,flare=0); w.skirt('#8a5a44',.42,flare=.088,off=.022,v0=.325,band='#5a382a'); w.socks('#4a3230',v0=.20,off=.0035); w.shoes('#4a2f28',sole='#2c1d19',top=.42,off=.010,chunk=.6)
    for p in hair.make.ties: w.ball(lambda P,N,p=p:p,.020,'#c98a4b',head=1)
def laozhou(w):  # 老年男
    w.pants('#5a5148',off=(.011,.016,.021)); w.top('#dfe6ea',sleeve=.985,v1=.875,cuffw=.06,cuff='#dfe6ea'); w.collar('#dfe6ea'); w.top('#6f7f5c',sleeve=.93,off=.022,open=.0,vneck=.105,v0=.085,v1=.885,hemc='#5a6849',cuff='#5a6849',ease=.010); w.buttons('#e8dcc0',(.18,.30,.42,.54),.035); w.shoes('#3c3029',sole='#26201c',top=.66,chunk=.6); w.glasses('#5b4a3c')
def qiupopo(w):  # 老年女
    w.skirt('#5c4a5e',.40,flare=.075,off=.006,v0=.27); w.top('#f5ece2',sleeve=.985,v1=.875,ease=0,flare=0,v0=.2); w.top('#a14d63',sleeve=.90,off=.023,open=.035,v0=.095,flare=.026,v1=.885,hemc='#7f3a4d',cuff='#7f3a4d',ease=.010); w.neckring('#e3b85c',[.020,.024,.028,.024,.020],.010,y=.90,drop=.030,flat=.8); w.socks('#cdb8a8',v0=.25,off=.0035); w.shoes('#3f2d2b',sole='#26201c',top=.68,chunk=.6); w.glasses('#8a5a44',.95)
    for p in hair.make.ties: w.ball(lambda P,N,p=p:p,.012,'#a14d63',head=1)
# ---------- 农场、求生、采集、建造
def tiansheng(w):  # 农夫
    w.top('#c8503f',sleeve=.62,cuff='#a83c30',v1=.875,ease=0,flare=0,v0=.2,stripes=('#c8503f','#d86a54')); w.collar('#a83c30'); w.pants('#4a6a94',off=(.022,.018,.022),waist=.42); w.bib('#4a6a94',.024,v0=.33,v1=.64,buckle='#e8c050'); w.shoes('#6e4a30',sole='#3a2a20',top=.50,off=.017,chunk=1.); w.hat('straw','#ecc968','#a83c30')
def maisui(w):  # 农妇
    w.top('#f6e2a8',sleeve=.55,cuff='#fff6dc',v1=.875,ease=0,flare=.0,v0=.2); w.collar('#fff6dc'); w.skirt('#5f8f5a',.50,flare=.070,off=.020,v0=.33,band='#4a7446',trim='#fff6dc'); w.bib('#5f8f5a',.020,v0=.28,v1=.62,buckle='#e8c050'); w.socks('#fff6dc',v0=.40); w.shoes('#b0563c',sole='#4a2c20',top=.52,off=.015); w.hat('straw','#f0d484','#5f8f5a')
def xiaohe(w):  # 农家女孩
    w.top('#ffffff',sleeve=.50,cuff='#f0a0a8',v1=.875,ease=0,flare=0,stripes=('#ffffff','#fbd8dc')); w.pants('#d98a4a',v1=.40,off=(.020,.020,.024),waist=.38,cuff='#f0b070'); w.bib('#d98a4a',.022,v0=.32,v1=.62,buckle='#fff0c0'); w.socks('#ffffff',v0=.46,band='#f0a0a8'); w.shoes('#4f9a6a',sole='#2f6a48',top=.52,off=.014); w.hat('straw','#ecc968','#f0a0a8')
def luye(w):  # 求生者
    w.pants('#6a6248',off=(.012,.016,.021)); w.shell(w.leg&(w.v>.40)&(w.v<.475)&(abs((w.u-.107+.5)%1-.5)<.17),.026,'#544c38',smooth=1,cover=False,hem=.006); w.top('#d8cdb8',sleeve=0,off=.013,v1=.875); w.top('#5a6b4a',sleeve=.93,off=.023,open=.050,v0=.12,v1=.895,hemc='#455438',cuff='#455438',cuffw=.06,ease=.010); w.collar('#455438',v0=.87,v1=.95,gap=.05,off=(.024,.034)); w.belt('#4a3426',off=.020,v=.24); w.neckring('#b8483c',[.020,.026,.030,.026,.020],.010,y=.90,drop=.034,flat=.8); w.shoes('#4a3a2c',sole='#26201c',top=.50,off=.015,lace='#c8b088'); w.pack('#8a6a42','#5e4428',roll='#a84a3a',off=.032); w.gloves('#4a3c30'); w.hat('beanie','#8a4a3a','#a85a46')
def xunan(w):  # 女求生者
    w.pants('#4a5058',off=(.010,.013,.017)); w.top('#e6ddcc',sleeve=.30,off=.012,v1=.875); w.top('#b8703c',sleeve=0,off=.022,open=.045,v0=.17,v1=.885,hemc='#94562c',ease=.008); w.belt('#5a3c28',off=.022,v=.26,pouch='#7a5436'); w.shoes('#6a4a34',sole='#2c241e',top=.46,off=.014,lace='#d8c090'); w.pack('#5a7a6a','#3f5a4c',roll='#d8b060',off=.030,size=(.24,.29,.12)); w.gloves('#5a4030'); w.hat('bandana','#c8483c')
def shilei(w):  # 矿工
    w.pants('#4a5670',off=(.014,.017,.022)); w.top('#a8a294',sleeve=.60,cuff='#8a8478',v1=.875,off=.013); w.top('#e8802c',sleeve=0,off=.024,open=.045,v0=.12,v1=.885,hemc='#f4e070',ease=.010); w.shell(w.tor&(w.v>.50)&(w.v<.56)&(w.fc>.048),.0275,'#f4e070',smooth=2,cover=False,hem=.003); w.belt('#3a2e26',off=.030,v=.27,pouch='#5a4634'); w.shoes('#5a4430',sole='#241e1a',top=.52,off=.017); w.gloves('#c89a5a'); w.hat('hard','#f0b830'); h=w.C.hh; c=w.hatc
    w.block(lambda P,N:c(P,N)+h*np.array([0,.21,.555]),(h*.22,h*.19,h*.12),'#3a4048',head=1); w.lathe([(0,.03),(.075,.02),(.085,-.03)],'#fff4c0',lambda P,N:c(P,N)+h*np.array([0,.21,.625]),(h,h,h),rot=1.571,head=1)
def mujin(w):  # 建筑工匠
    w.top('#f0ece2',sleeve=.58,cuff='#d8d2c4',v1=.875,ease=0,flare=0,v0=.2,stripes=('#f0ece2','#a8c4d8')); w.pants('#3f7a8c',off=(.022,.017,.021),waist=.42,cuff='#5a96a8'); w.bib('#3f7a8c',.023,v0=.33,v1=.63,buckle='#e8c050'); w.belt('#7a4e2c',off=.030,v=.27,pouch='#a8703e'); w.shoes('#c88a3c',sole='#3a2c20',top=.52,off=.015,lace='#fff0d0'); w.gloves('#e8b850'); w.hat('hard','#f4f2ec')
def chiyu(w):  # 渔夫少年
    w.pants('#8a9a6a',v1=.52,off=(.013,.018,.024),cuff='#74845a'); w.top('#5a9ac0',sleeve=.45,cuff='#ffffff',v1=.875,off=.012,stripes=('#5a9ac0','#e8f2f8')); w.top('#d8c49a',sleeve=0,off=.023,open=.055,v0=.17,v1=.885,hemc='#b8a47a',ease=.010); [w.block(lambda P,N,x=x:w.front(P,w.ybody(P,.40),x=0)+np.array([x*.075,0,.020]),(.060,.055,.022),'#b8a47a',chest=.6,spine=.4) for x in(-1,1)]; w.shoes('#e8b030',sole='#a87418',top=.40,off=.018); w.hat('bucket','#d8c49a','#5a9ac0')
# id: 体型, 中文名, 英文文件名, 身份, 发型, 发色, 胡子, 穿着函数, 介绍
CAST={'doudou':('toddler-boy','豆豆','DouDou','幼儿男','tuft','#7a4f33',0,doudou,'3 岁，条纹上衣配背带裤'),'nuonuo':('toddler-girl','糯糯','NuoNuo','幼儿女','puffs','#5b3b30',0,nuonuo,'3 岁，粉色背心裙，扎两个小揪揪'),
 'xiaoman':('child-boy','小满','XiaoMan','儿童男','spiky','#3b2f2c',0,xiaoman,'7 岁，T 恤短裤，运动鞋'),'duoduo':('child-girl','朵朵','DuoDuo','儿童女','twin','#8a5533',0,duoduo,'7 岁，白衬衫配背带裙，双马尾'),
 'ache':('teen-male','阿澈','ACheng','少年男','short','#4a4e5e',0,ache,'14 岁，西装校服，打领带'),'xiaoyu':('teen-female','小雨','XiaoYu','少年女','ponytail','#4a3444',0,xiaoyu,'14 岁，针织背心配百褶裙，高马尾'),
 'chenyu':('adult-male','陈屿','ChenYu','成年男','sidepart','#3d3330',0,chenyu,'棕色夹克配牛仔裤，短靴'),'linwan':('adult-female','林晚','LinWan','成年女','lowtail','#7b4a35',0,linwan,'高领毛衣配长裙，低马尾'),
 'laozhou':('elder-male','老周','LaoZhou','老年男','receding','#d2cec8',1,laozhou,'V 领开衫配衬衫，戴眼镜，留胡子'),'qiupopo':('elder-female','秋婆婆','QiuPoPo','老年女','oldbun','#c6c1be',0,qiupopo,'玫红外套配长裙，围巾和圆眼镜')}
CAST.update({'tiansheng':('adult-male','田生','TianSheng','农夫','short','#4a3428',0,tiansheng,'草帽、红格衬衫、背带工装裤和长靴'),'maisui':('adult-female','麦穗','MaiSui','农妇','lowtail','#a8683a',0,maisui,'草帽、黄衬衫配绿色背带裙'),'xiaohe':('child-girl','小禾','XiaoHe','农家女孩','bob','#5a3828',0,xiaohe,'7 岁，小草帽、背带短裤和绿雨靴'),
 'luye':('adult-male','陆野','LuYe','男求生者','short','#33302e',1,luye,'毛线帽、军绿外套、背包和铺盖卷'),'xunan':('adult-female','许南','XuNan','女求生者','ponytail','#3a2c2a',0,xunan,'红头巾、皮马甲、腰包和背包'),'shilei':('adult-male','石磊','ShiLei','矿工','short','#5a4030',1,shilei,'带头灯的安全帽、反光马甲、工具腰带'),
 'mujin':('adult-female','木槿','MuJin','建筑工匠','lowtail','#6a3f30',0,mujin,'白色安全帽、蓝色工装、工具腰带'),'chiyu':('teen-male','池鱼','ChiYu','渔家少年','short','#4a3c34',0,chiyu,'渔夫帽、条纹衫、多袋马甲和黄雨靴')})
CAST['ache']=CAST['ache'][:2]+('AChe',)+CAST['ache'][3:]
def build(i,style):
    b,zh,en,who,hs,hc,beard,fn,_=CAST[i]; B=bodies.get(b,style=style); m=make.assemble(B); h=hair.make(m['C'],B,hs,hc,bool(beard)); w=Wear(m,make); fn(w); fit=w.finish(); sc=m['sc']; up=np.array([0,LIFT,0.]); m['fit']=fit
    fit['V']=fit['V']+up; m['hair']=((h[0]+up)*sc,h[1],h[2]); m['P']=m['P']+up*sc; m['O']=m['O']+up*sc; m['J']={k:(p,x+up*sc) for k,(p,x) in m['J'].items()}; return m,B
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('ids',nargs='*'); ap.add_argument('--style',default='anime'); ap.add_argument('--vrm',action='store_true'); ap.add_argument('-o',default='out'); a=ap.parse_args(); o=Path(a.o); o.mkdir(exist_ok=True,parents=True)
    for i in a.ids or CAST:
        m,B=build(i,a.style); n=a.style.title()+CAST[i][2]; b,t,v=make.write(m,n,None); (o/f'{n}.glb').write_bytes(b)
        if a.vrm: (o/f'{n}.vrm').write_bytes(make.write(m,n,None,vrm=True)[0])
        g=json.loads(b[20:20+int.from_bytes(b[12:16],'little')]); tr={q['name'].replace(n,''):g['accessors'][q['primitives'][0]['indices']]['count']//3 for q in g['meshes']}; H=float(m['P'][:,1].max()); print(json.dumps(dict(id=i,style=a.style,name=n,height=round(H*100),hips=round(float(m['J']['hips'][1][1]),4),tris={k or 'body':x for k,x in tr.items()},total=sum(tr.values()),mb=round(len(b)/1e6,1))),flush=True)
