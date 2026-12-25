import json,re
SAFE='新规则有五条：清单上的东西不碰；前脚只能朝两侧时只伸一只手，升降柱最高 160 mm；一只脚离了地就停住，收手，降下来，重新撑脚；离台阶 1 米内和抬起护板时走 0.3 米/秒；有人在东西旁边就先等。同样 10 套房子（1–10 号），固定规则，不是 AI，用的是 K4 的手测完之前借来的夹取数：加规则前平均 15.4 分钟，放对 135/136；加规则后把有水的杯子都当成凉的来收，15.2 分钟，136/136。相差 0.2 分钟，在随机误差以内，看不出规则让它变慢。实际规则下，11 个有水的杯子留给人，平均 14.0 分钟，放对 125/125，另外 31 件只告诉主人。用时变短是因为少收了东西，不是变快了。这 10 套里前脚朝两侧的情况几乎没有出现，也没有台阶，所以这两条在这里不花时间，不代表别的房子也不花。另外每撑脚约 90 秒就故意让一只脚离地，10 套共 84 次，每次都停住、收手、降下来了，平均每次多花约 12 秒。脚多久会离地一次没有数据，所以平时不算进成绩。'
PERSON='同样的规则，20 套房子（1–20 号），有一个人不看路地来回走，每 0.05 秒查一次距离、车速、升降柱和手。改之前每套都有违规：动作只在开始前看人，人中途走近也不减速。改成随时限速后，人进 0.5 米时，机器人还在刹车的时间 20 套加起来约 0.4 秒，每次都在半秒内停住；其余没有违规。20 套里一共等满 8 秒、请人让开 71 次，假设人会照做。人如果自己走过来，仍可能碰到停着的机器人。这些数都假设机器人每次都能看到人，0.2 秒后就知道人在哪里。真机可能漏看，没有测过。'
BASKET='对这种每样东西各有固定位置的整理，筐不省时间：30 套房子平均，不带筐 15.4 分钟，带筐 15.2 分钟，差别在误差以内。硬要多用筐，反而慢 0.8 到 3.1 分钟，因为东西要送去不同的地方，路没少走，每件还要多放、多看、多拿一次。'
S=[1,2,3,4,5,201,202,203,204,205]
def rule(t,rs=('1-60','201-230'),k='tray'): return [json.loads(l) for f in rs for l in open(f'res/{t}-{f}-{k}.txt') if l.startswith('{')]
def live(t): return [json.load(open(f'live/{t}-{s}/result.json')) for s in S]
def row(R):
    a=lambda k:sum(r[k] for r in R); n=len(R); can=sum(r['total']+r['human']>0 and r['human']==0 and r['shirt']['total']==0 for r in R)
    return dict(n=n,ok=a('ok'),total=a('total'),unf=a('unfolded'),human=a('human'),left=a('total')-a('ok')-a('unfolded'),nearly=a('nearly'),clear=a('clear'),can=can,min=a('min')/n,mx=max(r['min'] for r in R),mn=min(r['min'] for r in R),calls=(a('calls')/n if 'calls' in R[0] else None),ends={r['end'] for r in R})
D={'r95':row(rule('n')),'c95':row(live('n')),'rk3':row(rule('nk')),'ck3':row(live('nk'))}
for k,v in D.items(): print(k,v)
for t in ('nb','nc','n1','np'): print(t,row(rule(t,('1-60',),'notray' if t=='nb' else 'tray')))
print('n 1-60',row(rule('n',('1-60',))),'\nsame ten by rule',row([r for r in rule('n') if r['s'] in S]),'\nk3 ten',row([r for r in rule('nk') if r['s'] in S]))
def table(c,r):
    f=[('房间数',lambda v:v['n']),('放对的东西，衣服叠好才算',lambda v:f"{v['ok']}/{v['total']}（{v['ok']/v['total']*100:.1f}%）"),('衣服送到了，没叠',lambda v:v['unf']),('漏看、够不到、反复掉',lambda v:v['left']),('除了没叠的衣服和太重的箱子，全部收好的房间',lambda v:f"{v['nearly']}/{v['n']}"),('一件不剩、完全不用人的房间',lambda v:f"{v['clear']}/{v['n']}"),('平均用时',lambda v:f"{v['min']:.1f} 分钟"),('最慢一套',lambda v:f"{v['mx']:.1f} 分钟")]
    return '<div class="scroll"><table class="res"><tr><th></th><th>Claude 判断</th><th>固定规则，不是 AI</th></tr>'+''.join(f'<tr><td>{n}</td><td>{g(c)}</td><td>{g(r)}</td></tr>' for n,g in f)+'</table></div>'
