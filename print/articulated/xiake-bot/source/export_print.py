"""整机导出：每件 STL、按颜色分盘的 3MF、清单 plates.json；导出后重新读入核对"""
import io,parts as Q,armp as A,numpy as np,zipfile,json,os,sys,trimesh,xml.etree.ElementTree as E
O='/out/print'; os.makedirs(O+'/parts',exist_ok=True); [os.remove(O+'/'+f) for f in os.listdir(O) if f.endswith('.3mf')]; [os.remove(O+'/parts/'+f) for f in os.listdir(O+'/parts')]
P,W=Q.load(); P.pop('eyes'); GRP={}
UP={'+y':(0,0,0),'-y':(180,0,0),'+x':(0,0,90),'-x':(0,0,-90),'+z':(-90,0,0),'-z':(90,0,0)}
OR=dict(gauge='+y',pelvis='+z',belt_cover='-y',buckle='-z',chest='+y',chest_front='-y',chest_back='-y',collar='-y',backpack='-z',pack_lid='+z',emblem='+z',scarf='+y',neck='+y',head_mount='-y',face='+z',visor='-y',hair='-y',hat='hat',hat_rim='hat',hat_knob='hat',hip_a='-y',hip_b='-x',thigh='+y',skirt='+x',shin='+y',ankle='-z',foot='+y',foot_cap='-x',sole='-y',scabbard='+y',
 link_a='+y',link_b='+x',link_c='-y',link_d='+y',link_e='-x',hand_yoke='+y',palm='+x',palm_cover='-x',thumb='-y',sword_a='+x',sword_b='-x',dao_a='+x',dao_b='-x',spear_head='+z',spear_end='+z',staff_cap='-z')
ARM=set(Q.ARML); NOS={'gauge','buckle','emblem','foot_cap','sole','sword_a','sword_b','dao_a','dao_b','spear_end','staff_cap','scabbard','palm_cover','collar','neck','scarf'}|{n+k for n in A.FZ for k in('_1','_2')}
base=lambda k:k[2:] if k[:2] in('L_','R_') else k
def lay(k,m):
    b=base(k); o=OR.get(b,'+z')
    if (k[0]=='R' and b not in ARM or k[0]=='L' and b in ARM) and k[1]=='_' and o[1]=='x': o={'+x':'-x','-x':'+x'}[o]
    ro=[(11,0,0) if o=='hat' else UP[o],(90,0,0)]; m0=m; m=m.rotate(ro[0]).rotate(ro[1]); b=np.array(m.bounding_box()); t=(-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]); m=m.translate(t)
    from manifold3d import Manifold
    c=np.array([Manifold.cube((1,1,1),True).translate(tuple(10.*v)).rotate(ro[0]).rotate(ro[1]).bounding_box() for v in np.eye(3)]); PM[k]=np.c_[((c[:,:3]+c[:,3:])/20).T,np.array(t)].round(5).tolist() # 装配位置 → 打印位置
    for e in(.008,.015,.004,.025,0):
        x=m.simplify(e) if e else m; g=x.to_mesh(); q=trimesh.load(io.BytesIO(trimesh.Trimesh(np.asarray(g.vert_properties,np.float32)[:,:3],np.asarray(g.tri_verts),process=False).export(file_type='stl')),file_type='stl'); q.merge_vertices()
        if q.is_watertight: break
    else: print('不封闭',k)
    return x
PM={}
MT=dict(shell=('light','米白','PETG'),ink=('dark','深灰','PETG'),red=('red','红','PETG'),wood=('brown','棕','PETG'),bamboo=('bamboo','竹黄','PETG'),gold=('gold','金','PETG'),visor=('visor','烟灰透明','PETG'),rubber=('tpu-black','黑','TPU 95A'),steel=('weapon','银灰','PETG'))
it=[(k,1,'tpu-red' if k=='scarf' else MT[Q.T[k][1]][0]) for k in P]+[('sword_a',2,'weapon'),('sword_b',2,'weapon'),('dao_a',1,'weapon'),('dao_b',1,'weapon'),('spear_head',1,'weapon'),('spear_end',1,'weapon'),('staff_cap',2,'weapon'),('gauge',1,'gauge')]
CN={v[0]:v[1:] for v in MT.values()}; CN.update({'tpu-red':('红','TPU 95A'),'gauge':('任意','PETG')}); ALL={**P,**W,'gauge':A.gauge()}; L={k:lay(k,m) for k,m in ALL.items()}
sz=lambda k:(lambda b:(b[3]-b[0],b[4]-b[1],b[5]))(L[k].bounding_box()); LIM=208; G=7; plates=[]
for g in('gauge','light','dark','red','brown','bamboo','gold','visor','tpu-black','tpu-red','weapon'):
    ks=[k for k,n,q in it for _ in range(n) if q==g]; ks.sort(key=lambda k:-min(sz(k)[1],LIM)); cur=None
    for k in ks:
        w,d,h=sz(k); done=False
        for pl in [p for p in plates if p['g']==g]:
            for r in pl['rows']:
                if r['x']+w<=LIM and d<=r['h']+.01: pl['it'].append((k,r['x']+w/2,r['y']+d/2)); r['x']+=w+G; done=True; break
            if done: break
            y=sum(r['h']+G for r in pl['rows'])
            if y+d<=LIM: pl['rows'].append(dict(x=w+G,y=y,h=d)); pl['it'].append((k,w/2,y+d/2)); done=True; break
        if not done: plates.append(dict(g=g,rows=[dict(x=w+G,y=0,h=d)],it=[(k,w/2,d/2)]))
