import sys,json,time
from grip import *
# hold.py tag n case err loop kinds [des-json]
tag,n,case,err,loop,kinds=sys.argv[1:7]; vn=sys.argv[7] if len(sys.argv)>7 else 'base'; des=VARS[vn]
f=open(f'out/{tag}.jsonl','a')
for k in kinds.split(','):
    t=time.time(); C={}; Fs=[]
    for i in range(int(n)):
        r=trial(k,i,int(err),loop=='1',case,des); r['tag']=tag; r['ver']='95e0'; r['i']=i; r['des']=vn; r['T']=(des or {}).get('T',DES['T']); f.write(json.dumps(r,ensure_ascii=False,default=float)+'\n'); Fs.append(r.get('F',0)); C[r['out']]=C.get(r['out'],0)+1; 
        if r['why']: C[r['why']]=C.get(r['why'],0)+1
    f.flush(); print('T %.2f'%(des or {}).get('T',DES['T']),'side %.1f N'%np.median(Fs),tag,vn,k,case,err,loop,C,'%.0fs'%(time.time()-t),flush=True)
