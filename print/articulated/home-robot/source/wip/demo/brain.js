/* 把“一串动作”变成机器人的行为；给 AI 写提示；不会画图，所以页面和无界面测试共用同一份 */
(function (root) {
const { World, ROOMS, DOORS, FURN, KINDS, homeId, LEAVE, SPEC, TRAY, NOFIT, ODDS, MEASURED, WEAK, PLACE, PACK, BIN, VOL, DIRTY, SINK, DOCK, HELD, Refuse, SIDE, roomOf, clamp } = root.TidyWorld;
const SPOTS = { bedroom: [3.0, 1.7], bath: [5.4, 1.7], kitchen: [8.1, 1.4], living: [8.2, 6.4], entry: [2.6, 6.6] };
const SPOTN = { bedroom: '卧室中间', bath: '卫生间中间', kitchen: '厨房中间', living: '客厅右侧', entry: '客厅左侧（门口）' };
const min = t => (t / 60).toFixed(1) + ' 分';

/* 有高台面的房间，要撑脚升高才看得到 */
const HIGH = { bedroom: 1, bath: 1, kitchen: 1 };
const g_ = (g, m) => g.includes(m.id);
class Runner {
  constructor(world, hooks = {}) { this.w = world; this.h = hooks; this.log = []; this.faults = {}; this.orders = []; this.acts = 0; this.lowTold = false; this.tries = {}; }
  item(id) { id = String(id || ''); const m = this.w.mem.get(id) || [...this.w.mem.values()].find(q => q.name === id); if (!m) throw new Refuse(`记忆里没有“${id}”，可能已经不在原处，要重新看`); return m; }
  arm(a) { a = String(a || ''); if (a === 'right' || a === 'left') return a; throw new Refuse('arm 只能是 right 或 left'); }
  fault(why, where) { const k = why.replace(/[\d.]+ ?(cm|kg)/g, 'N').replace(/只有 [\d.]+/, '只有 N') + '｜' + where; const f = this.faults[k] ||= { n: 0, ex: why, where }; f.n++; }
  target(to) {
    const w = this.w; if (to === 'sink') return { T: { ...SINK, y0: SINK.y - .05, kind: 'cup', load: .5 }, name: '水槽' };
    if (FURN[to]) { const f = FURN[to], q = f.inner || f.rect; let T = { x: (q[0] + q[1]) / 2, z: (q[2] + q[3]) / 2 };
      const big = Math.max(.1, ...[w.hold.right, w.hold.left, ...(w.tray || [])].filter(o => o && homeId(o) === to).map(o => KINDS[o.kind].r)) + .01;
      if (!f.bin && !f.flat) { let b = 1e9; T.all = []; for (let x = q[0] + .13; x <= Math.max(q[1] - .13, q[0] + .13); x += .1) for (let z = q[2] + .13; z <= Math.max(q[3] - .13, q[2] + .13); z += .1) { if (to === 'counter' && Math.abs(x - SINK.x) < .35) continue; if (w.objs.some(o => !w.held(o) && Math.abs(o.y - f.top) < .1 && Math.hypot(o.x - x, o.z - z) < KINDS[o.kind].r + big)) continue; const d = Math.hypot(x - w.r.x, z - w.r.z); T.all.push({ x, z, d }); } T.all.sort((a, b) => a.d - b.d); if (T.all.length) T = { ...T.all[0], all: T.all }; }
      const hk = [w.hold.right, w.hold.left, ...(w.tray || [])].filter(o => o && this.homeOf(o) === to).sort((a, b) => (HELD[b.kind]?.[0] || 0) - (HELD[a.kind]?.[0] || 0))[0]; return { T: { ...T, y: f.top + .04, y0: f.top, kind: hk && hk.kind, load: .4 }, name: f.name }; }
    const m = this.item(to); if (m.inHand) throw new Refuse(m.name + '已经在' + (m.inHand === 'tray' ? '筐里' : '手里')); return { T: { ...w.tOf(m, .3), also: m.kind === 'book' && SPEC.bookEdge && !m.two ? (at, k, g) => w.edgeAt(m, at, k, g) ? null : { why: '书要拖到桌边再夹，这里够不到桌边' } : null }, name: m.name, m };
  }
  spot(v) { const m = Array.isArray(v) ? v : String(v ?? '').match(/^\[?\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]?$/)?.slice(1); return m && isFinite(+m[0]) && isFinite(+m[1]) ? { x: clamp(+m[0], .1, 11.5), z: clamp(+m[1], .1, 8.5) } : null; }
  /* 每次夹完都看手掌摄像头和夹爪开度，确认了才往下走 */
  async sure(a, name) { const w = this.w, o = await w.check(a), mm = k => Math.round(Math.min(95, KINDS[k].h < .04 ? KINDS[k].h * 1000 + 4 : PACK[k][0] * 1600)); if (o) return { text: `${SIDE[a]}拿稳了${w.label(o)}${w.stateOf(o) ? '（' + w.stateOf(o) + '）' : ''}：夹爪停在约 ${mm(o.kind)} mm，手掌摄像头看得到它` };
    const N = w.after; w.after = null; return { text: `${SIDE[a]}没夹住${name}：夹爪合到底，手掌摄像头看到是空的` + (N ? '。转头又看了一眼原处' + (N.found.length ? '' : '，没看到它，可能掉在附近') : '，东西可能掉在附近，要重新看'), N, bad: true }; }
  tray(v) { return v.length ? v.map(q => `${q.id} ${q.name}（${q.top ? '在最上面' : '露出来一些'}，${PLACE[q.place]}）`).join('；') : '什么也看不到'; }
  /* 一个动作。返回 {text, news}；做不到就抛 Refuse */
  async step(s) {
    const w = this.w, d = String(s.do || '');
    if (d === 'go_to') {
      const to = String(s.to || ''); if (to === 'dock') { const N = await w.drive(DOCK); return { text: `到了充电座，走了 ${N.len.toFixed(1)} 米`, N, info: { ok: true } }; }
      if (SPOTS[to]) { const [x, z] = SPOTS[to], N = await w.drive({ x, z, yaw: w.bearing(x, z) }); return { text: `到了${SPOTN[to]}，走了 ${N.len.toFixed(1)} 米`, N, info: { ok: true } }; }
      const xz = this.spot(s.to); if (xz && s.p) { const N = await w.drive(s.p); return { text: `到了 [${s.p.x.toFixed(1)},${s.p.z.toFixed(1)}]，走了 ${N.len.toFixed(1)} 米`, N, info: { ok: true } }; } if (xz) { const G = w.field(); let b = null; for (let j = 0; j < G.nz; j++) for (let i = 0; i < G.nx; i++) { const x = G.X(i), z = G.Z(j), d = Math.hypot(x - xz.x, z - xz.z); if (d > .1 && (!b || d < b.d) && G.D[G.id(i, j)] < 1e8 && w.free(x, z)) b = { x, z, d }; } if (!b || b.d > 1.5) throw new Refuse('那附近走不到'); const N = await w.drive({ ...b, yaw: w.bearing(xz.x, xz.z, b.x, b.z) }); return { text: `到了 [${b.x.toFixed(1)},${b.z.toFixed(1)}]，走了 ${N.len.toFixed(1)} 米`, N, info: { ok: true } }; }
      const { T, name } = this.target(to), p = s.p || w.stand(T, s.for_legs ? (s.for_legs === 'corner' ? 'corner' : true) : false, w.sides); if (!p) { if (s.for_legs) this.fault('附近没有能撑开四条支腿的位置', name); throw new Refuse(name + '附近' + (s.for_legs ? '没有能撑开四条支腿的位置' : '没有能站的位置')); }
      w.r.want = p.lift; const N = await w.drive(p), open = w.legMode();
      return { text: `到了${name}旁，走了 ${N.len.toFixed(1)} 米。` + (p.ok ? (s.for_legs ? '撑开支腿后手能够到' : '不撑支腿就能够到') : '从这里还够不到：' + p.why) + (open === 'corner' ? '，这里能撑支腿' : open ? '，这里能撑支腿，但前脚要朝两侧，只能单手伸远' : '，这里撑不开支腿'), N, info: { ok: p.ok, open, why: p.why } };
    }
    if (d === 'look') { let dir = null; if (s.at != null && s.at !== 'around') { const q = this.spot(s.at) ? this.spot(s.at) : SPOTS[s.at] ? { x: SPOTS[s.at][0], z: SPOTS[s.at][1] } : this.target(String(s.at)).T; dir = w.bearing(q.x, q.z); } const N = await w.look(dir, s.height); return { text: dir == null ? '转头看了一圈' : '看了那个方向', N }; }
    if (d === 'legs') { if (s.open !== false) { if (!w.legMode()) throw new Refuse('支腿撑不开：' + w.legClear(w.r.x, w.r.z, w.r.yaw, true).join('，')); await w.legsTo(1); if (w.r.want > w.r.lift) w.mastBg(w.r.want); return { text: w.r.legMode === 'square' ? '支腿已撑开，前脚朝两侧，只能单手伸远' : '四条支腿已撑开' }; } await w.legsTo(0); return { text: '支腿已收起' }; }
    if (d === 'pick') { const a = this.arm(s.arm), m = this.item(s.item); if (m.inHand) throw new Refuse('它已经拿在手里或在筐里'); await w.pick(a, m.id); return this.sure(a, m.name); }
    if (d === 'pick2') { const ms = s.items.map(i => this.item(i)); await w.pickBoth(ms.map(m => m.id)); const a = await this.sure('right', ms[0].name), b = await this.sure('left', ms[1].name); return { text: '两只手同时夹。' + a.text + '。' + b.text, N: a.N || b.N, bad: a.bad || b.bad }; }
    if (d === 'lift2') { const m = this.item(s.item); await w.lift2(m.id); const a = await this.sure('right', m.name); if (w.duo()) a.text = '两只手一起端稳了' + m.name; return a; }
    if (d === 'check') { const a = this.arm(s.arm); return this.sure(a, '东西'); }
    if (d === 'place') { const a = this.arm(s.arm), on = String(s.on || ''); if (on !== 'floor' && (!FURN[on] || FURN[on].spare)) throw new Refuse('不能放在“' + on + '”'); const o = await w.place(a, on); if (!o) { const N = await w.look(w.r.yaw, 'mid'); return { text: '鞋碰到鞋架边，没放稳，掉在鞋架前的地上，要重新捡', N, bad: true }; } return { text: `${w.label(o)}放到了${w.whereName(on)}` }; }
    if (d === 'stash') { const a = this.arm(s.arm), n = w.hold[a] && w.label(w.hold[a]); await w.stash(a); return { text: n + '放进了收纳筐' }; }
    if (d === 'peek') { const v = await w.peek(), hid = w.tray.length - v.length; return { text: '看了筐里：' + this.tray(v) + (hid ? `。按放入记录还应有 ${hid} 件，现在看不见` : '') }; }
    if (d === 'take') { const a = this.arm(s.arm), m = this.item(s.item), o = await w.take(a, m.id); return o ? { text: `${SIDE[a]}从筐里拿出了${m.name}，夹爪开度和手掌摄像头都确认拿稳` } : { text: `${SIDE[a]}在筐里没夹住${m.name}，它可能挪了位置，要再看一眼筐`, bad: true }; }
    if (d === 'nudge') { const m = this.item(s.item), a = s.arm ? this.arm(s.arm) : w.hold.right && !w.one ? 'left' : 'right', ok = await w.nudge(a, m.id); return { text: ok ? `把${m.name}拨到了筐里宽敞的地方，要再看一眼筐` : `没拨动${m.name}，要再看一眼筐`, bad: !ok }; }
    if (d === 'dump') { const on = String(s.on || ''); if (on !== 'floor' && (!FURN[on] || FURN[on].spare)) throw new Refuse('不能倒在“' + on + '”'); const q = await w.dump(on); return { text: `把筐里 ${q.n} 件都倒在了${w.whereName(on)}`, N: q.N }; }
    if (d === 'pour') { await w.pour(this.arm(s.arm)); return { text: '水倒进水槽了，杯子空了' }; }
    if (d === 'ask') { const q = String(s.text || '').slice(0, 200); if (!q) throw new Refuse('没有写要问什么'); const a = this.h.ask ? await this.h.ask(q) : null; return { text: a ? '主人回答：' + a : '主人没有回答，自己决定', halt: true }; }
    if (d === 'charge') { await w.charge(+s.to || 80); return { text: `充到 ${w.battery().toFixed(0)}%` }; }
    throw new Refuse('没有这个动作：' + d);
  }
  brief(m) { const w = this.w, home = m.where === homeId(m) && m.state !== '有水'; return `${m.id} ${m.name}${m.state ? '（' + m.state + '）' : ''}：` + (m.inHand ? (m.inHand === 'tray' ? '在收纳筐里' : '在' + SIDE[m.inHand]) : `${w.whereName(m.where, m.x, m.z)} [${m.x.toFixed(1)},${m.z.toFixed(1)}]`) + (home ? '，已归位' : '') + (w.refuse(m) ? '，不能碰' : '') + (m.heavy ? '，太重提不动' : m.two ? '，要两只手一起端' : ''); }
  /* 执行一串动作，遇到意外就停 */
  async run(steps, max = 14) {
    const out = [], w = this.w; steps = (Array.isArray(steps) ? steps : []).slice(0, max); let stop = null;
    for (const s of steps) {
      if (this.orders.length) { stop = '主人有新指示'; break; }
      this.acts++; let line, bad = false, ev = { step: s };
      this.h.before && await this.h.before(s);
      try { const r = await this.step(s); line = r.text; bad = !!r.bad; ev.halt = !!r.halt; ev.info = r.info;
        if (r.N) { if (r.N.found.length) line += '。看到：' + r.N.found.map(m => this.brief(m)).join('；'); if (r.N.gone.length) line += '。原处不见了：' + r.N.gone.map(m => m.name).join('、'); if (r.N.dropped && r.N.dropped.length) { line += '。路上从' + r.N.dropped.map(a => SIDE[a]).join('、') + '滑掉了东西，掉在前面地上，停在半路'; bad = true; } } }
      catch (e) { if (!(e instanceof Refuse)) throw e; line = '做不到：' + e.message; bad = true; ev.refused = e.message; }
      ev.text = line; ev.bad = bad; ev.t = w.t; out.push(ev); this.log.push(ev); this.h.after && this.h.after(ev);
      if (ev.halt) { stop = '问过主人了'; break; }
      if (bad) { stop = '有意外，后面的动作没有做'; break; }
      if (w.battery() < 12 && !this.lowTold && s.do !== 'charge') { this.lowTold = true; stop = '电量低于 12%'; break; } if (w.battery() > 20) this.lowTold = false;
      if (w.wh <= 0) { stop = '没电了'; break; }
    }
    return { out, stop, left: steps.length - out.length };
  }

  /* ---------- 给 AI 的话 ---------- */
  rules() {
    return `你负责一台家用整理机器人的判断，房子约 100 平方米（模拟）。目标：把散落的东西都放回各自的家。
路线、站位、用哪只手、怎么夹、手臂怎么走、放进筐的哪个位置、夹没夹住、第一次重试，都由机器人上的程序计算，你不用管。你说话时机器人不会停，它会继续做已经安排好的事。
你只决定程序算不出来的事：先整理哪个房间；哪些东西应该一起拿或分开拿；哪些先别动；主人说的话是什么意思；程序做不到的怎么办。

【房间】${Object.entries(SPOTN).map(([k, n]) => k + '=' + n).join('；')}。机器人从客厅出发。
【家具 id】${Object.entries(FURN).filter(([, f]) => !f.spare).map(([k, f]) => `${k}=${f.name}(${ROOMS[f.room].name})`).join('；')}
【每类东西的家】
${Object.values(KINDS).map(k => `${k.name} → ${k.sorts ? Object.values(k.sorts).map(v => v[0] + ' ' + v[1]).join('，') : k.home}（${k.rule}）`).join('\n')}
【机器人】${this.w.one ? '一只手' : '两只手，各拿一件'}，每只手最多 ${SPEC.load} kg，鞋可以到 1 kg${this.w.one ? '' : `，两只手一起最多 ${SPEC.loadTwo} kg，再重要人来拿`}。${this.w.tray ? `车后收纳筐里面 ${TRAY.size}，一趟最多 ${TRAY.count} 件小东西、共 ${TRAY.load} kg，脏的和干净的不混装。要取筐里的东西，先整筐倒在平地上再捡。` : ''}有水的杯子勾着把手拿，会先倒水。${SPEC.bookEdge ? '书平放在桌子、台面上时，程序会用一只手把它拖到桌边再夹；在地上、床上、沙发上，或者超过 0.45 kg 的，要两只手端，而且手臂只能收短，够不到就留给主人。' : '书平放时一只手夹不起来，要两只手端，不能同时拿别的。'}乱堆的衣服现在叠不了，只按种类放进衣服筐，不叠；主人问起就照实说只是分了类，没有叠。
【只能拿】上面“每类东西的家”里列出的东西，而且要认得出来。
【不碰】刀剪、药、电池、磁铁、清洁剂等化学品、烫的东西和热饮、电线、放在人或宠物身上或身边的东西、认不出的东西。程序会拦住，看到就告诉主人放在哪里，请主人自己收。机器人没有测温的传感器，所以有水的杯子也不碰；只有主人明确说过是凉的，才把杯子 id 写进 cold。

【怎样回答】只输出一个 JSON 对象，不需要的字段不写：
{"think":"一两句中文，说明判断","goal":"当前目标，12 字以内",
"rooms":["还没看的房间，按想去的先后"],
"groups":[["o1","o2"],["o5"]],
"hand":{"o5":"left"},"skip":["o9"],"put":{"o3":"coffee"},"cold":["o4"],"go":"站位 id 或 dock","charge":80,"ask":"问主人的一句话","stop":true}
groups：先做完前一组再做后一组。没写进 groups 的，程序按最省时间的路线自己排，所以只在有理由时才分组：每分一组大约多走半分钟到一分钟。hand 只在有理由时指定。skip 是留在原处的。put 只在主人要求放到别处时用，也可以写 "floor"。go 是主人让它去某处时用。ask 只在真的拿不准、答案会改变你怎么做时用；太重的东西留在原处就行，不用问。stop 只在主人要求停下时用。cold 只在主人说过那杯是凉的时用，平时不写。`;
  }
  state() {
    const w = this.w, r = w.r, hand = s => { const b = w.belief[s], o = b !== 'empty' && w.mem.get(b.replace('✓', '')); return b === 'empty' ? '空' : (o ? `${o.id} ${o.name}${o.state ? '（' + o.state + '）' : ''}` : '？') + (b.endsWith('✓') ? '，已确认' : '，还没确认夹住'); };
    const ms = [...w.mem.values()].filter(m => !m.inHand), isHome = m => this.brief(m).includes('已归位'), ago = m => { const a = (w.t - m.seen) / 60; return a < 1 ? '刚看到' : a.toFixed(0) + ' 分前看到'; };
    return `【为什么问你】${this.why || '开始'}\n【现在】时间 ${min(w.t)}，电量 ${w.battery().toFixed(0)}%（待机每小时约用 19%），在${ROOMS[roomOf(r.x, r.z)].name} [${r.x.toFixed(1)},${r.z.toFixed(1)}]，支腿${r.legs > .5 ? '撑开' : '收起'}
右手：${hand('right')}；左手：${hand('left')}${w.tray ? '\n收纳筐：' + (w.tray.length ? '按放入顺序 ' + w.tray.map(o => o.id + ' ' + w.label(o)).join(' → ') + (w.peek_ ? `；刚看过：${this.tray(w.peek_)}` : '；上次看过以后动过，现在里面怎么摆的不知道') : '空') : ''}
【还没归位，摄像头见过的】\n${ms.filter(m => !isHome(m) && !w.refuse(m)).map(m => this.brief(m) + '，' + ago(m)).join('\n') || '无'}
【已归位】${ms.filter(isHome).map(m => m.name).join('、') || '无'}
【不碰、已经告诉主人的】${this.told && this.told.size ? [...this.told].map(([id, t]) => id + ' ' + t).join('；') : '无'}
${this.odd && this.odd.size ? '【程序做不到的】' + [...this.odd.values()].join('；') + '\n' : ''}【还没去看的房间】${Object.keys(SPOTS).filter(k => !this.seenRooms || !this.seenRooms.has(k)).join('、') || '无'}\n【已经看过的比例】${Object.entries(w.coverage()).map(([k, v]) => k + v + '%').join('，')}
【还没看到的地方】${w.unseen().slice(0, 8).map(u => `${ROOMS[u.id] ? ROOMS[u.id].name + '地面' : w.whereName(u.id)}[${u.x.toFixed(1)},${u.z.toFixed(1)}]`).join('、') || '都看过了'}
【最近的经过】\n${this.log.slice(-10).map(e => `- ${JSON.stringify({ ...e.step, why: undefined })} → ${e.text}`).join('\n') || '刚开始'}`;
  }
  prompt(extra = '') { const o = this.orders.splice(0); if (o.length) (this.said ||= []).push(...o); return this.rules() + '\n\n' + this.state() + (this.said ? '\n【主人说过的话，按时间顺序，后面的优先】\n' + this.said.map(t => '- ' + t).join('\n') : '') + extra + '\n\n现在给出你的判断。'; }

  /* ---------- 程序：路线、站位、左右手、装筐、重试都在这里算。AI 和固定规则用的是同一份 ---------- */
  static D(w, c) { const S = World.dist ||= new Map(), k = (w.tray ? 't' : 'n') + c.i + '_' + c.j; let v = S.get(k); if (!v) { if (S.size > 90) S.clear(); const G = w.field({ x: c.x, z: c.z }, true); S.set(k, v = Float32Array.from(G.D)); } return v; }
  cell(x, z) { const w = this.w, G = this.G ||= (g => ({ nx: g.nx, nz: g.nz, X: g.X, Z: g.Z, I: g.I, J: g.J, id: g.id }))(w.field(w.r, true)), C = this.cells ||= new Map(), k = x.toFixed(2) + ',' + z.toFixed(2); let b = C.get(k); if (b) return b; b = null; for (let j = G.J(z - 1.3); j <= G.J(z + 1.3); j++) for (let i = G.I(x - 1.3); i <= G.I(x + 1.3); i++) { const X = G.X(i), Z = G.Z(j), d = Math.hypot(X - x, Z - z) + (roomOf(X, Z) !== roomOf(x, z) ? .5 : 0); if ((!b || d < b.d) && w.free(X, Z)) b = { i, j, x: X, z: Z, d, n: G.id(i, j) }; } C.set(k, b); return b; }
  dist(a, b) { return a === b || a.n === b.n ? 0 : Math.min(60, Runner.D(this.w, b)[a.n]); }
  homeOf(o) { return this.put?.[o.id] || homeId(o); }
  isHome(m) { const p = this.put?.[m.id]; return p ? m.where === p : this.brief(m).includes('已归位'); }
  /* 往前推演整条路线（束搜索），返回总时间最短的那条的第一步 */
  route(items, looks) {
    const w = this.w, H = w.duo() ? 1 : w.sides.length, fc = f => { const q = f.inner || f.rect; return [(q[0] + q[1]) / 2, (q[2] + q[3]) / 2]; }, V = w.top() * .8, hc = {}, up = y => !SPEC.lift ? 0 : SPEC.noLegs ? Math.max(0, y - .3) * (1 / SPEC.mast + 1 / Math.min(SPEC.mast, SPEC.mastDown)) : y < .3 || !SPEC.feetRule ? 0 : 2 * SPEC.legs + Math.max(0, y - .1) * (1 / SPEC.mast + 1 / Math.min(SPEC.mast, SPEC.mastDown));
    const A = items.map(m => ({ m, id: m.id, kind: m.kind, sort: m.sort, at: this.cell(m.x, m.z), full: m.state === '有水', hi: up(m.y), pick: 7 + SPEC.close + Math.max(up(m.y), m.where === 'sofa' ? 8 : 0) })), carr = ['right', 'left'].filter(s => w.hold[s] && !(s === 'left' && w.duo())).map(s => ({ o: w.hold[s], tray: false })).concat((w.tray || []).map(o => ({ o, tray: true }))); for (const { o } of carr) A.push({ id: o.id, kind: o.kind, sort: o.sort, full: o.full }); for (const a of A) { a.two = a.m ? !!(a.m.two || this.twos?.has(a.id)) : w.duo() && w.hold.right.id === a.id; if (a.pick && a.kind === 'book' && !a.two) a.pick += 14; /* 拖到桌边再夹 */ if (a.two && a.pick) a.pick += 8; }
    const room2 = q => q.hand.length < H && !q.hand.some(k => A[k].two);
    for (const a of A) { const h = this.homeOf(a); a.h = h; a.to = hc[h] ||= h === 'floor' ? this.cell(w.r.x, w.r.z) : this.cell(...fc(FURN[h])); a.hh = h === 'floor' ? 0 : up(FURN[h].top); a.v = VOL[a.kind]; a.d = !!DIRTY[a.kind]; a.mass = (KINDS[a.kind].mass[0] + KINDS[a.kind].mass[1]) / 2; }
    const sink = this.cell(SINK.x, SINK.z), L = looks.map(l => ({ ...l, at: this.cell(l.x, l.z) })), n = items.length, st = { at: this.cell(w.r.x, w.r.z), it: (1 << n) - 1, lk: (1 << L.length) - 1, hand: [], tray: [], t: 0, c: 0, first: null }; carr.forEach((c, i) => (c.tray ? st.tray : st.hand).push(n + i));
    let B = [st], best = null; const add = (S, q, t, first, extra = 0) => { S.push({ ...q, t, c: q.c + (t - q.p) + extra, first: q.first || first }); };
    for (let depth = 0; depth < 60 && B.length; depth++) { const S = [];
      for (const q0 of B) { if (!q0.it && !q0.lk && !q0.hand.length && !q0.tray.length) { if (!best || q0.c < best.c) best = q0; continue; } const q = { ...q0, p: q0.t };
        if (room2(q)) for (let i = 0; i < n; i++) if (q.it >> i & 1 && !(A[i].two && (q.hand.length || H < 2 && !w.duo()))) { const a = A[i], t = q.t + this.dist(q.at, a.at) / V + a.pick, nx = { ...q, at: a.at, it: q.it & ~(1 << i) }; add(S, { ...nx, hand: [...q.hand, i] }, t, { do: 'fetch', m: a.m, stash: false });
          if (w.tray && !a.full && !NOFIT[a.kind] && !a.m.tipped && !this.full && q.tray.length < TRAY.count && q.tray.every(k => A[k].d === a.d) && q.tray.reduce((x, k) => x + A[k].v, a.v) <= TRAY.litres && q.tray.reduce((x, k) => x + A[k].mass, a.mass) < TRAY.load) add(S, { ...nx, tray: [...q.tray, i], tip: 0 }, t + (a.hi || !SPEC.feetRule ? 3 : 15), { do: 'fetch', m: a.m, stash: true }); }
        for (const k of q.hand) { const a = A[k], via = a.full ? this.dist(q.at, sink) / V + 13 + this.dist(sink, a.to) / V : this.dist(q.at, a.to) / V; add(S, { ...q, at: a.to, hand: q.hand.filter(z => z !== k) }, q.t + via + 5 + (q.at === a.to ? 0 : a.hh), { do: 'deliver', id: a.id }); }
        if (TRAY.tipOnly) { /* K4 的筐：不伸手进去拿。都去同一个桶就整筐倒进去；否则先倒在平地上，再一件件捡 */
          if (q.tray.length && !q.hand.length) { const k = q.tray.at(-1), a = A[k], go = q.t + this.dist(q.at, a.to) / V; if (a.h !== 'floor' && FURN[a.h].bin && q.tray.every(z => A[z].h === a.h)) add(S, { ...q, at: a.to, tray: [], tip: 0 }, go + 34, { do: 'deliver', id: a.id }); else add(S, { ...q, at: a.to, tray: q.tray.slice(0, -1), tip: 1 }, go + (q.tip ? 0 : 34) + 15 + (q.at === a.to ? 0 : a.hh), { do: 'deliver', id: a.id }); }
        } else if (room2(q)) q.tray.slice(-1).forEach(k => { const a = A[k]; add(S, { ...q, at: a.to, tray: q.tray.filter(z => z !== k) }, q.t + this.dist(q.at, a.to) / V + 16 + (q.at === a.to ? 0 : a.hh || (SPEC.feetRule ? 12 : 0)), { do: 'deliver', id: a.id }); });
        for (let i = 0; i < L.length; i++) if (q.lk >> i & 1) { const l = L[i]; add(S, { ...q, at: l.at, lk: q.lk & ~(1 << i) }, q.t + this.dist(q.at, l.at) / V + l.sec, { do: 'look', l }, (q.t + this.dist(q.at, l.at) / V) * .12); if (L.length > 1 && l.order) break; }
      }
      if (!S.length) break; S.sort((a, b) => a.c - b.c); const seen = new Set(); B = []; for (const q of S) { const k = q.at.n + '|' + q.it + '|' + q.lk + '|' + q.hand.slice().sort() + '|' + q.tray + (q.tip ? 't' : ''); if (seen.has(k)) continue; seen.add(k); B.push(q); if (B.length >= (root.BEAM || 36)) break; }
    }
    return best && best.first;
  }
  hid(s, p) { Object.defineProperty(s, 'p', { value: p, enumerable: false }); return s; }
  async go(s) { const r = (await this.run([s])).out[0] || { bad: true, refused: '', skipped: true }; if (/滑掉/.test(r.text || '')) await this.run([{ do: 'look', at: 'around', height: 'mid' }]); return r; }
  /* 走到够得着 to 的地方。先看原地行不行，再找不撑脚的站位，最后才撑脚。挑两只手里省时间的那只 */
  async near(to, sides, name) {
    const w = this.w, T = { ...this.target(to).T }, m0 = Math.max(0, ...sides.map(s => w.hold[s] && !w.duo() ? w.hold[s].mass : 0)); if (m0 > .5) T.load = m0; const here = sides.find(s => { if (w.busy()) return false; const g = w.reach(s, { ...T, load: Math.max(.5, m0) }); return !g.why && !w.verify(s, g, T) && !(T.also && T.also({ x: w.r.x, z: w.r.z, yaw: w.r.yaw, waist: w.r.waist, legs: w.r.legs > .9 ? w.r.legMode : null }, s, g)); }); w.aim = { id: to, x: T.x, z: T.z }; if (here && w.r.legs < .01 === !(w.r.legs > .9)) return { side: here };
    const pick = legs => { let bad = null, best = null; for (const c of this.spread(T.all)) for (const s of sides) { const p = w.stand({ ...T, ...c }, legs, [s]); if (!p) continue; if (!p.ok) bad ||= { s, p }; else if (!best || p.s < best.p.s) best = { s, p, aim: { id: to, x: c.x ?? T.x, z: c.z ?? T.z } }; } if (best) w.aim = best.aim; return best || bad; }; let q = pick(false); if (q && q.p.ok) { const r = await this.go(this.hid({ do: 'go_to', to }, q.p)); return { ...r, side: q.s }; }
    const why = q ? q.p.why : '附近没有能站的位置'; q = pick(true); if (!q || !q.p.ok) { this.fault(q ? q.p.why : '附近没有能撑开四条支腿的位置', name); return { bad: true, refused: q ? q.p.why : why }; }
    const r = await this.go(this.hid({ do: 'go_to', to, for_legs: true }, q.p)); if (r.bad) return r; const l = await this.go({ do: 'legs', open: true }); return { ...l, side: q.s };
  }
  /* 台面上有很多空位：最近的那个可能隔着墙，所以挑几个分散的都试 */
  spread(all) { if (!all || !all.length) return [{}]; const n = Math.max(1, all.length / 8); return Array.from({ length: Math.min(8, all.length) }, (_, i) => { const { x, z } = all[Math.floor(i * n)]; return { x, z }; }); }
  give(m, why) { this.giveUp.add(m.id); (this.odd ||= new Map()).set(m.id, `${m.id} ${m.name || KINDS[m.kind].name}：${why}`); this.want('有东西程序做不到'); }
  async fetch(m, stash) {
    const w = this.w, n = this.tries[m.id] = (this.tries[m.id] || 0) + 1; if (n > 6) return this.give(m, '试了 6 次还没收好'); if (m.kind === 'book' && m.two && w.one) return this.give(m, '平放的书一只手夹不起来，要两只手'); if (m.two || this.twos?.has(m.id)) { (this.twos ||= new Set()).add(m.id); return this.fetchTwo(m); } let free = w.sides.filter(s => !w.hold[s]); const h = this.hand?.[m.id]; if (h && free.includes(h)) free = [h];
    const r = await this.near(m.id, free, w.whereName(m.where)); if (r.bad) { const q = w.mem.get(m.id); if (q && q.kind === 'book' && !q.two && r.refused) { q.stuck = q.two = true; if (w.one) return this.give(q, r.refused); return this.fetchTwo(q); } /* 够不到桌边，改两只手 */ if (r.refused && q) this.give(m, r.refused); return; }
    if (w.r.legs > .9 && free.length === 2 && !m.big && m.kind !== 'book') for (const q of this.todo()) { if (q.id === m.id || q.two || q.big || q.kind === 'book' || m.where === 'under' || Math.hypot(q.x - m.x, q.z - m.z) > 1.2) continue; const ids = [[m.id, q.id], [q.id, m.id]].find(v => w.planBoth(v)); if (ids) { await this.go({ do: 'pick2', items: ids }); return; } }
    for (let i = 0; i < 3; i++) { const q = w.mem.get(m.id); if (!q || q.inHand || q.heavy) break; if (i && w.reach(r.side, w.tOf(q, .4)).why) break; const p = await this.go({ do: 'pick', arm: r.side, item: m.id }); if (p.refused) { if (/两只手一起拿/.test(p.refused)) (this.twos ||= new Set()).add(m.id); if (/抗倾倒/.test(p.refused) && (w.hold.right || w.hold.left)) { (this.alone ||= new Set()).add(m.id); this.tries[m.id]--; return; } if (/抗倾倒|够不|伸/.test(p.refused)) { this.fault(p.refused, w.whereName(m.where)); if (n > 2) this.give(m, p.refused); } return; } if (w.hold[r.side] || p.skipped) break; }
    if (!w.hold[r.side]) { if (!w.mem.has(m.id)) await this.go({ do: 'look', at: 'around', height: 'mid' }); return; }
    if (stash && w.hold[r.side].id === m.id && !w.hold[r.side].full) { const p = await this.go({ do: 'stash', arm: r.side }); if (/筐满了|超重/.test(p.refused || '')) this.full = true; }
  }
  /* 单手太重的，换两只手一起端：重新找一个两只手都够得到、撑得开支腿的位置 */
  async standTwo(to) { const w = this.w, { T } = this.target(to), b = w.duo() ? w.hold.right : w.mem.get(to), P = { ...T, load: .55, press: !!b && b.kind === 'book', of: SPEC.noLegs && b ? b.kind : undefined }; let p = null; for (const c of this.spread(P.all)) { for (const legs of SPEC.noLegs ? [true] : ['corner', true]) { const v = w.stand({ ...P, ...c }, legs, w.sides, true); if (v && v.ok ? !p || !p.ok || v.s < p.s : !p) p = v; if (v && v.ok) break; } } if (!p || !p.ok) return { bad: true, refused: '两只手一起端：' + (p ? p.why : '附近撑不开四条支腿') }; let r = await this.go(this.hid({ do: 'go_to', to, for_legs: true }, p)); if (!r.bad) r = await this.go({ do: 'legs', open: true }); return r; }
  async fetchTwo(m) {
    const w = this.w; if (w.hold.right || w.hold.left) { (this.alone ||= new Set()).add(m.id); this.tries[m.id]--; return; }
    const r = await this.standTwo(m.id); if (r.bad) { if (r.refused && w.mem.has(m.id)) { this.fault(r.refused, w.whereName(m.where)); this.give(m, r.refused); } return; }
    const p = await this.go({ do: 'lift2', item: m.id }); if (p.refused) { this.fault(p.refused, w.whereName(m.where)); if (this.tries[m.id] > 2) this.give(m, p.refused); return; } if (!w.duo() && !w.mem.has(m.id)) await this.go({ do: 'look', at: 'around', height: 'mid' });
  }
  /* 从筐里取一件：最后放进去的直接伸手拿（17/20）；压在下面的，或两次没拿到，就把整筐倒在旁边地上再捡（46/50） */
  async unload(o, s) {
    const w = this.w; let hop = 0;
    if (!TRAY.tipOnly && (w.tray.at(-1) === o || w.hold.right || w.hold.left)) for (let i = 0; i < (w.hold.right || w.hold.left ? 4 : 2) && w.held(o) === 'tray'; i++) {
      const p = await this.go({ do: 'peek' }); if (p.bad) { if (hop++ || !/撑不开/.test(p.refused || '')) return; const q = w.legSpot(); if (!q) return; let g = await this.go(this.hid({ do: 'go_to', to: [q.x, q.z] }, q)); if (!g.bad) g = await this.go({ do: 'legs', open: true }); if (g.bad) return; i--; continue; }
      if (!(w.peek_ || []).some(q => q.id === o.id)) break; await this.go({ do: 'take', arm: s, item: o.id }); }
    if (w.held(o) !== 'tray' || w.hold.right || w.hold.left) return;
    const q = w.legSpot(true); if (!q) return; let g = await this.go(this.hid({ do: 'go_to', to: [q.x, q.z] }, q)); if (!g.bad) g = await this.go({ do: 'legs', open: true }); if (!g.bad) g = await this.go({ do: 'dump', on: 'floor' }); if (g.refused) this.fault(g.refused, '倒筐'); else if (!g.bad) this.full = false;
  }
  async deliver(o) {
    const w = this.w, home = this.homeOf(o), nm = home === 'floor' ? '地上' : FURN[home].name; let s0 = w.held(o); if (!s0) return true;
    if (o.full && home !== 'floor') { const r = w.duo() ? await this.standTwo('sink') : await this.near('sink', [s0], '水槽'); if (r.bad) { if (w.duo() && r.refused) this.fault(r.refused, '水槽'); return false; } if (w.held(o) !== s0) return true; const p = await this.go({ do: 'pour', arm: s0 }); if (p.bad) { this.fault(p.refused || '', '水槽'); return false; } }
    if (s0 === 'tray' && home !== 'floor' && FURN[home].bin && !w.hold.right && !w.hold.left && w.tray.length > (TRAY.tipOnly ? 0 : 1) && w.trayMass() + TRAY.own <= (w.one ? SPEC.load : TRAY.dump) && w.tray.every(q => this.homeOf(q) === home)) { const p = w.stand(this.target(home).T, 'corner'); if (p && p.ok) { let q = await this.go(this.hid({ do: 'go_to', to: home, for_legs: 'corner' }, p)); if (!q.bad) q = await this.go({ do: 'legs', open: true }); if (!q.bad) { q = await this.go({ do: 'dump', on: home }); if (!q.bad) { this.full = false; return true; } } } }
    const free = () => w.sides.filter(s => !w.hold[s]); let s = s0;
    if (home !== 'floor') { const c = s0 === 'tray' ? free() : [s0]; if (!c.length) return false; const r = w.duo() ? await this.standTwo(home) : await this.near(home, c, nm); if (r.bad) { if (w.duo() && r.refused) this.fault(r.refused, nm); return !w.held(o); } s = r.side || s0; }
    if (w.held(o) === 'tray') { s = free().includes(s) ? s : free()[0]; if (!s) return false; await this.unload(o, s); s = w.held(o); if (s === 'tray') return false; } if (!w.held(o)) return true; s = w.held(o);
    let p = await this.go({ do: 'place', arm: s, on: home }); if (p.refused && w.held(o) === s && home !== 'floor' && !w.duo()) { for (const legs of [false, true]) { const T = this.target(home).T, q = w.stand(T, legs, [s]); if (!q || !q.ok) continue; w.aim = { id: home, x: T.x, z: T.z }; let g = await this.go(this.hid({ do: 'go_to', to: home, for_legs: legs }, q)); if (!g.bad && legs) g = await this.go({ do: 'legs', open: true }); if (g.bad) break; p = await this.go({ do: 'place', arm: s, on: home }); if (!p.refused) break; } }
    if (p.bad) { this.fault(p.refused || p.text || '', nm); return false; } if (!w.tray || !w.tray.length) this.full = false; return true;
  }
  /* 看到不能碰的东西：不动它，告诉主人一次 */
  tell() { const w = this.w; this.told ||= new Map(); for (const m of w.mem.values()) { const no = w.refuse(m); if (!no || m.inHand || this.told.has(m.id)) continue; const o = w.objs.find(q => q.id === m.id); if (o) o.told = true; const t = `${m.name}，在${w.whereName(m.where, m.x, m.z)}：${no}`; this.told.set(m.id, t); this.h.tell && this.h.tell(t); } }
  todo() { if (this.w.one) for (const m of this.w.mem.values()) if (m.kind === 'book' && m.two && !m.inHand && !this.giveUp.has(m.id) && !this.isHome(m)) this.give(m, '平放的书一只手夹不起来，要两只手'); return [...this.w.mem.values()].filter(m => !m.inHand && !m.heavy && !this.w.refuse(m) && !this.giveUp.has(m.id) && !this.isHome(m) && !(this.alone && this.alone.has(m.id) && (this.w.hold.right || this.w.hold.left))); }

  /* ---------- 问 Claude：机器人不停下来等，回答时间照实算进总时间 ---------- */
  want(why) { if (this.ai) this.need = this.need || why; }
  start() {
    if (this.calls >= this.lim) return false; this.why = this.need; this.need = null; this.calls++; this.h.asking && this.h.asking(); const w = this.w, P = this.pend = { t0: w.t, first: !!this.h.consent && !this.granted }, at = Date.now(); this.asked = new Set(w.mem.keys());
    P.pr = Promise.resolve().then(() => this.askFn(this.prompt())).then(a => { P.sec = a && a._sec || (Date.now() - at) / 1000; P.a = a; this.granted = true; }, e => { P.err = e; }); return true;
  }
  async land() { const P = this.pend, w = this.w; await w.join(); this.h.waiting && this.h.waiting(true); await P.pr; this.h.waiting && this.h.waiting(false); this.pend = null; if (P.err) throw P.err; const left = P.t0 + P.sec - w.t; this.aiSec = (this.aiSec || 0) + P.sec; if (left > 0) await w.spend(left, 0, null, 'ai'); await this.apply(P.a || {}); }
  async apply(a) {
    this.h.plan && this.h.plan(a); const ids = v => (Array.isArray(v) ? v : []).map(String), ok = h => h === 'floor' || FURN[h] && !FURN[h].spare;
    if (a.rooms) this.rooms = ids(a.rooms).filter(k => SPOTS[k]); if (a.groups) this.groups = (Array.isArray(a.groups) ? a.groups : []).map(ids).filter(g => g.length); if (a.hand) this.hand = Object.fromEntries(Object.entries(a.hand).filter(([, h]) => h === 'left' || h === 'right'));
    if (a.skip) { for (const id of this.skipped || []) this.giveUp.delete(id); this.skipped = ids(a.skip); for (const id of this.skipped) this.giveUp.add(id); } if (a.put) { this.put = { ...this.put }; for (const [k, h] of Object.entries(a.put)) if (ok(h)) { this.put[k] = h; this.giveUp.delete(k); } }
    const w = this.w; if (a.cold && this.said) for (const id of ids(a.cold)) { const o = w.objs.find(q => q.id === id); if (!o || o.kind !== 'cup') continue; w.cold.add(id); o.told = false; this.told?.delete(id); }
    if (a.stop) { this.halted = true; return; } if (a.ask) { await this.go({ do: 'ask', text: a.ask }); this.need = '主人回答了'; this.must = true; } if (a.go && (SPOTS[a.go] || a.go === 'dock' || FURN[a.go])) await this.go({ do: 'go_to', to: a.go }); if (+a.charge > 0) { await this.go({ do: 'go_to', to: 'dock' }); await this.go({ do: 'charge', to: +a.charge }); }
  }
  async program() {
    const w = this.w; this.giveUp ||= new Set(); this.seenRooms ||= new Set(); this.swept ||= new Set(); this.halted = false; let stuck = 0, bad = 0;
    try { for (let guard = 0; guard < 500; guard++) {
      this.tell(); if (w.wh <= 0) return 'flat'; if (this.orders.length) { this.need = '主人有新指示'; this.must = true; }
      if (this.pend) { const P = this.pend; if (this.h.sync || P.first) { P.first && this.h.waiting && this.h.waiting(true); await P.pr; if (P.first) { P.first = false; P.sec = Math.min(P.sec || 0, 15); } } if (P.err || this.must || (P.a !== undefined && w.t >= P.t0 + P.sec)) { await this.land(); if (this.halted) return 'finish'; continue; } }
      if (this.ai && this.need && !this.pend) { if (!this.start()) return 'cap'; if (this.must) { this.must = false; await this.land(); if (this.halted) return 'finish'; } continue; }
      if (w.battery() < 14) { await this.go({ do: 'go_to', to: 'dock' }); await this.go({ do: 'charge', to: 60 }); continue; }
      let T = this.todo(); const G = (this.groups || []).find(g => T.some(m => g.includes(m.id))); if (G) T = T.filter(m => g_(G, m)); const items = T.slice(0, 16);
      const left = Object.keys(SPOTS).filter(k => !this.seenRooms.has(k)), named = (this.rooms || []).filter(k => left.includes(k)); let looks = (named.length ? named : left).map(k => ({ room: k, x: SPOTS[k][0], z: SPOTS[k][1], sec: HIGH[k] ? 22 : 7, order: named.length > 0 }));
      if (!left.length) looks = w.unseen().filter(u => !this.swept.has(u.id + u.x + u.z)).slice(0, 5).map(u => ({ u, sec: ROOMS[u.id] || u.id === 'under' ? 3 : 16, x: u.id === 'under' ? clamp(u.x, .5, 1.7) : u.x, z: u.id === 'under' ? 3.75 : u.z })); if (this.swept.size > 22) looks = [];
      const first = this.route(items, looks);
      if (!first) { if (this.pend) { await this.land(); if (this.halted) return 'finish'; continue; } if (this.need) continue; return 'finish'; }
      const t0 = w.t, a0 = this.acts;
      if (first.do === 'fetch') await this.fetch(first.m, first.stash); else if (first.do === 'deliver') { const o = w.objs.find(q => q.id === first.id); if (!await this.deliver(o) && w.held(o) && ++bad > 4) { bad = 0; this.give({ id: o.id, kind: o.kind, name: w.label(o) }, '送不到它的家，先放在客厅地上'); let s = w.held(o); if (s === 'tray') { s = w.sides.find(q => !w.hold[q]); if (s) await this.unload(o, s); s = w.held(o); } if (s && s !== 'tray') { await this.go({ do: 'go_to', to: 'living' }); if (w.duo()) await this.go({ do: 'legs', open: true }); if (w.held(o) === s) await this.go({ do: 'place', arm: s, on: 'floor' }); } } }
      else if (first.l.room) { const rm = first.l.room, k0 = new Set(w.mem.keys()), r = await this.go({ do: 'go_to', to: rm }); if (!r.bad) { const q = await this.go({ do: 'look', at: 'around', height: HIGH[rm] ? 'high' : 'mid' }); if (!q.skipped) this.seenRooms.add(rm); } else if ((this.tries['r' + rm] = (this.tries['r' + rm] || 0) + 1) > 4) this.seenRooms.add(rm); if ([...w.mem.keys()].some(k => !(this.asked || k0).has(k))) this.want('看完了' + SPOTN[rm] + '，有新发现'); }
      else { const u = first.l.u, key = u.id + u.x + u.z, un = u.id === 'under', high = !un && !ROOMS[u.id], p = un ? null : w.viewSpot(u, high ? 1 : SPEC.driveLift), n = this.tries['s' + key] = (this.tries['s' + key] || 0) + 1; if (n > 2 || !un && !p) { this.swept.add(key); continue; } const g = { do: 'go_to', to: [first.l.x, first.l.z] }, r = await this.go(p ? this.hid(g, p) : g); if (!r.bad) { const q = await this.go({ do: 'look', at: un ? [first.l.x, 2.5] : [u.x, u.z], height: un ? 'low' : high ? 'top' : 'mid' }); if (!q.skipped) this.swept.add(key); } }
      if (w.t === t0 && this.acts === a0 && ++stuck > 8) return 'stuck'; else if (w.t !== t0) stuck = 0;
    } return 'guard'; } finally { if (w.wh > 0) await w.join(); }
  }
  /* ask(prompt) 返回解析后的 JSON */
  async think(ask, cap) { this.ai = true; this.pend = null; this.must = false; this.askFn = ask; this.calls ||= 0; this.lim = this.calls + cap; this.need ||= this.calls ? '继续' : '开始，机器人先去看它所在的客厅'; return this.program(); }
  /* 固定规则的演示：不是 AI，没有任何判断，全部交给程序 */
  async rule() { this.ai = false; return this.program(); }
  result() { const w = this.w, s = w.score(); return { seed: w.seed, trayMiss: w.trayMiss || 0, nudges: w.nudges || 0, drops: w.drops, grabs: w.grabs, ...s, min: w.t / 60, dist: w.dist, wh: w.used, calls: this.calls || 0, acts: this.acts, misses: w.misses, rackMiss: w.rackMiss || 0, tips: w.tips || 0, spills: w.spills || 0, slides: w.slides || 0, push: w.push || [], footStops: w.footStops, edged: w.edged || 0, edgeBy: w.edgeBy, rolled: w.rolled || 0, hard: w.hard || 0, faults: this.faults, by: w.by, aiSec: this.aiSec || 0 }; }
}
root.TidyBrain = { Runner, SPOTS, SPOTN };
})(typeof window !== 'undefined' ? window : globalThis);
