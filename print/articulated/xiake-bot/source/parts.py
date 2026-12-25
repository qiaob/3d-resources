"""全部零件：生成、缓存、按名字取用。零件都在装配位置（世界坐标，毫米）。"""
import pickle,sys,os,time,hashlib,numpy as np
import body as H, armp as A, shapes as B
from body import OUT,CUT,bx,rod,D
from manifold3d import Manifold,Mesh
C='/out/parts.pkl'; TR=(-77.,D,0.)
ARML=dict(link_a='shoulder',link_b='armA',link_c='armB',link_d='forearm',link_e='wrist',hand_yoke='hand',palm='hand',palm_cover='hand',thumb='th1',index_1='fA1',middle_1='fA1',ring_1='fB1',little_1='fB1',index_2='fA2',middle_2='fA2',ring_2='fB2',little_2='fB2')
ARMM=dict(link_a='shell',link_b='ink',link_c='shell',link_d='shell',link_e='ink',hand_yoke='red',palm='ink',palm_cover='shell',thumb='red')
def hx(m,s): return m^(bx(0,60,-90,90,-300,300) if s>0 else bx(-60,0,-90,90,-300,300))
def pins(m,zs): return CUT(m,*[rod((-2.2,y,z),(2.2,y,z),.95) for y,z in zs])
W=B.weapons()
def u(k,*mt): return OUT(*[m for t in mt for m in W[k][t]])
def dao(): return pins(u('dao','steel','gold','ink'),[(0,-12),(0,14),(5,70)])
def spear_head(): m=OUT(*W['spear']['steel'],*[g for g in W['spear']['gold'] if g.bounding_box()[2]>0],*W['spear']['red']); return CUT(m,rod((0,0,150),(0,0,202),4.1))
def spear_end(): return CUT(rod((0,0,-136),(0,0,-114),5.6),rod((0,0,-131),(0,0,0),4.1))
def staff_cap(): return CUT(rod((0,0,121),(0,0,159),5.6),rod((0,0,0),(0,0,155),4.1))
WP=dict(sword_a=lambda:A.sword_half(1),sword_b=lambda:A.sword_half(-1),dao_a=lambda:hx(dao(),1),dao_b=lambda:hx(dao(),-1),spear_head=spear_head,spear_end=spear_end,staff_cap=staff_cap)
def arm(k): m=(A.PARTS[k]() if k in A.PARTS else A.finger(k[:-2])[int(k[-1])-1]); return m.translate(TR)
def table():
    """名称 → (连杆, 材质, 生成函数)；L_/R_ 开头的成对，L 由镜像得到或反之"""
    T={}
    for k,(f,l,m) in H.MID.items(): T[k]=(l,m,f,0)
    for k,(f,l,m) in H.LEG.items(): T['L_'+k]=('L'+l,m,f,0); T['R_'+k]=('R'+l,m,f,1)
    T['L_scabbard']=('torso','ink',H.scabbard,0); T['R_scabbard']=('torso','ink',H.scabbard,1)
    for k,l in ARML.items(): mt=ARMM.get(k,'ink' if k[-1]=='1' else 'shell'); f=(lambda k=k:arm(k)); T['R_'+k]=('R'+l,mt,f,0); T['L_'+k]=('L'+l,mt,f,1)
    return T
T=table(); arr=lambda m:(lambda g:(np.asarray(g.vert_properties,np.float32)[:,:3],np.asarray(g.tri_verts,np.uint32)))(m.to_mesh()); un=lambda a:Manifold(Mesh(vert_properties=a[0],tri_verts=a[1]))
os.makedirs('/out/p',exist_ok=True); fn=lambda k:'/out/p/%s.npz'%k
def get(k): z=np.load(fn(k)); return un((z['v'],z['t']))
def load(ks=None):
    P={}
    for k,(l,m,f,mir) in T.items():
        if ks is None or k in ks: x=get(('R_' if k[0]=='L' else 'L_')+k[2:] if mir else k); P[k]=x.mirror((1,0,0)) if mir else x
    return P,{k:get(k) for k in WP}
def job(k):
    t=time.time()
    try: v,q=arr((WP[k] if k in WP else T[k][2])())
    except Exception as e: return k,'出错 '+repr(e)[:300]
    m=un((v,q)); np.savez(fn(k),v=v,t=q); n=len(m.decompose()); return k,'%.1fs 三角%d%s'%(time.time()-t,len(q),'' if n==1 else ' !!块数%d'%n)
if __name__=='__main__':
    # parts.py i n [名字…]：第 i 组（共 n 组）；每件单独存盘，中断不丢
    from multiprocessing import get_context; i,n=int(sys.argv[1]),int(sys.argv[2]); ks=[k for k in T if not T[k][3]]+list(WP); a=sys.argv[3:]
    ks=[k for k in ks if k in a or k[2:] in a] if a else [k for k in ks if '-m' not in a]; ks=ks[i::n]
    with get_context('fork').Pool(2) as p:
        for k,s in p.imap_unordered(job,ks): print('%-14s'%k,s,flush=True)
