import sys,json,time
import force; from force import *
class Fx:
    on=False;dp=None
    def __call__(c,s): s.gc=max(0,s.gc-1.2*.004) if s.gc>0 else 0
def shoe(des,site,mode,seed):
    rng=np.random.default_rng(seed*131+5); o=OBJ['shoe']; m=rng.uniform(*o['m']); mu=rng.uniform(*o['fr']); s=Scene([('shoe',m,mu,(0,0,.051),None)],des=des); s.step(150); p,R=s.opose(0)
    x=.03 if site=='middle' else -.09; g=D(s.des['gmax']); off=rng.normal(0,.0036/1.41,2) if mode=='typ' else np.array([rng.normal(0,.002),rng.choice([-1,1])*float(mode)*1e-3])
    a=rng.normal(0,D(1)); y=np.array([-math.sin(a),math.cos(a),0]); d=np.array([0,0,-1.]); Rg=np.c_[np.cross(y,d),y,d]; zt=(.030 if site=='middle' else .034)+rng.normal(0,.001); pc=np.array([p[0]+x+off[0],p[1]+off[1],zt+s.des['tipz']]); c=Fx(); st=carry(s,(pc,Rg,.08,g),c,seed)
    return dict(ok=not st,why=st,mu=mu,m=m,off=float(off[1]),F=getattr(c,'f0',0))
def block(des,m,mu,seed,w=.036):
    rng=np.random.default_rng(seed*17+3); OBJ['blk']=dict(g=[('box',(.025,w,.05),(0,0,0),(0,0,0))],m=(m,m)); CL['blk']=cloud('blk',120)
    s=Scene([('blk',m,mu,(0,0,.051),None)],des={**des,'T':des['T']*rng.uniform(.9,1.1)}); s.step(100); p,_=s.opose(0); a=rng.normal(0,D(2)); y=np.array([-math.sin(a),math.cos(a),0]); d=np.array([0,0,-1.]); Rg=np.c_[np.cross(y,d),y,d]
    pc=p+[rng.normal(0,.004),rng.normal(0,.0025),rng.uniform(0,.02)]; c=Fx(); F=[]
    st=carry(s,(pc,Rg,2*w,D(55)),c,seed); return dict(ok=not st,why=st,F=getattr(c,'f0',0))
if __name__=='__main__':
    what,tag,n=sys.argv[1:4]; n=int(n); fo=open(f'out/{tag}.jsonl','a')
    if what=='shoe':
        for vn in sys.argv[4].split(','):
            for site in __import__('os').environ.get('SITE','middle,heel').split(','):
                for mode in(('0','7.5','10') if vn=='k5' else ('typ','7.5','10')):
                    r=[shoe(VARS[vn],site,mode,i) for i in range(n)]; w={}
                    for x in r: w[x['why']]=w.get(x['why'],0)+1; fo.write(json.dumps(dict(x,des=vn,site=site,mode=mode),ensure_ascii=False,default=float)+'\n')
                    fo.flush(); print('shoe',vn,site,mode,'%d/%d'%(sum(x['ok'] for x in r),n),w,'T %.2f side %.1f N'%(VARS[vn].get('T',DES['T']),np.median([x['F'] for x in r])),flush=True)
    else:
        T=float(sys.argv[4]); vn='k1'
        for mu in(.5,.3,.7):
            f0=8.2 if T<1 else 14.; m0=2*mu*f0/9.81
            for k in(.5,.6,.7,.8,.9,1.0):
                r=[block({**grip.K1,'T':T},k*m0,mu,i) for i in range(n if mu==.5 else n//2)]; ok=sum(x['ok'] for x in r); w={}
                for x in r: w[x['why']]=w.get(x['why'],0)+1; fo.write(json.dumps(dict(x,T=T,mu=mu,m=k*m0,k=k),ensure_ascii=False,default=float)+'\n')
                fo.flush(); print('block T',T,'mu',mu,'m %.2f'%(k*m0),'%d/%d'%(ok,len(r)),'side force %.1f'%np.median([x['F'] for x in r]),w,flush=True)
                if ok/len(r)<.7: break
