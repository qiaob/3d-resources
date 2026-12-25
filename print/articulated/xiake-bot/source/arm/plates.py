import numpy as np,trimesh,json
from pic import render,sheet
from multiprocessing import Pool
R=json.load(open('/out/print/plates.json')); C=[(236,229,216),(120,150,190),(200,120,90),(150,180,130)]
def job(n):
    x=y=h=0; L=[]
    for i,k in enumerate(R[n]['parts']):
        m=trimesh.load(f'/out/print/parts/{k}.stl'); v=np.array(m.vertices); w,d=np.ptp(v[:,0]),np.ptp(v[:,1])
        if x and x+w>200: x=0; y+=h+8; h=0
        v=v-[v[:,0].min(),v[:,1].min(),0]+[x,y,0]; x+=w+8; h=max(h,d); L.append((np.c_[v[:,0],v[:,2],-v[:,1]],np.array(m.faces),C[i%4]))
    a=np.concatenate([l[0] for l in L]); return render(L,(25,38),size=640,ctr=tuple((a.min(0)+a.max(0))/2),span=max(np.ptp(a,0))*1.15)
if __name__=='__main__':
    with Pool(2) as p: sheet(p.map(job,list(R),1),3,'/out/plates.jpg')
