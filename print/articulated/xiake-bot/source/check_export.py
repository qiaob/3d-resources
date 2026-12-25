"""核对成品：STL 和 3MF 是否封闭、数量、尺寸、贴床，限位表和 bot.py 是否一致"""
import sys
import trimesh,glob,os,json,re,numpy as np,bot as B
import zipfile,xml.etree.ElementTree as E
def rd(f):
    r=E.fromstring(zipfile.ZipFile(f).read('3D/3dmodel.model')); q='{%s}'%r.tag.split('}')[0][1:]; O={}; o=[]
    for x in r.iter(q+'object'):
        O[x.get('id')]=trimesh.Trimesh([[float(v.get(k)) for k in 'xyz'] for v in x.iter(q+'vertex')],[[int(t.get('v%d'%i)) for i in(1,2,3)] for t in x.iter(q+'triangle')])
    for it in r.iter(q+'item'):
        m=O[it.get('objectid')].copy(); t=it.get('transform')
        if t: v=np.array(list(map(float,t.split()))).reshape(4,3); M=np.eye(4); M[:3,:3]=v[:3].T; M[:3,3]=v[3]; m.apply_transform(M)
        o.append(m)
    return o
D=(sys.argv[1] if len(sys.argv)>1 else '/r/print/articulated/xiake-bot')+'/'; bad=[]; n=0
for f in sorted(glob.glob(D+'model/parts/*.stl')+glob.glob(D+'model/arm/parts/*.stl')):
    m=trimesh.load(f); n+=1
    if not(m.is_watertight and m.volume>0 and m.body_count==1): bad.append(os.path.basename(f))
print('STL',n,'不合格',bad or '无')
bom=open(D+'BOM.md').read(); tot=0; V=0
for f in sorted(glob.glob(D+'model/*.3mf')):
    g=rd(f); e=np.max([m.bounds[1] for m in g],0)-np.min([m.bounds[0] for m in g],0); tot+=len(g); r=[l for l in bom.split('\n') if os.path.basename(f) in l][0]; d=[int(x) for x in re.search(r'\| (\d+) × (\d+) × (\d+) \|',r).groups()]
    if not np.allclose(e,d,atol=1) or not all(m.is_watertight for m in g) or max(e[:2])>208: print('不符',f,e,d)
    if min(m.bounds[0][2] for m in g)<-.01 or max(m.bounds[0][2] for m in g)>.01: print('没贴床',f)
print('3MF 打印件',tot)
A=open(D+'ASSEMBLY.md').read(); J={'胯转':'hipA','胯侧摆':'hipB','抬腿':'thigh','膝':'shin','踝俯仰':'ankle','踝侧摆':'foot','肩俯仰':'shoulder','肩侧抬':'armA','上臂转':'armB','肘':'forearm','腕转':'wrist','腕俯仰':'hand','腰':'torso','转头':'neck','点头':'head'}
for k,j in J.items():
    a=re.search(r'\| %s \| (−?\d+) 到 (−?\d+) \|'%k,A); a=[int(x.replace('−','-')) for x in a.groups()]; b=B.JD['L'+j if 'L'+j in B.JD else j][4:6]
    if list(map(float,a))!=list(map(float,b)): print('限位不符',k,a,b)
print('限位核对',len(J))