CLOTHES='乱堆的衣服，机器人现在叠不好：物理仿真里最好的办法，毛巾 20 次成 4 次，大人 T 恤 20 次一次没成。所以第一版只把衣服按上衣、裤子分到两个筐里，<b>已分类，没有叠</b>。得分里衣服进对了筐就算放对，同时一直写出原来的分数，也就是叠好才算。两个数的差别只是规则变了，不是机器人变强了。'
BOARD='如果由人先把衣物摊平在折叠板上，机器人推板来叠，20 次能成 11 到 15 次：毛巾 15，小孩 T 恤 11，大人裤子 11。大人 T 恤只有 7 次，长袖一次没成。这也是仿真，用的是以前那只手；这个页面里不演示折叠。认出是上衣还是裤子，页面按每次都认对来算，这是假设。'
import os,sys
sys.path.insert(0,os.getcwd())
from sum_f4 import L as LF,S as SF
F,C=SF(LF('f4')),SF(LF('f4cold'))
print('K4',F); print('K4 cold',C)
pc=lambda a,b:f'{a}/{b}（{a/b*100:.1f}%）'
def trow(n,g): return f'<tr><td>{n}</td><td>{g(F)}</td><td>{g(C)}</td></tr>'
NEW=[('房间数',lambda v:v['n']),('现在的规则：该收的都放对了，衣服进对筐就算',lambda v:pc(v['ok'],v['total'])),('原来的规则：衣服叠好才算，有水的杯子也要收',lambda v:pc(v['okFold'],v['totalFold'])),('该收的一件不剩的房间',lambda v:f"{v['nearly']}/{v['n']}"),('其中，除了 2 件不碰的，也没有别的要人收',lambda v:f"{v['only_leave']}/{v['n']}"),('按原来的规则，一件不剩的房间',lambda v:f"{v['oldall']}/{v['n']}"),('只分类、没有叠的衣服',lambda v:v['sorted']),('没有碰、告诉你的',lambda v:f"{v['told']} 件，其中有水的杯子 {v['toldCups']}"),('太重要人搬的箱子',lambda v:v['human']),('平均用时',lambda v:f"{v['min']:.1f} 分钟"),('最快和最慢',lambda v:f"{v['mn']:.1f} 和 {v['mx']:.1f} 分钟"),('平均走的路',lambda v:f"{v['dist']:.0f} 米"),('平均耗电（估计）',lambda v:f"{v['wh']:.1f} Wh"),('没夹住的次数',lambda v:f"{v['miss']}/{v['grabs']-v['human']}")]
TN={'drive':'行走','look':'看','legs':'收放支腿','turn':'转身','arm':'手臂','lift':'升降'}
h='<h2>平均成绩：K4，固定规则，不是 AI</h2><p>90 套随机房子（1–60、201–230 号），每套 14 件，另放 2 件不碰的。都由固定规则跑，没有用 Claude，所以它测的是机器人和程序，不是 AI 的判断。Claude 用 K4 还没有平均成绩。</p>'
h+='<div class="scroll"><table class="res"><tr><th></th><th>现在的规则：有水的杯子不碰</th><th>主人说过水都是凉的</th></tr>'+''.join(trow(*x) for x in NEW)+'</table></div>'
h+='<p>原来的规则和现在的规则，算的是同一批结果。差别只来自没叠的衣服和没碰的满杯，不是机器人变强了。</p><h3>时间花在哪里（分钟）</h3><div class="scroll"><table class="res"><tr><th></th><th>有水的杯子不碰</th><th>水都是凉的</th></tr>'+''.join(trow(TN[k],lambda v,k=k:f"{v['T'].get(k,0):.1f}") for k in TN)+'</table></div>'
h+='<h3>主要哪里没做好</h3><p>没收好的只有两件：37 号房的苹果滚到马桶后面，手伸不过去；230 号房沙发上的一件垃圾没有看到。第二件在右边那一列里收到了。没夹住的都会再夹。左边一列里 103 次没夹住，有 73 次来自没有测过、按假设 15% 起算的四样：垃圾 26、牙膏 20、苹果 16、纸箱 11。测过的里面，贴墙的鞋最差，13 次有 9 次没夹住，用的是以前那只手的数。</p>'
h+='<p>鞋放上鞋架按 5/5 算，但只试过 5 次。如果其实还是以前的 3/5，30 套房子的平均用时从 13.7 变成 RACKMIN 分钟，鞋最后还是都收好了。房间是随机的，约每 16 件有 1 件贴墙或卡角，这个比例是假设。</p>'
PR=SF(LF('f4press')); print('press short',PR['ok'],PR['total'],PR['nearly'])
h+=f"<p><b>书的成绩有一个条件。</b>两只手端平放的书，每只手臂要从侧面压 25 牛。90 套里端书大多要把手臂伸到一半以外，按计算，设计里手臂侧向的电机压不到这么大的力，只有手臂收短时才够。如果书只能在手臂收短时端，成绩是 {pc(PR['ok'],PR['total'])}，一件不剩的房间从 {F['nearly']} 套变成 {PR['nearly']} 套，有 {F['ok']-PR['ok']} 本书要人收。</p>"
RK=SF(LF('f4rack',['1-30'])); h=h.replace('RACKMIN',f"{RK['min']:.1f}"); print('rack 3/5',RK['min'],RK['ok'],RK['total'],'same homes',SF([r for r in LF('f4') if r['s']<=30])['min'])
h+='<h2>衣服怎么算</h2><p>'+CLOTHES+'</p><p>'+BOARD+'</p>'
h+='<h2>旧设计 1798192195-95e0 的平均成绩</h2><p>按原来的规则算。那时衣服是放到衣物架上，不是分类进筐，所以只能和上面右边一列里“原来的规则”那一行比；夹取次数也换过，差几件不能说明哪版更好。</p>'+table(D['c95'],D['r95'])
h+='<p>房间是随机的，每套 14 件，重箱子不算在内。约每 16 件有 1 件贴墙或卡角，这个比例是假设。没测过的夹取按假设值算。</p>'
h+='<h2>安全规则花了多少时间</h2><p>'+SAFE+'</p>'
h+='<h2>有人在家（旧设计）</h2><p>'+PERSON+'</p><h2>收纳筐值不值（旧设计）</h2><p>'+BASKET+'</p>'
p=open('page.html').read(); p=re.sub(r'<div id="results">.*?</div><div class="scroll"><table id="facts">',lambda m:'<div id="results">'+h+'</div><div class="scroll"><table id="facts">',p,flags=re.S)
p=p.replace('#weak td,#weak th,#basket td','.res td,.res th,#weak td,#weak th,#basket td') if '.res td' not in p else p
open('page.html','w').write(p)