def tri(m): g=m.to_mesh(); return np.asarray(g.vert_properties,float)[:,:3],np.asarray(g.tri_verts,int)
TR={k:tri(m) for k,m in L.items()}
def mf3(path,items):
    ks=sorted({k for k,_,_ in items}); x='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
    for i,k in enumerate(ks,1): v,t=TR[k]; x+=f'<object id="{i}" type="model" name="{k}"><mesh><vertices>'+''.join('<vertex x="%.3f" y="%.3f" z="%.3f"/>'%tuple(q) for q in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(q) for q in t)+'</triangles></mesh></object>'
    x+='</resources><build>'+''.join(f'<item objectid="{ks.index(k)+1}" transform="1 0 0 0 1 0 0 0 1 {a:.3f} {b:.3f} 0"/>' for k,a,b in items)+'</build></model>'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model',x)
gram=lambda k:min(ALL[k].volume(),ALL[k].surface_area()*1.2+.2*ALL[k].volume())*(1.21e-3 if base(k) in('sole','scarf') else 1.27e-3)
rep=[]; n=0; from collections import Counter
for i,p in enumerate(plates):
    bb=np.array([[x-sz(k)[0]/2,y-sz(k)[1]/2,x+sz(k)[0]/2,y+sz(k)[1]/2] for k,x,y in p['it']]); lo,hi=bb[:,:2].min(0),bb[:,2:].max(0); sh=110-(lo+hi)/2; p['it']=[(k,x+sh[0],y+sh[1]) for k,x,y in p['it']]; assert (hi-lo<=LIM+.1).all(),(p['g'],hi-lo)
    for a in range(len(bb)):
        for b in range(a+1,len(bb)): assert (bb[a][:2]>=bb[b][2:]).any() or (bb[b][:2]>=bb[a][2:]).any()
    c,mt=CN[p['g']]; f='xiake-bot-plate-%02d-%s-%s.3mf'%(i,p['g'].replace('tpu-',''),'tpu' if 'TPU' in mt else 'petg'); mf3(O+'/'+f,p['it']); ct=Counter(k for k,_,_ in p['it'])
    rep.append(dict(file=f,color=c,material=mt,parts=dict(ct),size=[round(float(v)) for v in hi-lo]+[round(max(sz(k)[2] for k in ct))],grams=round(sum(gram(k)*q for k,q in ct.items())),support=[k for k in ct if base(k) not in NOS],items=[(k,round(x,2),round(y,2)) for k,x,y in p['it']]))
bad=0
for k,(v,t) in TR.items():
    trimesh.Trimesh(v,t,process=False).export(f'{O}/parts/{k}.stl'); q=trimesh.load(f'{O}/parts/{k}.stl'); q.merge_vertices(); ok=q.is_watertight and abs(q.volume-ALL[k].volume())<.01*ALL[k].volume(); bad+=not ok; ok or print('有问题',k,q.is_watertight,round(q.volume,1),round(ALL[k].volume(),1))
for r in rep: z=zipfile.ZipFile(O+'/'+r['file']); x=E.fromstring(z.read('3D/3dmodel.model')); assert len(x.findall('.//{*}item'))==sum(r['parts'].values())
json.dump(rep,open(O+'/plates.json','w'),ensure_ascii=False,indent=1); json.dump(PM,open(O+'/matrix.json','w'))
for r in rep: print(r['file'],r['size'],'%d g'%r['grams'],sum(r['parts'].values()),'件')
print('零件种类',len(TR),'打印件数',sum(sum(r['parts'].values()) for r in rep),'总重 %d g'%sum(r['grams'] for r in rep),'不合格',bad)
