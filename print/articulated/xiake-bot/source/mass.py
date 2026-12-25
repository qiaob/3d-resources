import motion as M,time
t=time.time(); m=M.geo()[2]; print('总重 %.0f g'%sum(v[0] for v in m.values()),'重心',(sum(v[1] for v in m.values())/sum(v[0] for v in m.values())).round(1),'%.0fs'%(time.time()-t)); print({k:round(v[0]) for k,v in m.items() if k[0]!='R'})
