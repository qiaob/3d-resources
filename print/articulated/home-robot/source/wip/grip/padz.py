import pads; from pads import *
src=open('k5x.py').read(); a=src.index('def bottle('); b=src.index('def mug(')
for dz in(.006,):
    ns=dict(k5x.__dict__); exec(src[a:b].replace("+[0,0,.141]","+[0,0,%g]"%(.141+dz)),ns); t=time.time(); show(PADN+' | neck ring, hand %+d mm along the neck, power cut all'%(dz*1e3),[ns['bottle'](i,'ring','all') for i in range(60)],t)
