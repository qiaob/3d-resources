"""导出：每个零件 STL、分盘 3MF、预览 GLB、清单"""
import armp as A,numpy as np,zipfile,json,struct,os,trimesh
from manifold3d import Manifold
O='/out/print'; os.makedirs(O+'/parts',exist_ok=True)
P=A.build(); P.pop('sword'); P['sword_a']=A.sword_half(1); P['sword_b']=A.sword_half(-1); P['gauge']=A.gauge()
UP={'+y':(0,0,0),'-y':(180,0,0),'+x':(0,0,90),'-x':(0,0,-90),'+z':(-90,0,0)}
o=dict(stand_post='+y',stand_head='+y',link_a='+y',link_b='+x',link_c='-y',link_d='+y',link_e='-x',hand_yoke='+y',palm='+x',palm_cover='-x',thumb='-y',gauge='+y',sword_a='+x',sword_b='-x')
SUP={'link_a','link_b','link_c','link_d','link_e','hand_yoke','palm','thumb'}
def lay(k):
    m=P[k].rotate(UP[o.get(k,'+z')]).rotate((90,0,0)); b=np.array(m.bounding_box()); return m.translate((-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]))
L={k:lay(k) for k in P}
PL={'plate-0-fit-gauge':['gauge'],'plate-1-stand':['stand_post'],'plate-2-arm-light':['link_a','link_c','link_d','palm_cover']+[n+'_2' for n in A.FZ],'plate-3-arm-dark':['stand_head','link_b','link_e','palm']+[n+'_1' for n in A.FZ],'plate-4-accent':['hand_yoke','thumb'],'plate-5-sword':['sword_a','sword_b']}
assert sorted(sum(PL.values(),[]))==sorted(P)
def tri(m): g=m.to_mesh(); return np.asarray(g.vert_properties,float)[:,:3],np.asarray(g.tri_verts,int)
def mf3(path,items):
    x='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
    for i,(k,m,p) in enumerate(items,1): v,t=tri(m); x+=f'<object id="{i}" type="model" name="{k}"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(q) for q in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(q) for q in t)+'</triangles></mesh></object>'
    x+='</resources><build>'+''.join(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {p[0]:.3f} {p[1]:.3f} 0"/>' for i,(k,m,p) in enumerate(items,1))+'</build></model>'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model',x)
rep={}
for n,ks in PL.items():
    ks=sorted(ks,key=lambda k:-np.ptp(np.array(L[k].bounding_box()).reshape(2,3)[:,1])); x=y=h=0; it=[]; W=200; gap=8
    for k in ks:
        b=np.array(L[k].bounding_box()).reshape(2,3); w,d=np.ptp(b[:,0]),np.ptp(b[:,1])
        if x and x+w>W: x=0; y+=h+gap; h=0
        it.append([k,L[k],[x+w/2,y+d/2]]); x+=w+gap; h=max(h,d)
    lo=np.min([np.array(m.bounding_box())[:2]+p for k,m,p in it],0); hi=np.max([np.array(m.bounding_box())[3:5]+p for k,m,p in it],0); sh=110-(lo+hi)/2
    for i in it: i[2]=np.array(i[2])+sh
    pl=[m.translate((*p,0)) for k,m,p in it]; assert sum((a^b).volume() for i,a in enumerate(pl) for b in pl[i+1:])==0; assert (hi-lo<216).all(),(n,hi-lo)
    mf3(f'{O}/xiake-arm-{n}-petg.3mf',it); w=sum(min(P[k].volume(),P[k].surface_area()*1.2+.2*P[k].volume())*1.27e-3 for k in ks); rep[n]=dict(parts=ks,size=[*(hi-lo).round(0).tolist(),round(max(m.bounding_box()[5] for m in pl),1)],grams=round(w),support=[k for k in ks if k in SUP])
for k,m in L.items(): v,t=tri(m); trimesh.Trimesh(v,t,process=False).export(f'{O}/parts/{k}.stl')
# 复查导出的文件：重新读入，确认封闭、体积一致
bad=0
for k in L: q=trimesh.load(f'{O}/parts/{k}.stl'); q.merge_vertices(); ok=q.is_watertight and abs(q.volume-P[k].volume())<.01*P[k].volume(); bad+=not ok; (ok or print('有问题',k,q.is_watertight,q.volume,P[k].volume()))
for n in PL: 
    import xml.etree.ElementTree as E; z=zipfile.ZipFile(f'{O}/xiake-arm-{n}-petg.3mf'); r=E.fromstring(z.read('3D/3dmodel.model')); assert len(r.findall('.//{*}item'))==len(PL[n])
json.dump(rep,open(O+'/plates.json','w'),ensure_ascii=False,indent=1)
for n,v in rep.items(): print(n,v)
print('零件',len(L),'不合格',bad)
