import json,math,collections as C,statistics as S
def rd(f):
    try: return [json.loads(l) for l in open('out/'+f)]
    except FileNotFoundError: return []
def wil(k,n,z=1.96):
    if not n: return '-'
    p=k/n; d=1+z*z/n; c=p+z*z/2/n; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n); return f'{k}/{n} {100*k/n:.0f}% ({100*(c-h)/d:.0f}-{100*(c+h)/d:.0f})'
print('== hold'); g=C.defaultdict(dict)
for r in rd('h95.jsonl'): g[(r['des'],r['case'],r['err'],r['loop'],r['kind'])][r['i']]=r
for k,v in sorted(g.items(),key=str):
    v=list(v.values()); n=len(v); o=C.Counter(r['out'] for r in v); w=C.Counter(r['why'] for r in v if r['why']); print(*k,'held',wil(o['held'],n),'in hand',wil(o['held']+o['slip'],n),dict(o),dict(w),'tries %.2f'%(sum(r['tries'] for r in v)/n),'1st %d'%sum(r['tries']==1 and r['out'] in('held','slip') for r in v))
print('== force'); g=C.defaultdict(list)
for r in rd('f95.jsonl'): g[r['kind']].append(r)
for k,v in g.items():
    v=[r for r in v if r['plan']]; n=len(v); q=sorted(r['need'] if r['need'] is not None else 99 for r in v); P=lambda a:q[min(n-1,int(a*n))]
    print(k,n,'need lo %.1f p50 %.1f p90 %.1f max %.1f none %d'%(q[0],P(.5),P(.9),q[-1],sum(x==99 for x in q)))
    for m in('fixed','cur','pad'): print('    ',m,'held uncrushed',wil(sum(not r[m]['lost'] and not r[m]['crush'] for r in v),n),'dropped',sum(bool(r[m]['lost']) and r[m]['lost']!='没夹到' for r in v),'nogrip',sum(r[m]['lost']=='没夹到' for r in v),'crush',sum(r[m]['crush'] for r in v),'peak p50 %.1f max %.1f'%(S.median(r[m]['peak'] for r in v),max(r[m]['peak'] for r in v)),dict(C.Counter(r[m]['lost'] for r in v if r[m]['lost'])))
print('== flat'); g=C.defaultdict(list)
for r in rd('fl95.jsonl'): g[(r['kind'],r['meth'],'nail' if r['nails'] else 'plain',r['gmin'])].append(r)
for k,v in g.items(): print(*k,wil(sum(r['ok'] for r in v),len(v)),dict(C.Counter(r['why'] for r in v if r['why'])))
print('== basket'); g=C.defaultdict(list)
for f in('b95.jsonl',):
  for r in rd(f): g[(r['var'],r['strat'])].append(r)
for k,v in g.items():
    n=len(v); f=[r for r in v if '装不下' not in r['why']]; ok=[r for r in f if r['ok']]
    print(*k,'all',wil(sum(r['ok'] for r in v),n),'| fits',wil(len(ok),len(f)),'T %.0f'%(S.mean(r['T'] for r in ok) if ok else 0),'moved %.1f'%S.mean(r['moved'] for r in f),dict(C.Counter(r['why'] for r in v if r['why'])))
    for lab,t in(('on top',lambda r:r['cover']<.2),('part',lambda r:.2<=r['cover']<=.8),('buried',lambda r:r['cover']>.8),('wall',lambda r:r['wall']),('corner',lambda r:r['corner']),('flat floor',lambda r:r['flat'])):
        x=[r for r in f if t(r)]; print('     ',lab,wil(sum(r['ok'] for r in x),len(x)),end=';')
    print()
    if k[1]=='all': print('   left behind',sum(r.get('left',0) for r in f),'of',sum(r['n']-r['overflow'] for r in f))
