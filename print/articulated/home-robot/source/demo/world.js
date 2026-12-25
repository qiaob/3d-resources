/* 房子、物品、机器人的规则：不画图，也不联网。单位：米、秒、千克。y 朝上，机器人的正前方是自身的 -z。 */
(function (root) {
const HOUSE = { x0: 0, x1: 11.6, z0: 0, z1: 8.6 }; /* 约 100 平方米 */
const ROOMS = {
  bedroom: { name: '卧室', rects: [[0, 4.2, 0, 5.0]] },
  bath:    { name: '卫生间', rects: [[4.2, 6.6, 0, 3.0]] },
  kitchen: { name: '厨房', rects: [[6.6, 11.6, 0, 3.8]] },
  living:  { name: '客厅', rects: [[0, 11.6, 5.0, 8.6], [4.2, 6.6, 3.0, 5.0], [6.6, 11.6, 3.8, 5.0]] },
};
const DOORS = [
  { name: '卧室门', a: 'bedroom', b: 'living', x: 4.2, z: 4.05, w: 0.9 },
  { name: '卫生间门', a: 'bath', b: 'living', x: 5.35, z: 3.0, w: 0.7, sill: 0.02 },
  { name: '厨房门洞', a: 'kitchen', b: 'living', x: 8.0, z: 3.8, w: 1.2 },
];
/* 墙 [x0,x1,z0,z1]，门的位置断开 */
const W = 0.05, WALLS = [
  [4.2 - W, 4.2 + W, 0, 3.6], [4.2 - W, 4.2 + W, 4.5, 5.0 + W], [0, 4.2, 5.0 - W, 5.0 + W],
  [6.6 - W, 6.6 + W, 0, 3.8 + W], [4.2, 5.0, 3.0 - W, 3.0 + W], [5.7, 6.6, 3.0 - W, 3.0 + W],
  [6.6, 7.4, 3.8 - W, 3.8 + W], [8.6, 11.6, 3.8 - W, 3.8 + W],
];
/* solid：贴地没有缝，支腿伸不进去。parts：挡视线、挡手臂的盒子 [x0,x1,y0,y1,z0,z1] */
const slab = (r, y, solid) => [[r[0], r[1], solid ? 0 : y - 0.04, y, r[2], r[3]]];
const F = (name, room, rect, top, solid, o = {}) => ({ name, room, rect, top, solid, parts: slab(rect, top, solid), ...o });
const FURN = {
  bed:    F('床', 'bedroom', [0, 2.0, 0.9, 2.7], 0.5, false, { parts: [[0, 2.0, 0.2, 0.5, 0.9, 2.7]] }),
  night:  F('床头柜（手机座）', 'bedroom', [0, 0.42, 2.8, 3.22], 0.5, true),
  tops:   F('上衣筐', 'bedroom', [2.4, 2.97, 0.05, 0.47], 0.5, true, { bin: true }),
  pants:  F('裤子筐', 'bedroom', [3.03, 3.6, 0.05, 0.47], 0.5, true, { bin: true }),
  desk:   F('书桌', 'bedroom', [0.5, 1.8, 4.4, 4.95], 0.74, false),
  basin:  F('洗手台', 'bath', [4.25, 4.72, 0.3, 1.3], 0.82, true),
  toilet: F('马桶', 'bath', [5.1, 5.5, 0.05, 0.7], 0.42, true, { spare: true }),
  shower: F('淋浴间', 'bath', [5.75, 6.55, 0.05, 0.95], 2.0, true, { spare: true, glass: true, parts: [] }),
  towels: F('毛巾架', 'bath', [6.3, 6.55, 1.3, 2.2], 1.1, false),
  basket: F('脏衣篮', 'bath', [4.28, 4.66, 2.3, 2.7], 0.5, true, { bin: true }),
  fridge: F('冰箱', 'kitchen', [10.95, 11.6, 0.05, 0.7], 1.7, true, { spare: true }),
  counter:F('厨房台面（带水槽）', 'kitchen', [8.2, 10.8, 0.05, 0.65], 0.85, true),
  bin:    F('垃圾桶', 'kitchen', [7.55, 7.85, 0.1, 0.4], 0.35, true, { bin: true }),
  high:   F('1.5 米高柜', 'kitchen', [11.2, 11.6, 1.2, 2.3], 1.5, true),
  table:  F('餐桌（果盘）', 'kitchen', [8.7, 10.0, 1.9, 2.7], 0.75, false),
  books:  F('书架', 'living', [9.2, 10.3, 3.86, 4.16], 0.9, true),
  sofa:   F('沙发', 'living', [10.7, 11.6, 5.4, 7.3], 0.42, true, { inner: [10.73, 11.35, 5.6, 7.1],
            parts: [[10.7, 11.6, 0, 0.42, 5.4, 7.3], [11.38, 11.6, 0.42, 0.8, 5.4, 7.3], [10.7, 11.6, 0.42, 0.58, 5.4, 5.57], [10.7, 11.6, 0.42, 0.58, 7.13, 7.3]] }),
  coffee: F('茶几', 'living', [9.3, 9.85, 5.9, 6.9], 0.4, false),
  toys:   F('玩具箱', 'living', [6.4, 7.0, 8.15, 8.52], 0.3, true, { bin: true }),
  rack:   F('鞋架', 'living', [0.05, 0.39, 6.1, 7.2], 0.4, true),
  door:   F('门口地垫', 'living', [0.1, 0.75, 7.55, 8.15], 0.01, false, { flat: true, parts: [] }),
  dock:   F('充电座', 'living', [2.2, 2.6, 5.06, 5.22], 0.12, true, { spare: true }),
};
const SINK = { x: 9.0, y: 0.95, z: 0.42 }, SINK2 = () => ({ ...SINK, load: .55 }), DOCK = { x: 2.4, z: 5.48, yaw: 0 };

/* 每一类物品只有一个固定的家 */
const K_ = (name, home, r, h, mass, rule, o = {}) => ({ name, home, r, h, mass, rule, ...o });
const KINDS = {
  cup:   K_('杯子', 'high', 0.045, 0.09, [0.12, 0.2], '空杯放上 1.5 米高柜；有水的不碰，你说过是凉的才先到水槽倒掉再放'),
  shoe:  K_('鞋', 'rack', 0.1, 0.1, [0.25, 0.42], '放上鞋架'),
  litter:K_('垃圾', 'bin', 0.045, 0.06, [0.01, 0.05], '扔进垃圾桶', { small: true }),
  shirt: K_('衣服', 'tops', 0.15, 0.06, [0.15, 0.3], '上衣进上衣筐，裤子进裤子筐。只分类，不叠', { sorts: { top: ['上衣', 'tops'], pants: ['裤子', 'pants'] } }),
  phone: K_('手机', 'night', 0.06, 0.015, [0.18, 0.23], '放回床头柜的手机座', { small: true }),
  book:  K_('书', 'books', 0.11, 0.03, [0.2, 0.45], '放上书架'),
  toy:   K_('玩具', 'toys', 0.07, 0.14, [0.08, 0.2], '放进玩具箱'),
  towel: K_('毛巾', 'towels', 0.1, 0.05, [0.1, 0.25], '挂上毛巾架，不用叠'),
  sock:  K_('脏袜子', 'basket', 0.06, 0.04, [0.02, 0.05], '扔进脏衣篮', { small: true }),
  paste: K_('牙膏', 'basin', 0.05, 0.04, [0.08, 0.18], '放上洗手台', { small: true }),
  fruit: K_('苹果', 'table', 0.04, 0.08, [0.15, 0.25], '放回餐桌果盘', { small: true }),
  box:   K_('纸箱', 'door', 0.1, 0.14, [0.2, 3.5], '放到门口地垫'),
};

/* 机器人不碰、只告诉主人的东西。不可枚举，所以不影响上面 14 件的随机摆放 */
const DROPS = []; /* 台阶、楼梯口 [x0,x1,z0,z1] */
const LEAVE = {
  knife:   ['剪刀', .07, .02, '刀剪'], medicine: ['药盒', .05, .03, '药'], battery: ['电池', .03, .015, '电池'], magnet: ['磁铁', .025, .01, '磁铁'],
  chemical:['清洁剂', .045, .2, '化学品'], hot: ['电熨斗', .1, .12, '可能很烫'], cord: ['充电线', .09, .015, '电线'], unknown: ['认不出的东西', .05, .06, '认不出是什么'],
};
for (const [k, [name, rr, h, no]] of Object.entries(LEAVE)) Object.defineProperty(KINDS, k, { value: { name, r: rr, h, mass: [.05, .4], small: rr < .06, no, rule: '不碰，告诉主人' }, enumerable: false });
const DRINK = '杯子里有水，机器人没有测温的传感器，分不出烫不烫';

/* 衣服按种类进不同的筐，别的东西每类一个家 */
const homeId = o => { const K = KINDS[o.kind]; return K.sorts ? K.sorts[o.sort || 'top'][1] : K.home; };

/* 机器人数据：来自 2026-12-25 保存的模型，下面先写 1798192195-95e0，再由 use() 换成 K4；摄像头和速度是假设 */
const SPEC = {
  shoulderLow: 0.245, lift: 1.096, shoulderSide: 0.099, shoulderFwd: 0.06,
  short: 0.545, long: 1.133, load: 0.5, loadFar: 0.5, loadHandle: 0.55, loadTwo: 1.0, loadBox: 1.0, swing: 0, close: 3, tipFactor: 1.5, total: 20.4, highOne: 0.8, soft: 0.04, softZone: 0.06, clearOf: 1.5, arm: 1.968,
  camLow: 0.475, fovH: 78, fovV: 50, range: 6, rangeSmall: 3.6,
  drive: 0.6, slow: 0.3, door: 0.3, people: 0.3, peopleHigh: 0.15, peopleAt: 1.5, stopAt: 0.5, balance: true, accel: 0.98, sill: 0.1, turn: 60, shot: 0.2, scan: 0.7, mast: 0.16, mastOut: 0.08, mastN: 187, driveLift: 0.16, driveLiftFlat: 0.16, feetRule: true, waistLift: 0.208, waistLiftTray: 0.272, stashLift: 0.336, radiusTray: 0.225, loadShort: 0.5, legs: 4, armMove: 3, armShort: 0.8, armFull: 0.5, armPeople: 0.25, armRule: true, frame: 0.8, sideRule: false,
  standby: 15, battery: 130, charge: 90, armPower: 30, radius: 0.2,
};
/* 可拆收纳筐，95e0：内部约 137 × 146 × 140 mm。书要斜着放，鞋放不进去 */
const TRAY = { litres: 2.8, count: 3, own: .25, load: .75, dump: 1, z: .141, size: '14 × 15 cm，深 14 cm' }, NOFIT = { shoe: '鞋长约 24 cm', box: '纸箱太大', book: '书要两只手端' };
/* 由 1798192195-95e0 的手臂长度换算；双手一栏沿用旧版更严的值。单手拿 0.8 kg 时，夹点离机身中心最远多少米（抗倾倒 1.5 倍以上，按计算）。方向从正前方起，每 45° 一个 */
const REACH = { feet: [1.193, 1.258, 1.232, 1.178, 1.073], none: [0.983, 1.24, 0.998, 1.16, 1.007], square: [1.193, 1.258, 0.998, 1.178, 1.073],
  bothFeet: [1.193, 1.258, 1.232, 1.178, 1.073], bothNone: [0, 0.713, 0, 0.92, 0.57], bothSquare: [0.599, 0.713, 0, 0.92, 0.57] };
const VOL = { cup: 0.6, shoe: 2, litter: 0.15, shirt: 2.2, phone: 0.1, book: 1.5, toy: 0.9, towel: 1, sock: 0.15, paste: 0.1, fruit: 0.3, box: 9 };
const DIRTY = { litter: 1, sock: 1, shoe: 1 };
/* 夹取和掉落的概率，只在这一张表里改。物理测试给出实测值后写进 MEASURED，例如 'cup|open': { fail: .04, n: 100 }。
   只收标明 1798192195-95e0、手指 0.75 N·m 的结果 */
/* 已知的薄弱环节，物理仿真 [成功, 次数]。鞋上架：K4 边合手指边抬高 25 mm、夹在离鞋跟 156 mm 处，5 次都成（以前 3/5）；只有 5 次，可以用环境变量 RACK=3 看差别。叠衣服用的是 95e0 的手：board 由人先摊平在折叠板上，heap 从乱堆开始 */
const WEAK = { rack: [5, 5], board: { '毛巾': [15, 20, 23], '小孩 T 恤': [11, 20, 24], '大人裤子': [11, 20, 56], '大人 T 恤': [7, 20], '长袖': [0, 9] }, heap: { '毛巾': [4, 20], '大人 T 恤': [0, 20], '小孩 T 恤': [1, 20], '大人裤子': [0, 14] } };
/* K4 一只手最多拿多重，按每边 8 / 14 / 25 牛，摩擦 0.45，40 次都没掉的最大重量。14 和 25 牛要的力矩（1.40、2.90 N·m）还没写进 K4 的手掌文件 */
const GRIP = { step: [8, 14, 25], block: [.8, 1.5, 2.5], cup: [.5, .8, 1.5], shoe: [.5, 1, 1.75], book: [.65, 1, 1.75], bottle: [.5, 1, 1.55], neck: [1.75, 3, null] };
if (typeof process !== 'undefined' && process.env && process.env.RACK) WEAK.rack[0] = +process.env.RACK;
const ODDS = { fail: { open: .15, edge: .25, corner: .4, partly: .4 }, slip: .03, nudge: .1, note: '假设，等物理测试' };
/* 物理仿真测得，手指 0.75 N·m，都先用手掌摄像头近看。[夹稳次数, 总次数, 平均多花的秒数, 用哪只手测的]
   一次试验里最多夹三次，并且包括拿起、转身、过门槛、急停和被撞，所以测过的东西路上不再另算滑掉 */
const RATES = {
  '95e0': { 'cup|open': [60, 60, .7], 'cupfull|open': [20, 20, 0, 'K3'], 'toy|open': [60, 60, 0], 'sock|open': [60, 60, .3], 'shoe|open': [59, 60, 2.7], 'phone|open': [60, 60, 0], 'towel|open': [59, 60, .3], 'book|open': [0, 60, 0],
    'phone|slide': [3, 40, 0] },
  /* 墙边、角落、筐：只用 K3 的手测过 */
  place: { 'cup|edge': [30, 30, 0], 'toy|edge': [29, 30, 0], 'sock|edge': [30, 30, 4.7], 'shoe|edge': [12, 30, 0], 'phone|edge': [15, 30, 0], 'cup|corner': [30, 30, 1.3], 'toy|corner': [29, 30, 0], 'sock|corner': [23, 30, 9.3], 'shoe|corner': [15, 30, 0], 'phone|corner': [0, 30, 0],
    'tray|top': [17, 20, 0], 'tray|under': [10, 24, 0], 'tray|tipped': [46, 50, 0], 'tray|over': [4, 60, 0] },
  K3: { 'cup|open': [60, 60, .3], 'cupfull|open': [20, 20, 0], 'toy|open': [60, 60, 0], 'sock|open': [60, 60, .3, '95e0'], 'shoe|open': [45, 60, 1], 'phone|open': [40, 40, 0], 'towel|open': [59, 60, .3, '95e0'], 'book|open': [0, 60, 0, '95e0'], 'phone|slide': [37, 40, 0] },
  /* K4 的手测过的写 K4；没测过的借以前那只手的，写明是哪只。满杯和衣服用 14 牛一档，平放的书由两只手臂从两头各压 25 牛。
     衣服一次试验里最多夹 3 回，43/60 是第一回就成；多夹的时间按平均 3 秒，是假设 */
  K4: { 'cup|open': [60, 60, .3, 'K3'], 'cupfull|open': [98, 100, 0, 'K4'], 'toy|open': [60, 60, 0, 'K3'], 'sock|open': [60, 60, .3, '95e0'], 'shoe|open': [360, 360, 0, 'K4'], 'phone|open': [60, 60, 0, 'K4'], 'shirt|open': [56, 60, 3, 'K4'], 'towel|open': [59, 60, .3, '95e0'], 'book|open': [0, 60, 0, '95e0'], 'book|two': [58, 60, 0, 'K4'], 'phone|slide': [56, 60, 0, 'K4'],
    'tray|top': [45, 60, 0, 'K4'], 'tray|tipped': [57, 60, 0, 'K4'], 'tray|over': [56, 60, 0, 'K4'] },
  /* 测过，但这套房子里没有，或程序不这样拿：只列在页面上 */
  extra: { '满杯，夹杯身': [51, 60], '满杯，外面湿滑': [31, 60], '玻璃杯': [59, 60], '碗': [46, 60], '遥控器': [60, 60], '空瓶': [60, 60], '卡片，直接夹': [36, 40] },
};
const MEASURED = {};
function load(name) { for (const k in MEASURED) delete MEASURED[k]; for (const [src, T] of [['K3', RATES.place], [name, RATES[name]]]) for (const [k, [ok, n, more, by]] of Object.entries(T)) MEASURED[k] = { fail: 1 - ok / n, ok, n, more: more || 0, by: by || src }; }
load('95e0');
/* 一杯水的重量：夹取测试里满杯连杯子 0.45 到 0.55 kg */
const WATER = .33, dry = o => { if (o.full) { o.full = false; o.mass = +(o.mass - WATER).toFixed(2); } };
const PLACE = { open: '周围空着', edge: '贴着边', corner: '卡在角落', partly: '被压住一部分' };
/* 筐里每件东西占多大：半径、高度（米）；roll 表示行走时会滚 */
const BIN = { w: .137, d: .146, h: .140 }, PACK = { cup: [.04, .09], litter: [.03, .05, 1], shirt: [.06, .09], phone: [.04, .015], book: [.05, .15], toy: [.045, .12], towel: [.058, .08], sock: [.035, .04], paste: [.032, .035, 1], fruit: [.038, .075, 1], shoe: [.05, .24], box: [.1, .14] };
const HINGE = [0.1195, 0.128], LEG = 0.23;

const hyp = Math.hypot, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const angN = a => Math.atan2(Math.sin(a), Math.cos(a));
const inRect = (r, x, z, m = 0) => x >= r[0] - m && x <= r[1] + m && z >= r[2] - m && z <= r[3] + m;
/* 到矩形的真实距离是否小于 m（转角处按圆角算） */
const near = (r, x, z, m) => { const a = Math.max(r[0] - x, 0, x - r[1]), b = Math.max(r[2] - z, 0, z - r[3]); return a * a + b * b < m * m || !a && !b; };
const roomOf = (x, z) => Object.keys(ROOMS).find(k => ROOMS[k].rects.some(r => inRect(r, x, z))) || 'living';
const FL = Object.entries(FURN), BLOCK = FL.flatMap(([k, f]) => f.parts.map(p => Object.assign(p.slice(), { who: f.name })))
  .concat(WALLS.map(w => Object.assign([w[0], w[1], 0, 2.4, w[2], w[3]], { who: '墙' })));
function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function segBox(a, b, B) { /* 线段是否穿过盒子 */
  let t0 = 0, t1 = 1;
  for (let i = 0; i < 3; i++) {
    const d = b[i] - a[i], lo = B[i * 2], hi = B[i * 2 + 1];
    if (Math.abs(d) < 1e-9) { if (a[i] <= lo || a[i] >= hi) return false; continue; }
    let u = (lo - a[i]) / d, v = (hi - a[i]) / d; if (u > v) [u, v] = [v, u];
    t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 >= t1) return false;
  }
  return true;
}
const hull = pts => {
  const P = [...new Map(pts.map(p => [p.join(), p])).values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const half = Q => { const r = []; for (const p of Q) { while (r.length > 1 && (r.at(-1)[0] - r.at(-2)[0]) * (p[1] - r.at(-2)[1]) - (r.at(-1)[1] - r.at(-2)[1]) * (p[0] - r.at(-2)[0]) <= 0) r.pop(); r.push(p); } return r.slice(0, -1); };
  return half(P).concat(half(P.slice().reverse()));
};
/* 抗倾倒系数 = 压住它的力矩 ÷ 掀翻它的力矩，取支撑多边形各边中最小的 */
function tipRatio(ms, poly) {
  let w = 99;
  poly.forEach((p, i) => {
    const q = poly[(i + 1) % poly.length], L = hyp(q[0] - p[0], q[1] - p[1]), nx = -(q[1] - p[1]) / L, nz = (q[0] - p[0]) / L;
    let good = 0, bad = 0; for (const [m, x, z] of ms) { const k = m * ((x - p[0]) * nx + (z - p[1]) * nz); k > 0 ? good += k : bad -= k; }
    if (bad) w = Math.min(w, good / bad);
  });
  return w;
}
/* 起步和收尾各占 15 %，中间匀速 */
const glide = u => { const r = .15, k = 1 / (1 - r); return u < r ? k * u * u / 2 / r : u > 1 - r ? 1 - k * (1 - u) * (1 - u) / 2 / r : k * (u - r / 2); };
const smooth = u => u * u * (3 - 2 * u), SIDE = { right: '右手', left: '左手' };
class Refuse extends Error {}

class World {
  constructor(o = {}) {
    this.seed = o.seed ?? 1; this.rand = rng(this.seed); this.fail = o.fail; this.slip = o.slip;
    this.wait = o.wait || (async (sec, cb) => cb && cb(1)); /* 页面换成会播放动画的版本 */
    this.tray = o.tray === false ? null : []; this.person = o.person ? {} : null; this.one = o.arms === 1; this.hazards = o.hazards ?? 2; this.allCold = !!o.allCold; this.live = !!o.live; this.sides = this.one ? ['right'] : ['right', 'left']; this.n = 0; this.objs = []; this.on = () => {}; this.resetRobot(o.charge ?? 60); if (!o.empty) this.scatter(null, o.count);
  }
  resetRobot(charge = 60) {
    this.r = { x: DOCK.x, z: DOCK.z, yaw: Math.PI, waist: 0, lift: 0, legs: 0, head: 0, tilt: -0.25, arm: { right: this.stow(), left: this.stow() } };
    this.hold = { right: null, left: null }; if (this.tray) this.tray = []; this.belief = { right: 'empty', left: 'empty' }; this.mem = new Map(); this.cold = new Set(); this.footAt = null; this.footStops = 0;
    this.t = 0; this.wh = SPEC.battery * charge / 100; this.used = 0; this.dist = 0; this.grabs = 0; this.misses = 0; this.drops = 0; this.by = {}; this.seenPts = this.coveragePoints(); this.lanes = { mast: [], right: [], left: [], head: [] };
  }
  stow() { return { x: 0, y: -0.12, z: -0.05 }; }
  carry() { return { x: 0, y: -0.02, z: -0.3 }; }
  battery() { return Math.max(0, this.wh / SPEC.battery * 100); }

  /* ---------- 随机弄乱 ---------- */
  scatter(plan, count = 14) {
    const noWall = !!plan; this.objs = []; const R = this.rand, rooms = Object.keys(ROOMS);
    if (!plan) {
      const ks = Object.keys(KINDS), cnt = {}; plan = [];
      while (plan.length < count) { const k = ks[Math.floor(R() * ks.length)]; cnt[k] = (cnt[k] || 0) + 1; if (cnt[k] > (k === 'phone' || k === 'box' || k === 'paste' ? 1 : count > 14 ? 4 : 3)) continue; plan.push({ kind: k, room: rooms[plan.length % 4] }); }
      /* 一件在床中间、一件在沙发最里侧，考验伸手 */
      for (const [p, s] of [[plan.find(p => p.room === 'bedroom' && p.kind !== 'box'), 'bed'], [plan.find(p => p.room === 'living' && p.kind !== 'box'), 'sofa']]) if (p) { p.place = s; p.deep = true; }
    }
    for (const p of plan) if (KINDS[p.kind]) this.add(p.kind, p);
    if (!noWall) { this.toWalls(); this.addLeave(); }
    this.start = this.objs.map(o => ({ id: o.id, room: roomOf(o.x, o.z) })); this.on('objs');
  }
  /* 每套房子另外放 2 件机器人不该碰的东西（数量是假设）。用单独的随机数 */
  addLeave() { const R = this.rand, q = this.rand = rng(this.seed * 6007 + 29), ks = Object.keys(LEAVE), i = Math.floor(q() * ks.length); for (let n = 0; n < this.hazards; n++) this.add(ks[(i + n * 3) % ks.length]); this.rand = R; }
  /* 不能碰的原因；能碰就返回空。只有主人说过是凉的，才会去拿有水的杯子 */
  refuse(x) { return KINDS[x.kind].no || (x.kind === 'cup' && (x.full ?? x.state === '有水') && !this.allCold && !this.cold.has(x.id) ? DRINK : ''); }
  /* 夹之前的最后一道检查：清单上的不碰；人就在旁边的，等人走开 */
  async mayTouch(...ids) { for (const id of ids) { const m = this.mem.get(id), no = this.refuse(m); if (no) throw new Refuse(`不能碰${m.name}：${no}`); const by = () => { const P = this.personAt(this.t - .2); return P && hyp(P.x - m.x, P.z - m.z) < .8; }; if (by()) await this.waitFor(() => !by()); } }
  /* 地上的东西每五件约有一件滚到墙边，其中四分之一卡进墙角（比例是假设）。用单独的随机数，别的东西位置不变 */
  toWalls() {
    const R = rng(this.seed * 7919 + 13), slide = (o, dx, dz, max) => { const r = KINDS[o.kind].r; for (let d = 0; d <= max; d += .02) { const x = o.x + dx * d, z = o.z + dz * d, X = x + dx * (r + .02), Z = z + dz * (r + .02); if (X < .005 || Z < .005 || X > HOUSE.x1 - .005 || Z > HOUSE.z1 - .005 || WALLS.some(q => inRect(q, X, Z)) || FL.some(([, f]) => f.solid && inRect(f.rect, X, Z))) return d ? { x, z, d } : null; if (FL.some(([, f]) => !f.solid && inRect(f.rect, x, z, r)) || DOORS.some(q => hyp(q.x - x, q.z - z) < .7) || this.objs.some(q => q !== o && q.y < .1 && hyp(q.x - x, q.z - z) < KINDS[q.kind].r + r + .03)) return null; } return null; };
    for (const o of this.objs) { const a = R(), b = R(); if (o.y > .01 || o.kind === 'box' || this.whereOf(o.x, o.y, o.z) !== 'floor' || a > .2) continue; const c = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([x, z]) => ({ q: slide(o, x, z, 3), x, z })).filter(v => v.q).sort((u, v) => u.q.d - v.q.d)[0]; if (!c) continue; const was = [o.x, o.z]; Object.assign(o, { x: c.q.x, z: c.q.z }); if (b < .25) { const e = [[c.z, c.x], [-c.z, -c.x]].map(([x, z]) => slide(o, x, z, 2.5)).filter(Boolean).sort((u, v) => u.d - v.d)[0]; if (e) Object.assign(o, { x: e.x, z: e.z }); } if (inRect(FURN.door.rect, o.x, o.z, .1)) [o.x, o.z] = was; }
  }
  add(kind, p = {}) {
    const R = this.rand, K = KINDS[kind], o = { id: 'o' + (++this.n), kind, no: this.objs.filter(q => q.kind === kind).length + 1,
      mass: +(K.mass[0] + (K.mass[1] - K.mass[0]) * (kind === 'box' ? (R() < 0.5 ? R() * 0.08 : 0.4 + R() * 0.6) : R())).toFixed(2),
      rot: R() * 6.28, hue: R(), how: p.how || 'spawn', full: kind === 'cup' && (p.full ?? R() < 0.6), folded: false }; if (K.sorts) o.sort = o.hue < .5 ? 'top' : 'pants'; if (o.full) o.mass = +(o.mass + WATER).toFixed(2);
    const spots = { bedroom: ['floor', 'floor', 'bed', 'desk', 'under'], bath: ['floor', 'floor', 'basin'], kitchen: ['floor', 'floor', 'counter', 'table'], living: ['floor', 'floor', 'floor', 'sofa', 'coffee'] };
    for (let i = 0; i < 500; i++) {
      const room = p.room || Object.keys(ROOMS)[Math.floor(R() * 4)]; let s = i < 150 && p.place || spots[room][Math.floor(R() * spots[room].length)], x, z, y = 0;
      if (kind === 'box' && s !== 'floor' || s === K.home && !(p.place === s)) { if (p.place) p = { ...p, place: null }; continue; }
      const m = K.r + 0.02, f = FURN[s];
      if (s === 'under') { x = 0.5 + R() * 1.3; z = 2.42 + R() * 0.15; }
      else if (f) { const q = f.inner || f.rect; x = q[0] + m + R() * (q[1] - q[0] - 2 * m); z = q[2] + m + R() * (q[3] - q[2] - 2 * m); y = f.top;
        if (p.deep && s === 'bed') { x = 0.75 + R() * 0.8; z = 1.72 + R() * 0.2; } if (p.deep && s === 'sofa') x = 11.35 - m - R() * 0.05;
        if (s === 'counter' && Math.abs(x - SINK.x) < 0.35) continue; }
      else { const q = ROOMS[room].rects[Math.floor(R() * ROOMS[room].rects.length)]; x = q[0] + 0.25 + R() * (q[1] - q[0] - 0.5); z = q[2] + 0.25 + R() * (q[3] - q[2] - 0.5);
        if (!this.free(x, z, m + 0.08) || inRect(FURN.door.rect, x, z, 0.1) || hyp(x - this.r.x, z - this.r.z) < 0.5 || DOORS.some(d => hyp(d.x - x, d.z - z) < 0.6)) continue; }
      if (this.objs.some(q => Math.abs(q.y - y) < 0.1 && hyp(q.x - x, q.z - z) < KINDS[q.kind].r + K.r + 0.03)) continue;
      Object.assign(o, { x, y, z }); this.objs.push(o); this.on('objs'); return o;
    }
    return null;
  }
  move(id, x, z) { /* 主人用手挪动 */
    const o = this.objs.find(q => q.id === id); if (!o || this.held(o)) return false;
    x = clamp(x, 0.08, HOUSE.x1 - 0.08); z = clamp(z, 0.08, HOUSE.z1 - 0.08); if (WALLS.some(w => inRect(w, x, z, 0.05))) return false;
    const f = FL.find(([, g]) => !g.glass && inRect(g.rect, x, z)); Object.assign(o, { x, z, y: f ? f[1].top - (f[1].bin ? 0.03 : 0) : 0, how: 'user' }); return true;
  }
  held(o) { return this.hold.right === o ? 'right' : this.hold.left === o ? 'left' : this.tray && this.tray.includes(o) ? 'tray' : null; }
  whereOf(x, y, z) { const f = FL.find(([, g]) => inRect(g.rect, x, z, 0.01) && (g.flat ? y < 0.15 : Math.abs(y - g.top) < 0.16)); return f ? f[0] : inRect(FURN.bed.rect, x, z) ? 'under' : 'floor'; }
  whereName(w, x, z) { return w === 'floor' ? (x == null ? '地上' : ROOMS[roomOf(x, z)].name + '地上') : w === 'under' ? '床底下' : FURN[w].name; }
  label(o) { return (o.sort ? KINDS[o.kind].sorts[o.sort][0] : KINDS[o.kind].name) + o.no; }
  stateOf(o) { return o.kind === 'cup' ? (o.full ? '有水' : '空杯') : ''; }

  /* ---------- 摄像头：只有 shoot 能把真实物品写进机器人的记忆 ---------- */
  camPos() { const r = this.r, y = r.yaw + r.waist; return [r.x + 0.042 * Math.sin(y), SPEC.camLow + r.lift, r.z + 0.042 * Math.cos(y)]; }
  clear(a, b) { return !BLOCK.some(B => segBox(a, b, B)); }
  inView(c, yaw, tilt, p) {
    const dx = p[0] - c[0], dy = p[1] - c[1], dz = p[2] - c[2], s = Math.sin(yaw), k = Math.cos(yaw), f0 = -dx * s - dz * k, right = dx * k - dz * s, ct = Math.cos(tilt), st = Math.sin(tilt), f = f0 * ct + dy * st, up = -f0 * st + dy * ct;
    return f > 0.05 && Math.abs(right) < f * Math.tan(SPEC.fovH * Math.PI / 360) && Math.abs(up) < f * Math.tan(SPEC.fovV * Math.PI / 360);
  }
  visible(o, c, yaw, tilt) {
    const K = KINDS[o.kind]; if (hyp(o.x - c[0], o.y - c[1], o.z - c[2]) > (K.small ? SPEC.rangeSmall : SPEC.range)) return false;
    const q = K.r * 0.7, h = Math.max(K.h, 0.015); let n = 0;
    for (const p of [[0, h, 0], [q, h * .6, 0], [-q, h * .6, 0], [0, h * .6, q], [0, h * .6, -q]]) { const P = [o.x + p[0], o.y + p[1] + 0.004, o.z + p[2]]; if (this.inView(c, yaw, tilt, P) && this.clear(c, P)) n++; }
    return n >= 2;
  }
  remember(o, x, z) { const old = this.mem.get(o.id), w = this.whereOf(o.x, o.y, o.z), m = { id: o.id, kind: o.kind, sort: o.sort, name: this.label(o), x, y: o.y, z, where: w, room: roomOf(o.x, o.z), seen: this.t, state: this.stateOf(o), heavy: old && old.heavy, two: o.kind === 'book' || old && old.two && o.mass > this.capOf(o), big: old && old.big, tipped: !!o.tipped }; this.mem.set(o.id, m); return m; }
  shoot(yaw, tilt) {
    const c = this.camPos(), found = [], gone = [];
    for (const o of this.objs) if (!this.held(o) && this.visible(o, c, yaw, tilt)) {
      const old = this.mem.get(o.id), e = () => (this.rand() - 0.5) * 0.02, m = this.remember(o, o.x + e(), o.z + e());
      if (!old || old.inHand || hyp(old.x - m.x, old.z - m.z) > 0.08 || old.where !== m.where || old.state !== m.state) found.push(m);
    }
    for (const m of [...this.mem.values()]) {
      if (m.seen === this.t || m.inHand) continue; const K = KINDS[m.kind], P = [m.x, m.y + Math.max(K.h, 0.02), m.z], d = hyp(P[0] - c[0], P[1] - c[1], P[2] - c[2]);
      if (d < (K.small ? SPEC.rangeSmall : SPEC.range) * 0.9 && this.inView(c, yaw, tilt, P) && this.clear(c, P)) {
        const o = this.objs.find(q => q.id === m.id); if (o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < 0.08 && Math.abs(o.y - m.y) < 0.1) continue; /* 只是角度刁钻，没看清 */
        this.mem.delete(m.id); gone.push(m);
      }
    }
    for (const p of this.seenPts) if (p.t == null) { const P = [p.x, p.y + 0.02, p.z]; if (hyp(p.x - c[0], p.z - c[2]) < SPEC.rangeSmall && this.inView(c, yaw, tilt, P) && this.clear(c, P)) { let n = 0; for (const [a, b] of [[.11, 0], [-.11, 0], [0, .11], [0, -.11]]) { const Q = [P[0] + a, P[1], P[2] + b]; if (this.inView(c, yaw, tilt, Q) && this.clear(c, Q)) n++; } if (n >= 2 || p.tight) p.t = this.t; } }
    this.on('frame'); return { found, gone };
  }
  canSee(x, y, z) { for (let r = .35; r < 1.7; r += .22) for (let a = 0; a < 6.28; a += .39) { const X = x + r * Math.cos(a), Z = z + r * Math.sin(a); if (this.free(X, Z) && (this.clear([X, 1.5, Z], [x, y + .02, z]) || this.clear([X, .48, Z], [x, y + .02, z]))) return true; } return false; }
  coveragePoints() {
    if (World.pts) return World.pts.map(p => ({ ...p })); const P = this.allPoints(); World.pts = P.map(p => ({ ...p })); return P;
  }
  allPoints() {
    const P = [], add = (id, r, y, n) => { for (let x = r[0] + 0.15; x < r[1] - 0.05; x += n) for (let z = r[2] + 0.12; z < r[3] - 0.05; z += n) if (ROOMS[id] ? this.free(x, z, 0.04) : true) { if (this.canSee(x, y, z)) P.push({ id, x, y, z, t: null }); } };
    for (const k of ['bed', 'desk', 'basin', 'counter', 'table', 'sofa', 'coffee']) add(k, FURN[k].inner || FURN[k].rect, FURN[k].top, 0.22);
    add('under', [0, 2, 2.35, 2.75], 0, 0.2); for (const k in ROOMS) ROOMS[k].rects.forEach(r => add(k, r, 0, 0.45));
    /* 墙角和家具夹缝：东西最容易滚进去，也最容易漏看，单独各查一眼 */
    const N = []; for (let x = .06; x < HOUSE.x1; x += .05) for (let z = .06; z < HOUSE.z1; z += .05) { if (!this.free(x, z, .05)) continue; const a = !this.free(x + .06, z, .05) || !this.free(x - .06, z, .05), b = !this.free(x, z + .06, .05) || !this.free(x, z - .06, .05); if (a && b && !N.some(q => hyp(q.x - x, q.z - z) < .3) && this.canSee(x, 0, z)) N.push({ id: roomOf(x, z), x, y: 0, z, t: null, tight: true }); }
    return P;
  }
  coverage() { const g = {}; for (const p of this.seenPts) { const n = ROOMS[p.id] ? ROOMS[p.id].name + '地面' : this.whereName(p.id), q = g[n] ||= [0, 0]; q[1]++; if (p.t != null) q[0]++; } return Object.fromEntries(Object.entries(g).map(([k, [a, b]]) => [k, Math.round(a / b * 100)])); }

  unseen() { const g = []; for (const p of this.seenPts) if (p.t == null) { const q = g.find(c => c.id === p.id && hyp(c.x - p.x, c.z - p.z) < 1); if (q) { q.n++; } else g.push({ id: p.id, x: p.x, z: p.z, y: p.y, n: 1 }); } return g.sort((a, b) => b.n - a.n); }

  /* ---------- 时间、电量、动作 ---------- */
  async spend(sec, watts, cb, what) {
    if (this.wh <= 0) throw new Refuse('电量用完了，机器人停在原地'); if ((this.person || this.footAt != null || this.live || this.back) && sec > 0) return this.guarded(sec, watts, cb, what || 'other');
    const k = what || 'other'; this.by[k] = (this.by[k] || 0) + sec; const t = this.t; let p = 0;
    await this.wait(sec, u => { const d = sec * (u - p); p = u; if (d > 0) { this.use(d * (SPEC.standby + watts)); this.t = t + sec * u; this.advance(d); } cb && cb(u); });
  }
  /* 有人在家：动作切成 0.05 秒一小段，每一段都按当时人有多近限速。人中途走近，正在做的动作也会慢下来或停住 */
  async guarded(sec, watts, cb, k) {
    let p = 0, slow = false; while (p < 1 - 1e-9) { const need = Math.max((1 - p) * sec, slow ? .05 : 0); let done = 0, back = false; if (need < 1e-6) { cb && cb(1); if (!this.back) this.advance(need); break; } await this.wait(need, u => { const T = need * u; while (done < T - 1e-9 && p < 1 - 1e-9 && !back) {
      const h = Math.min(.05, T - done, slow ? 1 : Math.max(1e-6, (1 - p) * sec)), c = this.caps(h), q = Math.min(1, p + h / sec), f = cb ? this.fit(c, x => cb(p + (q - p) * x)) : 1; done += h; slow = f < .999; p += (q - p) * f; if (1 - p < 1e-9) p = 1; if (cb && f < .01 && c.hold) c.stuck = true;
      this.use(h * (SPEC.standby + watts * f)); this.t += h; this.by[k] = (this.by[k] || 0) + h * f; this.by.people = (this.by.people || 0) + h * (1 - f); if (!this.back) this.advance(h, c); const r = this.r; this.vel = { x: (r.x - c.s.x) / h, z: (r.z - c.s.z) / h };
      if (c.stuck) { this.stall = (this.stall || 0) + h; if (this.stall >= 8) this.askAway(); } else this.stall = 0; if (c.high && !this.back) back = true; if (this.footAt != null && this.t >= this.footAt && this.r.legs > .9 && this.back !== 'fold') back = 'foot'; } }); if (back) await this.retreat(back === 'foot'); }
  }
  /* 人在哪里要 0.2 秒后才知道；再按人和自己现在的速度往前推半秒。空隙从机身和两只手臂量到人身上 */
  gapSeen(...more) {
    const P = this.personAt(this.t - .2), O = this.personAt(this.t - .4); if (!P) return Infinity; const v = O ? { x: (P.x - O.x) / .2, z: (P.z - O.z) / .2 } : { x: 0, z: 0 }, w = this.vel || { x: 0, z: 0 }, r = this.r, S = ['right', 'left'].map(k => this.armLine(k, r.arm[k])).concat(more); let g = Infinity;
    for (const h of [0, .25, .5]) { const X = P.x + v.x * (h + .2) - w.x * h, Z = P.z + v.z * (h + .2) - w.z * h; g = Math.min(g, hyp(X - r.x, Z - r.z) - SPEC.radius); for (const [a, b, c, d] of S) { const dx = c - a, dz = d - b, u = clamp(((X - a) * dx + (Z - b) * dz) / (dx * dx + dz * dz || 1e-9), 0, 1); g = Math.min(g, hyp(X - a - dx * u, Z - b - dz * u)); } } return g - .15;
  }
  armLine(k, A, torso = this.r.yaw + this.r.waist) { const r = this.r, sn = Math.sin(torso), cs = Math.cos(torso), s = k === 'right' ? 1 : -1, x = r.x + cs * s * SPEC.shoulderSide - sn * SPEC.shoulderFwd, z = r.z - sn * s * SPEC.shoulderSide - cs * SPEC.shoulderFwd; return [x, z, x + A.x * cs + A.z * sn, z - A.x * sn + A.z * cs]; }
  pose() { const r = this.r, H = {}; for (const k of ['right', 'left']) { const A = r.arm[k], L = this.armLine(k, A); H[k] = { x: L[2] - r.x, y: A.y, z: L[3] - r.z, L: hyp(A.x, A.y, A.z) }; } return { x: r.x, z: r.z, lift: r.lift, legs: r.legs, H }; }
  caps(h) { const g = this.gapSeen(), s = this.pose(), v0 = this.vel ? hyp(this.vel.x, this.vel.z) : 0, stop = g < SPEC.stopAt + .1, near = g < SPEC.peopleAt + .2, high = near && s.lift > SPEC.highOne; let v = stop ? 0 : near ? (s.lift > .02 ? SPEC.peopleHigh : SPEC.people) : Infinity; if (near) v = Math.max(v, v0 - SPEC.accel * h); return { h, s, v, stop, near, high, hold: stop || high || near && s.lift > SPEC.driveLift - .01 }; }
  fits(c) { if (!c.near) return true; const q = this.pose(), s = c.s, h = c.h, e = 1e-6; if (hyp(q.x - s.x, q.z - s.z) / h > c.v + e) return false; const up = (q.lift - s.lift) / h, l = Math.abs(q.legs - s.legs); if (up > e && q.lift > .02 && hyp(q.x - s.x, q.z - s.z) / h > SPEC.peopleHigh + e) return false; if (c.stop) { if (Math.abs(up) > e || l > e) return false; } if (Math.abs(up) > SPEC.mastOut || up > e && q.lift > SPEC.driveLift + .001) return false;
    for (const k of ['right', 'left']) { const a = q.H[k], b = s.H[k], m = hyp(a.x - b.x, a.y - b.y, a.z - b.z) / h; if (m > (c.stop ? .001 : SPEC.armPeople - .01) || c.high && this.back !== 'fold' && a.L > b.L + 1e-5) return false; } return true; }
  fit(c, f) { f(1); if (this.fits(c)) return 1; let a = 0, b = 1; for (let i = 0; i < 7; i++) { const m = (a + b) / 2; f(m); if (this.fits(c)) a = m; else b = m; } f(a); return a; }
  /* 升得高过 800 mm 时有人走近：先收手，再把升降柱降下来，等人走开再回到原来的姿势接着做 */
  /* 一只脚离了地也走这里：当场停住，收手，降下来，四只脚重新撑一次，踩稳了再接着做。重新撑就能踩稳是假设 */
  async retreat(foot) {
    const r = this.r, A = r.arm, was = { lift: r.lift, right: { ...A.right }, left: { ...A.left } }, S = ['right', 'left'], to = {}, prev = this.back; this.back = 'fold'; const why = foot ? 'legs' : 'people'; if (foot) { this.footAt = null; this.footStops++; this.on('foot'); } else this.retreats = (this.retreats || 0) + 1;
    for (const k of S) to[k] = hyp(A[k].x, A[k].y, A[k].z) < .4 ? { ...A[k] } : this.hold[k] ? { ...this.carry(), ...(this.duo() ? { x: A[k].x } : {}) } : this.stow();
    const move = async (from, goal) => { const d = Math.max(...S.map(k => hyp(goal[k].x - from[k].x, goal[k].y - from[k].y, goal[k].z - from[k].z))); if (d > .005) await this.spend(d / SPEC.armFull, SPEC.armPower, u => { for (const k of S) for (const q of 'xyz') A[k][q] = from[k][q] + (goal[k][q] - from[k][q]) * u; }, why); }, lift = async y => { const a = r.lift, d = y - a; if (Math.abs(d) > .005) await this.spend(this.liftSec(a, d), d > 0 ? SPEC.mastN * d / this.liftSec(a, d) / .6 : 0, u => r.lift = a + d * u, why); };
    await move(was, to); await lift(Math.min(was.lift, Math.max(foot ? 0 : SPEC.driveLift, Math.abs(r.waist) > .02 ? this.minWaist() : 0))); if (foot) { await this.spend(SPEC.legs, 20, u => r.legs = 1 - u, why); await this.spend(SPEC.legs, 20, u => r.legs = u, why); } const L = S.map(k => this.armLine(k, was[k])); await this.waitFor(() => this.gapSeen(...L) >= SPEC.clearOf + .3); this.back = 'return'; await lift(was.lift); await move(to, was); this.back = prev || null; /* 往回伸的时候脚又离了地，也要再退一次 */
  }
  /* 停着等了 8 秒，就请人让一让。假设人会走开，25 秒后离得够远才再出现 */
  askAway() { this.asks = (this.asks || 0) + 1; this.stall = 0; this.person.away = this.t + 25; }
  async waitFor(ok) { for (let i = 0; i < 16 && !ok(); i++) { if (i === 15) { this.askAway(); return; } await this.spend(.5, 0, null, 'people'); } }
  use(j) { const e = j / 3600; this.used += e; this.wh = Math.max(0, this.wh - e); }
  /* 同时进行的动作：升降柱、两只手、头各排一队，走路或收脚时一起往前走。gate 没满足就等着 */
  queue(lane, t) { this.lanes[lane].push({ el: 0, sec: 0, watts: 0, ...t }); }
  busy(...n) { return (n.length ? n : ['mast', 'right', 'left', 'head']).some(k => this.lanes[k].length); }
  advance(d, c) { while (d > 1e-9 && this.busy()) { const h = Math.min(d, .1); d -= h; for (const k in this.lanes) this.stepLane(this.lanes[k], h, k === 'head' ? null : c); } }
  stepLane(L, h, c) { while (L.length && h > 1e-9) { const t = L[0]; if (!t.on) { if (t.gate && !t.gate()) return; t.on = true; t.init && t.init(t); } let u = Math.min(h, Math.max(0, t.sec - t.el)); if (c && t.cb && u > 0) { const f = this.fit(c, x => t.cb(Math.min(1, (t.el + u * x) / t.sec))); if (f < 1) { h = u *= f; if (f < .01 && c.hold) c.stuck = true; } } t.el += u; h -= u; if (u > 0) this.use(u * t.watts); t.cb && t.cb(t.sec ? Math.min(1, t.el / t.sec) : 1); if (t.el < t.sec - 1e-9) return; L.shift(); t.done && t.done(); } }
  async join(...n) { n = n.length ? n : ['mast', 'right', 'left', 'head']; for (let i = 0; i < (this.person ? 90000 : 900) && this.busy(...n); i++) { const all = Object.keys(this.lanes).filter(k => this.lanes[k].length); for (const k of all) if (!this.lanes[k][0].on) this.stepLane(this.lanes[k], 1e-6); const on = Object.keys(this.lanes).filter(k => this.lanes[k][0]?.on); if (!this.busy(...n)) break; await this.spend(on.length ? Math.max(.02, Math.min(...on.map(k => this.lanes[k][0].sec - this.lanes[k][0].el))) : .05, 0, null, on.includes('mast') ? 'lift' : on.some(k => k !== 'head') ? 'arm' : 'look'); } }
  mastBg(y, gate) { this.queue('mast', { gate, hi: typeof y !== 'function' && y > SPEC.driveLift, init: t => { const a = this.r.lift, lo = Math.abs(this.r.waist) > .02 ? this.minWaist() : 0, d = clamp(Math.max(lo, typeof y === 'function' ? y() : y), 0, this.topLift()) - a; /* 腰还转着就不能降到会碰到机身的高度 */ t.sec = Math.abs(d) < .005 ? (this.person ? .1 : 0) : this.liftSec(a, d); t.watts = d > 0 && t.sec ? SPEC.mastN * d / t.sec / .6 : 0; t.cb = u => this.r.lift = a + d * u; } }); }
  headBg(yaw, tilt, sec = .4) { this.lanes.head = []; this.queue('head', { sec, watts: 2, init: t => { const r = this.r, a = r.head, b = r.tilt; t.cb = u => { const d = angN(yaw - r.yaw - r.waist - a); r.head = a + d * u; r.tilt = b + (tilt - b) * u; }; } }); }
  armBg(side, p, sec, more = {}) { this.queue(side, { sec, watts: SPEC.armPower, ...more, init: t => { const A = this.r.arm[side], a = { ...A }, q = typeof p === 'function' ? p() : p; t.sec = this.armSec(a, q, sec); t.cb = u => { const e = glide(u); for (const k of 'xyz') A[k] = a[k] + (q[k] - a[k]) * e; }; } }); }
  armsOut() { return ['right', 'left'].some(k => { const a = this.r.arm[k]; return hyp(a.x, a.y, a.z) > SPEC.short; }); }
  /* 支腿收着，或者前脚只能朝两侧时，升降柱不能高过 +160 mm，站着和走路都一样 */
  topLift(legs = this.r.legs > .9, mode = this.r.legMode) { return legs && !(SPEC.sideRule && mode === 'square') || !SPEC.feetRule ? SPEC.lift : SPEC.driveLift; }
  async feetFor(y) { if (y > SPEC.driveLift) await this.clearPeople(); if (y <= this.topLift() + .005) return; const lm = this.legMode(); if (!lm || SPEC.sideRule && lm !== 'corner') throw new Refuse('要升高就得把四条支腿朝四角撑开，这里撑不开'); await this.legsTo(1); }
  /* 往下的最后 60 mm 放慢到 40 mm/秒 */
  liftSec(a, d) { const v = this.armsOut() ? SPEC.mastOut : SPEC.mast, slow = d < 0 ? Math.max(0, Math.min(a, SPEC.softZone) - (a + d)) : 0; return (Math.abs(d) - slow) / v + slow / Math.min(v, SPEC.soft) + (SPEC.swing && a <= .05 && a + d > .05 ? SPEC.swing : 0); }
  /* 人在 1.5 米内就不升高，等人走开；等 8 秒后假设人会让开 */
  async clearPeople() { if (!this.person || this.gapSeen() >= SPEC.clearOf + .05) return; if (this.r.lift > SPEC.driveLift) await this.liftTo(SPEC.driveLift); await this.waitFor(() => this.gapSeen() >= SPEC.clearOf + .05); }
  /* 配重手要扫过的地方，1.5 米内没有人才伸 */
  async sweepClear(g) { if (this.person && g.cb) await this.waitFor(() => this.gapSeen(this.armLine(g.cb.side, g.cb.p)) >= SPEC.clearOf + .1); }
  minWaist() { return this.tray ? SPEC.waistLiftTray : SPEC.waistLift; }
  async liftTo(y) { await this.join('mast'); y = clamp(y, 0, this.topLift()); const a = this.r.lift, d = y - a; if (Math.abs(d) < 0.01) return; const s = this.liftSec(a, d); await this.spend(s, d > 0 ? SPEC.mastN * d / s / 0.6 : 0, u => this.r.lift = a + d * u, 'lift'); }
  async headTo(yaw, tilt, sec = 0.4) { this.lanes.head = []; const r = this.r, a = r.head, d = angN(yaw - r.yaw - r.waist - a), b = r.tilt; await this.spend(sec, 2, u => { r.head = a + d * u; r.tilt = b + (tilt - b) * u; }, 'look'); }
  async waistTo(world) { const r = this.r, a = r.waist, d = angN(world - r.yaw - a); if (Math.abs(d) < 0.01) return; if (r.lift < this.minWaist()) await this.liftTo(this.minWaist()); await this.spend(Math.abs(d) * 57.3 / 90 + 0.3, 10, u => r.waist = a + d * u, 'turn'); r.waist = angN(r.waist); }
  /* 手的速度上限：收短时 0.8 米/秒，伸长时 0.5，人在 1.5 米内 0.25 */
  armSec(a, q, sec) { if (!SPEC.armRule) return sec; const v = Math.max(hyp(a.x, a.y, a.z), hyp(q.x, q.y, q.z)) > SPEC.short + .005 ? SPEC.armFull : SPEC.armShort; return Math.max(sec * .5, hyp(q.x - a.x, q.y - a.y, q.z - a.z) / v / .85); }
  async armTo(side, p, sec = SPEC.armMove / 2) { await this.join(side); const A = this.r.arm[side], a = { ...A }; await this.spend(this.armSec(a, p, sec), SPEC.armPower, u => { const e = glide(u); for (const k of 'xyz') A[k] = a[k] + (p[k] - a[k]) * e; }, 'arm'); }
  async rest(side) { await this.armTo(side, this.hold[side] ? this.carry() : this.stow(), 1); }
  /* 拍一张要停 0.2 秒，识别在后台做，头接着转；最后一张等识别完 */
  async look(dir, height) {
    const r = this.r, y = { low: 0, mid: 0.16, high: SPEC.scan, top: 1.0 }[height] ?? 0.16, N = this.news(); await this.join(); if (y > .16) { const lm = this.legMode(); if (lm === 'corner' || lm && !SPEC.sideRule) await this.feetFor(y); } this.mastBg(y); const base = r.yaw + r.waist + r.head, yaws = dir == null ? [0, 1, 2, 3, 4].map(i => base + i * Math.PI * 2 / 5) : [dir]; if (dir != null || height === 'low') await this.join('mast');
    for (const [n, t] of [-0.75, -0.12].entries()) { if (n) await this.join('mast'); for (const y of n ? yaws.slice().reverse() : yaws) { await this.headTo(y, t); N.add(this.shoot(y, t)); await this.spend(SPEC.shot, 0, null, 'look'); } }
    await this.spend(SPEC.frame - SPEC.shot, 0, null, 'look'); return N;
  }
  news() { const f = new Map(), g = new Map(); return { f, g, add(s) { s.found.forEach(m => { f.set(m.id, m); g.delete(m.id); }); s.gone.forEach(m => { g.set(m.id, m); f.delete(m.id); }); }, get found() { return [...f.values()]; }, get gone() { return [...g.values()]; } }; }

  /* ---------- 走路 ---------- */
  free(x, z, m = this.tray === null ? SPEC.radius : SPEC.radiusTray) { return x > m && x < HOUSE.x1 - m && z > m && z < HOUSE.z1 - m && !WALLS.some(w => near(w, x, z, m)) && !FL.some(([, f]) => !f.flat && near(f.rect, x, z, m)); }
  field(from = this.r, plain) { if (plain) return this.flood(from, plain); /* 位置和地上的东西都没变，就用上次算好的 */
    const k = from.x + ',' + from.z + ',' + !!this.tray + this.objs.map(o => o.y < .05 && !this.held(o) ? o.x + ' ' + o.z : '').join(); if (!this.memo || this.memo.k !== k) this.memo = { k, f: this.flood(from) }; return this.memo.f; }
  flood(from, plain) {
    const S = 0.08, nx = Math.round(HOUSE.x1 / S), nz = Math.round(HOUSE.z1 / S), id = (i, j) => j * nx + i, X = i => (i + 0.5) * S, Z = j => (j + 0.5) * S, I = x => clamp(Math.floor(x / S), 0, nx - 1), J = z => clamp(Math.floor(z / S), 0, nz - 1);
    const base = (World.grid ||= {})[this.tray ? 't' : 'n'] ||= (() => { const c = new Float32Array(nx * nz); for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) c[id(i, j)] = this.free(X(i), Z(j)) ? 1 : 0; return c; })(), cost = base.slice();
    if (!plain) for (const o of this.objs) if (o.y < 0.05 && !this.held(o)) for (let j = J(o.z - .3); j <= J(o.z + .3); j++) for (let i = I(o.x - .3); i <= I(o.x + .3); i++) if (hyp(X(i) - o.x, Z(j) - o.z) < (KINDS[o.kind].no ? .24 : 0.17) + KINDS[o.kind].r) cost[id(i, j)] *= KINDS[o.kind].no ? 60 : 9;
    const s = id(I(from.x), J(from.z)), D = new Float64Array(nx * nz).fill(1e9), P = new Int32Array(nx * nz).fill(-1); D[s] = 0; cost[s] ||= 1;
    /* 二叉堆放在两个定长数组里，免得反复分配 */
    const cap = nx * nz * 8, H = World.heap ||= { k: new Float64Array(cap), v: new Int32Array(cap) }, K = H.k, U = H.v; let m = 1; K[0] = 0; U[0] = s;
    const put = (d, e) => { let k = m++; while (k) { const p = k - 1 >> 1; if (K[p] <= d) break; K[k] = K[p]; U[k] = U[p]; k = p; } K[k] = d; U[k] = e; }, SQ = S * Math.SQRT2;
    while (m) { const d = K[0], c = U[0], ld = K[--m], lv = U[m]; if (m) { let k = 0; for (;;) { let q = 2 * k + 1; if (q >= m) break; if (q + 1 < m && K[q + 1] < K[q]) q++; if (ld <= K[q]) break; K[k] = K[q]; U[k] = U[q]; k = q; } K[k] = ld; U[k] = lv; }
      if (d > D[c]) continue; const i = c % nx, j = (c - i) / nx; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const u = i + a, v = j + b; if (!a && !b || u < 0 || v < 0 || u >= nx || v >= nz) continue; const e = v * nx + u; if (!cost[e]) continue; const w = d + (a && b ? SQ : S) * cost[e]; if (w < D[e] - 1e-12) { D[e] = w; P[e] = c; put(w, e); } } }
    return { D, X, Z, nx, nz, id, I, J, cost, path: (x, z) => { let c = id(I(x), J(z)); if (D[c] > 1e8) return null; const r = [[x, z]]; while ((c = P[c]) >= 0 && c !== s) r.push([X(c % nx), Z(Math.floor(c / nx))]); return r.reverse(); } };
  }
  /* 四只脚能不能都撑开：corner 四角；square 前脚朝两侧（床边、沙发边） */
  legMode(x = this.r.x, z = this.r.z, yaw = this.r.yaw) { return !this.legClear(x, z, yaw).length ? 'corner' : !this.legClear(x, z, yaw, true).length ? 'square' : null; }
  legClear(x, z, yaw, square) {
    const s = Math.sin(yaw), c = Math.cos(yaw), bad = [], P = (lx, lz) => [x + lx * c + lz * s, z - lx * s + lz * c];
    for (const [n, a, b] of [['右前', 1, -1], ['左前', -1, -1], ['右后', 1, 1], ['左后', -1, 1]]) {
      const h = P(a * HINGE[0], b * HINGE[1]), sq = square && b < 0, f = sq ? P(a * (HINGE[0] + LEG), b * HINGE[1]) : P(a * (HINGE[0] + LEG * .707), b * (HINGE[1] + LEG * .707)); let hit = null;
      for (let i = 1; i <= 6 && !hit; i++) { const u = i / 6, px = h[0] + (f[0] - h[0]) * u, pz = h[1] + (f[1] - h[1]) * u;
        if (px < .02 || px > HOUSE.x1 - .02 || pz < .02 || pz > HOUSE.z1 - .02 || WALLS.some(w => inRect(w, px, pz, 0.015))) hit = '墙'; else { const g = FL.find(([, q]) => q.solid && inRect(q.rect, px, pz, 0.015)); if (g) hit = g[1].name; } }
      if (hit) bad.push(n + '脚被' + hit + '挡住');
    }
    return bad;
  }
  bearing(x, z, px = this.r.x, pz = this.r.z) { return Math.atan2(-(x - px), -(z - pz)); }
  /* 选站位：sides 是要用的手。结果带上升降高度，走路时就能先准备 */
  stand(T, legs, sides = ['right', 'left'], both = false) {
    const G = this.field(), C = []; let best = null;
    for (let j = G.J(T.z - 1.6); j <= G.J(T.z + 1.6); j++) for (let i = G.I(T.x - 1.6); i <= G.I(T.x + 1.6); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)], h = hyp(T.x - x, T.z - z); if (d < 1e8 && h <= 1.6 && h >= .3) C.push({ x, z, h, base: d + Math.abs(h - (legs ? .65 : .4)) * .5 }); }
    C.sort((a, b) => a.base - b.base); /* 从最省时间的开始试，找到能用的就停 */
    for (const { x, z, h, base } of C) { if (best && best.s < base) break; if (!this.free(x, z)) continue; const yaw = this.bearing(T.x, T.z, x, z);
      for (const nudge of legs ? [0, .04, .08, .1] : [0]) { /* 够不到就正对着再往前蹭几厘米，车头离家具至少留 1.5 cm */
        const X = x - Math.sin(yaw) * nudge, Z = z - Math.cos(yaw) * nudge, lm = legs ? this.legMode(X, Z, yaw) : null; if (nudge && !this.frontClear(X, Z, yaw)) break; if (legs && (!lm || legs === 'corner' && lm !== 'corner')) continue;
        const at = { x: X, z: Z, yaw, waist: 0, legs: lm, margin: .03, both }, gs = sides.map(k => this.reach(k, T, at)), bad = gs.find(g => g.why), s = base + nudge * 9 + (bad ? 60 + h * 10 : 0);
        if (!best || s < best.s) best = { s, x, z, yaw, ok: !bad, why: bad && bad.why, nudge, lift: bad ? null : gs[0].ys - SPEC.shoulderLow }; if (!bad) break; }
    }
    return best;
  }
  /* 离这里最近、撑得开支腿的位置：低头看筐里要升高，得先撑开支腿 */
  legSpot(corner) { const G = this.field(); let b = null; for (let j = G.J(this.r.z - 1.5); j <= G.J(this.r.z + 1.5); j++) for (let i = G.I(this.r.x - 1.5); i <= G.I(this.r.x + 1.5); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)]; if (d > 1e8 || b && b.s <= d || !this.free(x, z)) continue; for (const yaw of [this.r.yaw, this.r.yaw + Math.PI / 2]) if (corner || SPEC.sideRule ? this.legMode(x, z, yaw) === 'corner' && (!corner || this.free(x - Math.sin(yaw) * .5, z - Math.cos(yaw) * .5, .16)) : this.legMode(x, z, yaw)) { b = { s: d, x, z, yaw }; break; } } return b; }
  /* 找一个真能看到这个点的位置：同一个房间、中间没东西挡、要升高时撑得开支腿 */
  viewSpot(u, lift) { const G = this.field(), room = roomOf(u.x, u.z), y = SPEC.camLow + lift; let b = null; for (let j = G.J(u.z - 1.8); j <= G.J(u.z + 1.8); j++) for (let i = G.I(u.x - 1.8); i <= G.I(u.x + 1.8); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)], h = hyp(x - u.x, z - u.z), s = d + Math.abs(h - .8) * .8; if (d > 1e8 || h < .3 || b && b.s <= s || roomOf(x, z) !== room || !this.free(x, z)) continue; const yaw = this.bearing(u.x, u.z, x, z); if (lift > this.topLift(false) && !(SPEC.sideRule ? this.legMode(x, z, yaw) === 'corner' : this.legMode(x, z, yaw)) || !this.clear([x, y, z], [u.x, (u.y || 0) + .03, u.z])) continue; b = { s, x, z, yaw }; } return b; }
  /* 离台阶、楼梯口 1 米内走 0.3；过门槛要抬起护板，前后 0.5 米也走 0.3，压过去时 0.1。这套房子没有台阶 */
  /* 雷达和地图给出的限速：门口、人附近慢 */
  speedAt(x, z) { if (DOORS.some(d => d.sill && hyp(d.x - x, d.z - z) < .25)) return SPEC.sill; let v = SPEC.drive; if (this.r.lift > .02 || DROPS.some(d => near(d, x, z, 1))) v = Math.min(v, SPEC.slow); if (DOORS.some(d => hyp(d.x - x, d.z - z) < .5)) v = Math.min(v, SPEC.door); return v; }
  /* 走动的人（可选）：在几个房间之间来回走，停一会儿再走。机器人停下等 8 秒后，假设人会让开 */
  personAt(t = this.t) { if (!this.person || t < (this.person.away || 0)) return null; const P = this.person;  if (!P.legs) { P.legs = []; let a = { x: 8.2, z: 6.4 }, T = 0; const R = rng(this.seed + 991), S = [[3, 1.7], [8.1, 1.4], [8.2, 6.4], [2.6, 6.6], [10, 4.4]]; for (let i = 0; i < 60; i++) { const q = S[Math.floor(R() * S.length)], path = this.field(a, true).path(q[0], q[1]) || []; for (const [x, z] of path) { const L = hyp(x - a.x, z - a.z); P.legs.push([T, a.x, a.z, x, z, L / .8]); T += L / .8; a = { x, z }; } P.legs.push([T, a.x, a.z, a.x, a.z, 20 + R() * 40]); T += P.legs.at(-1)[5]; } } const g = P.legs.find(g => t < g[0] + g[5]) || P.legs.at(-1), u = clamp((t - g[0]) / (g[5] || 1), 0, 1), q = { x: g[1] + (g[3] - g[1]) * u, z: g[2] + (g[4] - g[2]) * u }; if (P.away) { if (hyp(q.x - this.r.x, q.z - this.r.z) < 3) return null; P.away = 0; } return q; }
  /* 把格子路线拉直：中间没有障碍也不碰地上的东西，就直接走过去 */
  pull(path, G) { const ok = (a, b) => { const L = hyp(b[0] - a[0], b[1] - a[1]), n = Math.ceil(L / .04); for (let i = 0; i <= n; i++) { const u = i / n; if (G.cost[G.id(G.I(a[0] + (b[0] - a[0]) * u), G.J(a[1] + (b[1] - a[1]) * u))] !== 1) return false; } return true; }, out = []; let a = [this.r.x, this.r.z], i = 0; while (i < path.length) { let k = i; for (let j = path.length - 1; j > i; j--) if (ok(a, path[j])) { k = j; break; } out.push(a = path[k]); i = k + 1; } return out; }
  async drive(p) {
    const r = this.r, G = this.field(), raw = G.path(p.x, p.z); if (!raw) throw new Refuse('没有能走过去的路'); const N = this.news(); N.dropped = []; N.len = 0;
    if (Math.abs(r.waist) > 0.02) { await this.join('right', 'left'); await this.waistTo(r.yaw); } if (r.legs > 0.01) await this.legsTo(0); if (r.nudge) { await this.creep(-r.nudge); r.nudge = 0; }
    const pts = this.pull(raw, G), sills = raw.some(([x, z]) => DOORS.some(d => d.sill && hyp(d.x - x, d.z - z) < 0.5)), want = p.lift ?? Math.min(r.lift, SPEC.driveLift);
    if (r.lift > SPEC.driveLiftFlat && !this.busy('mast')) await this.liftTo(SPEC.driveLiftFlat); if (sills) await this.join('mast', 'right', 'left');
    let total = 0, a0 = [r.x, r.z]; for (const q of pts) { total += hyp(q[0] - a0[0], q[1] - a0[1]); a0 = q; } /* 升降柱落到底才能走 0.6 米/秒；快到时再升回要用的高度，这一段走 0.3 */
    const up = Math.min(want, SPEC.driveLiftFlat), low = total > 1.2 ? 0 : up, tail = up > low ? Math.min(total, up / SPEC.mast * SPEC.slow) : 0; this.mastBg(low); let since = 0, left = total, raised = !tail, pan = .6, moving = 0;
    const turn = async y => { const a = r.yaw, d = angN(y - a); if (Math.abs(d) > 0.02) await this.spend(Math.abs(d) * 57.3 / SPEC.turn, 15, u => r.yaw = a + d * u, 'turn'); r.yaw = angN(r.yaw); };
    for (const [n, [x, z]] of pts.entries()) {
      const a = [r.x, r.z], L = hyp(x - a[0], z - a[1]); if (L < 0.01) continue; const to = this.bearing(x, z), end = n === pts.length - 1, next = end ? p.yaw : this.bearing(...pts[n + 1], x, z), C = y => Math.abs(angN(y - r.yaw)) + Math.min(Math.abs(angN(next - y)), end ? 9 : Math.abs(angN(next - y - Math.PI)));
      /* 倒着走更省转身就倒着走：头和雷达能看后面 */
      const yaw = C(to + Math.PI) + .2 < C(to) ? to + Math.PI : to, d = angN(yaw - r.yaw), arc = moving && Math.abs(d) < .6; if (!arc) { await turn(yaw); moving = 0; } const y0 = r.yaw, need = arc ? Math.abs(d) * 57.3 / SPEC.turn : 0; let turned = 0;
      const k = Math.max(1, Math.ceil(L / .25)), l = L / k;
      for (let i = 1; i <= k; i++) {
        const X = a[0] + (x - a[0]) * i / k, Z = a[1] + (z - a[1]) * i / k, px = r.x, pz = r.z; if (!raised && left <= tail + .01) { raised = true; this.mastBg(up); }
        let v = Math.min(this.speedAt(px, pz), this.speedAt(X, Z)); if (raised && tail) v = Math.min(v, SPEC.slow); let t = l / v + Math.abs(v - moving) / (2 * SPEC.accel); if (i === k && end) t += v / (2 * SPEC.accel); moving = v; if (turned < need) { t = Math.max(t, Math.min(need - turned, t * 1.5)); turned += t; if (i === k) { t += Math.max(0, need - turned); turned = need; } }
        const w0 = r.yaw, w1 = need ? y0 + d * Math.min(1, turned / need) : w0; await this.spend(t, 49 * v, u => { r.x = px + (X - px) * u; r.z = pz + (Z - pz) * u; r.yaw = w0 + (w1 - w0) * u; }, 'drive'); N.len += l; since += l; left -= l; this.dist += l;
        if (since > 0.55) { since = 0; pan = -pan; const y = to + pan; if (!this.lanes.head.length) { this.headBg(y, -.35, .3); N.add(this.shoot(y, -.35)); } }
        const rough = DOORS.some(d => d.sill && hyp(d.x - X, d.z - Z) < 0.4); for (const side of ['right', 'left']) { const o = this.hold[side]; if (o && !(side === 'left' && this.duo()) && this.rand() < this.slipOf(o) * l / 5 * (rough ? 3 : 1)) { this.lanes[side] = []; this.lanes.mast = []; this.drop(side); this.armBg(side, this.stow(), 1); N.dropped.push(side); } }
        if (N.dropped.length) { this.jolt(N.len); return N; }
      }
      if (!end && Math.abs(angN(next - to)) >= .6) { await this.spend(moving / (2 * SPEC.accel), 0, null, 'drive'); moving = 0; }
    }
    this.jolt(N.len); await turn(p.yaw); if (p.nudge) { r.nudge = p.nudge; await this.creep(p.nudge); } return N;
  }
  frontClear(x, z, yaw) { const s = Math.sin(yaw), c = Math.cos(yaw); for (const a of [-.12, -.06, 0, .06, .12]) for (const b of [.05, .16]) { if (!this.free(x + a * c - b * s, z - a * s - b * c, .015)) return false; } return true; }
  async creep(d) { const r = this.r, x = r.x, z = r.z; await this.spend(Math.abs(d) / .1, 10, u => { r.x = x - Math.sin(r.yaw) * d * u; r.z = z - Math.cos(r.yaw) * d * u; }, 'drive'); }
  drop(side) { const o = this.hold[side], y = this.r.yaw, s = side === 'right' ? 1 : -1; if (!o) return; this.drops++; if (this.duo()) { const q = side === 'right' ? 'left' : 'right'; this.hold[q] = null; this.belief[q] = 'empty'; this.lanes[q] = []; this.armBg(q, this.stow(), 1); } this.hold[side] = null; Object.assign(o, { how: 'dropped', folded: false }); this.mem.delete(o.id); this.belief[side] = 'empty';
    this.settle(o, this.r.x - Math.sin(y) * 0.34 + Math.cos(y) * 0.12 * s, this.r.z - Math.cos(y) * 0.34 - Math.sin(y) * 0.12 * s); }
  settle(o, x, z) { for (let i = 0; i < 40 && !this.free(x, z, 0.06); i++) { x += (this.r.x - x) * 0.12; z += (this.r.z - z) * 0.12; } Object.assign(o, { x, z, y: 0 }); dry(o); this.on('objs'); }
  async legsTo(v) { await this.join('right', 'left'); if (!v && this.lanes.mast.some(t => t.hi)) await this.join('mast'); /* 还排着要升高的，先做完再收脚 */ const r = this.r, a = r.legs; if (!v && r.lift > SPEC.driveLiftFlat && a > .01) await this.liftTo(SPEC.driveLiftFlat); if (v) r.legMode = this.legMode() || 'corner'; if (Math.abs(a - v) < .01) return; await this.spend(SPEC.legs, 20, u => r.legs = a + (v - a) * u, 'legs'); }

  /* ---------- 手臂 ---------- */
  reach(side, T, at) { /* 返回 {L 伸出长度, ys 肩高, torso 躯干朝向, why 不行的原因} */
    const R = this.r, r = at || { x: R.x, z: R.z, yaw: R.yaw, waist: R.waist, legs: R.legs > 0.9 ? R.legMode || 'corner' : null }, s = side === 'right' ? 1 : -1, h = hyp(T.x - r.x, T.z - r.z), S = SPEC, cm = v => (v * 100).toFixed(0) + ' cm', mg = r.margin || 0;
    if (h < 0.24) return { why: '目标贴着机身，手臂弯不进来，要退开一点' }; if (h > S.long + 0.12) return { L: h, why: `水平距离 ${cm(h)}，超过手臂最长的 ${cm(S.long)}` };
    const lim = this.limit(r, T, r.both); if (h + mg > lim) return { L: h, why: lim ? `${r.both ? '两只手一起' : '单手'}在这个方向最多伸到离车身中心 ${cm(lim)}，这里要 ${cm(h)}，再远会有翻倒危险` + (r.legs ? '' : '；撑开四条支腿能伸更远') : '两只手一起朝这个方向伸，要先撑开四条支腿，不然会翻倒' };
    const turned = this.bearing(T.x, T.z, r.x, r.z) + Math.atan2(s * S.shoulderSide, Math.sqrt(h * h - S.shoulderSide ** 2)), opts = [r.yaw + (r.waist || 0), r.yaw, turned]; let bad = null;
    for (let n = 0; n < 3; n++) { const o = opts[n]; if (n === 1 && Math.abs(r.waist || 0) < .02 || n === 2 && (r.both || S.feetRule && !r.legs)) continue; const g = this.reachAt(s, T, r, o, mg, cm); if (!g.why) { let k = g.k = this.tip(side, g, r, T.load ?? .3); if (k < S.tipFactor && r.legs && !r.both) { this.counter(side, g, r, true); if (g.cb) { g.force = true; k = g.k = this.tip(side, g, r, T.load ?? .3); } } if (k >= S.tipFactor) return g; g.why = `伸 ${cm(g.L)} 拿 ${T.load ?? .3} kg，另一只手也有东西，抗倾倒系数只有 ${k.toFixed(2)}，低于 ${S.tipFactor}，有翻倒危险`; } if (!bad || (g.L || 9) < (bad.L || 9)) bad = g; }
    return bad;
  }
  /* 查表：按方向插值 */
  limit(r, T, both) { const t = REACH[(both ? 'both' : '') + (r.legs === 'corner' ? (both ? 'Feet' : 'feet') : r.legs === 'square' ? (both ? 'Square' : 'square') : both ? 'None' : 'none')], a = Math.abs(angN(this.bearing(T.x, T.z, r.x, r.z) - r.yaw)) / (Math.PI / 4), i = Math.min(3, Math.floor(a)); return both && (!t[i] || !t[i + 1] && a - i > .1) ? t[Math.round(a)] || 0 : t[i] + (t[i + 1] - t[i]) * (a - i); }
  reachAt(s, T, r, torso, mg, cm) {
    const S = SPEC, sn = Math.sin(torso), cs = Math.cos(torso), sx = r.x + cs * s * S.shoulderSide - sn * S.shoulderFwd, sz = r.z - sn * s * S.shoulderSide - cs * S.shoulderFwd, dx = T.x - sx, dz = T.z - sz, fwd = Math.max(.02, hyp(dx, dz)), lx = dx * cs - dz * sn, lz = dx * sn + dz * cs, out = Math.atan2(s * lx, -lz) * 57.3;
    if (out < -20 || out > 90) return { L: 9, why: '手臂向外最多张开 90°、向内 20°，这个方向要转身' }; const low = Math.abs(angN(torso - r.yaw)) > .02 ? S.shoulderLow + this.minWaist() : S.shoulderLow; let best = null, blocked = null;
    for (const up of [0.3, 0.22, 0.14, 0.06, 0, -0.1, -0.2]) {
      const ys = clamp(T.y + up, low, S.shoulderLow + this.topLift(!!r.legs, r.legs)), L = Math.max(hyp(fwd, ys - T.y), hyp(fwd, ys - T.y - .03), hyp(fwd - .02, ys - T.y - .08)); if (best && best.L <= L + 1e-6) continue;
      const ox = -dz / fwd * .03, oz = dx / fwd * .03, hit = BLOCK.find(B => [0, 1, -1].some(k => segBox([sx + ox * k, ys, sz + oz * k], [T.x + (sx - T.x) * 0.06 + ox * k, T.y + 0.035, T.z + (sz - T.z) * 0.06 + oz * k], B))); if (hit) { blocked = hit.who; continue; } best = { L, ys, torso, fwd, lx, lz };
    }
    if (best && r.both && best.L > S.short && best.ys - S.shoulderLow > S.highOne) return { ...best, why: '升高超过 80 cm 时只能一只手伸长' };
    if (!best) return { L: 9, why: '手臂过去的路被' + blocked + '挡住' + (r.legs || !S.feetRule ? '' : '；支腿收着时升降柱只能升 16 cm，要先撑开支腿') };
    if (T.press && S.pressShort && best.L + mg > S.short) return { ...best, why: `两只手从两头压着书端，手臂只能收短，最多 ${cm(S.short)}，这里要 ${cm(best.L)}` };
    if (best.L + mg > S.long) return { ...best, why: `需要伸 ${cm(best.L)}，超过手臂最长的 ${cm(S.long)}` };
    if (best.L + mg > S.short && !r.legs) return { ...best, why: `需要伸 ${cm(best.L)}，没撑支腿时手臂锁在 ${cm(S.short)} 以内；先撑开支腿，或者靠近些` };
    return best;
  }
  tip(side, g, r, load) {
    const s = side === 'right' ? 1 : -1, w = g.torso - r.yaw, sn = Math.sin(w), cs = Math.cos(w), R = (x, z) => [x * cs + z * sn, -x * sn + z * cs], ux = (g.lx || 0) / (g.fwd || 1), uz = g.lz == null ? -1 : g.lz / (g.fwd || 1), S = SPEC, e = clamp((g.L - S.short) / 6, 0, 0.098), f = g.fwd / (g.L || 1);
    const ms = [[S.total - 2 * S.arm, 0, 0]], put = (m, l) => ms.push([m, ...R(s * S.shoulderSide + l * f * ux, -S.shoulderFwd + l * f * uz)]), H = 0.233 + 3 * e, T = H + 0.162 + 3 * e;
    if (S.name === 'K4') { const h = .253 + 3 * e, t = h + .182 + 3 * e; put(.52, 0); put(.3, .14); put(.239, .238 + 3 * e); put(.16, h + .08); put(.231, t + .02); put(.235, t + .11); [.07, .061, .052].forEach((m, i) => put(m, .16 + e * (i + 1))); [.052, .043, .034].forEach((m, i) => put(m, h + .1 + e * (i + 1))); } else { put(.48, 0); put(.38, .132); [.07, .061, .052].forEach((m, i) => put(m, .142 + e * (i + 1))); put(.103, .218 + 3 * e); put(.38, H + .08); [.052, .043, .034].forEach((m, i) => put(m, H + .096 + e * (i + 1))); put(.12, T + .02); put(.06, T + .07); put(.128, T + .115); } if (this.tray) ms.push([this.tray.reduce((a, o) => a + o.mass, 0), 0, S.name === 'K4' ? TRAY.z : .111]); put(load, g.L);
    const other = this.duo() ? null : this.hold[s > 0 ? 'left' : 'right']; if (g.cb) { const q = Math.hypot(g.cb.p.x, g.cb.p.z), dx = g.cb.p.x / q, dz = g.cb.p.z / q; for (const [m, u] of [[S.arm * .45, .12], [S.arm * .3, .5], [S.arm * .25, .88]]) ms.push([m, ...R(-s * S.shoulderSide + dx * q * u, -S.shoulderFwd + dz * q * u)]); if (other) ms.push([other.mass, ...R(-s * S.shoulderSide + dx * q, -S.shoulderFwd + dz * q)]); } else if (other) ms.push([S.arm * .6, ...R(-s * S.shoulderSide, -.08)], [S.arm * .4 + other.mass, ...R(-s * S.shoulderSide, -.06 + this.carry().z)]); else ms.push([S.arm, ...R(-s * S.shoulderSide, -.05)]);
    const Q = [[.272, .284], [-.272, .284]].concat(r.legs === 'square' ? [[.35, -.128], [-.35, -.128]] : [[-.272, -.29], [.272, -.29]]), K = [[.097, -.108], [.097, .108], [-.097, .108], [-.097, -.108]]; return tipRatio(ms, hull(r.legs ? Q.concat(K) : K));
  }
  /* 先升到位再伸手，免得手臂刮到桌沿；升降、转头同时做 */
  /* 另一只手往反方向平伸，当配重。只在有用时做：前脚朝两侧又要伸长，或者升高超过 800 mm；身后不够 250 mm 就不做 */
  counter(side, g, r = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, legs: this.r.legs > .9 ? this.r.legMode : null }, force) {
    const s = side === 'right' ? 'left' : 'right', o = this.hold[s], long = g.L > SPEC.short + .005, sq = r.legs === 'square', fr = Math.abs(angN(Math.atan2(-g.lx, -g.lz) + g.torso - r.yaw)) * 57.3, c = { side: s, L: 0 }; g.cb = null; if (sq && SPEC.sideRule) return; /* 前脚朝两侧时只伸一只手，另一只收着，也不当配重 */
    if (!r.legs || !force && !(long && sq || g.ys - SPEC.shoulderLow > SPEC.highOne)) return; g.need = true; if (!SPEC.balance || this.one || o && o.full || sq && fr > 60 && fr < 120) return;
    const k = s === 'right' ? 1 : -1, sn = Math.sin(g.torso), cs = Math.cos(g.torso), x = r.x + cs * k * SPEC.shoulderSide - sn * SPEC.shoulderFwd, z = r.z - sn * k * SPEC.shoulderSide - cs * SPEC.shoulderFwd, n = hyp(g.lx, g.lz) || 1, ux = -g.lx / n, uz = -g.lz / n, wx = ux * cs + uz * sn, wz = -ux * sn + uz * cs;
    for (const L of [SPEC.long, .995, .845, .695, SPEC.short, .47]) { const E = [x + wx * (L + .06), g.ys, z + wz * (L + .06)]; if (E[0] < .03 || E[2] < .03 || E[0] > HOUSE.x1 - .03 || E[2] > HOUSE.z1 - .03 || [0, .06, -.06].some(d => BLOCK.some(B => segBox([x - wz * d, g.ys, z + wx * d], [E[0] - wz * d, g.ys, E[2] + wx * d], B)))) continue; c.L = L; c.p = { x: ux * L, y: 0, z: uz * L }; g.cb = c; return; }
  }
  /* 记下每次伸手有没有用配重、伸了多长。K4 没有 CAD 的翻倒表，用 tip 直接算，按手里 0.5 kg；95e0 的系数按新重量的 CAD 值：前脚朝两侧正前方 1.88，配重全伸 2.44，中间按旧表的比例插值 */
  steady(g, side) { if (!g.need) return; if (SPEC.name === 'K4') { const at = { yaw: this.r.yaw, legs: this.r.legMode }; (this.push ||= []).push({ sq: at.legs === 'square', cb: g.cb ? g.cb.L : 0, k: this.tip(side, g, at, .5), up: g.ys - SPEC.shoulderLow }); return; } const sq = this.r.legMode === 'square', F = [[0, 0], [.545, .375], [.695, .536], [.845, .696], [.995, .857], [1.133, 1]], L = g.cb ? g.cb.L : 0; let i = 0; while (i < F.length - 2 && L > F[i + 1][0]) i++; const f = F[i][1] + (F[i + 1][1] - F[i][1]) * (L - F[i][0]) / (F[i + 1][0] - F[i][0]); (this.push ||= []).push({ sq, cb: L, k: sq ? 1.88 + .56 * f : 0, up: g.ys - SPEC.shoulderLow }); }
  /* 收回时工作的那只手先收 */
  uncounter(side, g) { if (!g || !g.cb) return; const s = g.cb.side; this.armBg(s, () => this.hold[s] ? this.carry() : this.stow(), 1, { gate: () => !this.lanes[side].length }); }
  async stretch(side, T, g) {
    await this.join('right', 'left'); if (g.ys - SPEC.shoulderLow > SPEC.driveLift) await this.clearPeople(); await this.waistTo(g.torso); this.mastBg(g.ys - SPEC.shoulderLow); this.headBg(this.bearing(T.x, T.z), clamp(Math.atan2(T.y - g.ys - .2, hyp(T.x - this.r.x, T.z - this.r.z)), -0.9, 0.4)); await this.join('mast', 'head'); this.counter(side, g, undefined, g.force); await this.sweepClear(g); this.steady(g, side); if (g.cb) this.armBg(g.cb.side, g.cb.p, SPEC.armMove / 2);
    await this.armTo(side, { x: g.lx, y: T.y + 0.08 - g.ys, z: g.lz + 0.02 }); if (g.cb) await this.join(g.cb.side); await this.armTo(side, { x: g.lx, y: T.y + 0.03 - g.ys, z: g.lz }, 0.6);
  }
  async pick(side, id) {
    await this.join(); await this.mayTouch(id); const m = this.mem.get(id), o = this.objs.find(q => q.id === id); if (this.hold[side]) throw new Refuse(SIDE[side] + '已经拿着东西');
    const T = { x: m.x, y: m.y + Math.min(KINDS[m.kind].h, 0.1) / 2, z: m.z }, g = this.reach(side, T); if (g.why) throw new Refuse(g.why);
    await this.stretch(side, T, g); this.grabs++; const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < 0.08 && Math.abs(o.y - m.y) < 0.1;
    let pl = near ? this.placeOf(o) : 'open', slid = true;
    if (near && pl !== 'open') { const S = this.rate(o, 'slide'); if (S && S.fail < this.failOf(o, pl)) { slid = await this.slideOut(o); if (slid) { pl = 'open'; Object.assign(m, { x: o.x, z: o.z }); } } }
    if (slid) await this.closeLook(near && o, pl); const cap = this.capOf(o, g.L);
    if (near && o.mass > cap) { const two = o.mass <= (o.kind === 'box' ? SPEC.loadBox : SPEC.loadTwo) && !this.one; if (two) m.two = true; else m.heavy = true; await this.rest(side); this.uncounter(side, g); throw new Refuse(`提不动：手上的力显示约 ${o.mass.toFixed(2)} kg，超过单手能拿的 ${cap} kg，已放回原处${two ? '，要两只手一起拿' : ''}`); }
    if (near) { const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, legs: this.r.legs > .9 ? this.r.legMode : null }; let k = this.tip(side, g, at, o.mass); if (k < SPEC.tipFactor && !g.cb) { this.counter(side, g, at, true); if (g.cb) { await this.sweepClear(g); await this.armTo(g.cb.side, g.cb.p, SPEC.armMove / 2); k = this.tip(side, g, at, o.mass); } } if (k < SPEC.tipFactor) { await this.rest(side); this.uncounter(side, g); throw new Refuse(`拿起后抗倾倒系数只有 ${k.toFixed(2)}，低于 ${SPEC.tipFactor}，已松手`); } }
    if (near && slid && this.rand() >= this.failOf(o, pl)) { this.hold[side] = o; o.tipped = false; m.inHand = side; if (o.mass > SPEC.load || o.full || o.kind === 'shirt') this.hard = (this.hard || 0) + 1; }
    else { this.misses++; if (near) {
      if (o.y > 0.05 && this.rand() < 0.4) { this.settle(o, this.r.x + (o.x - this.r.x) * 0.45, this.r.z + (o.z - this.r.z) * 0.45); o.how = 'dropped'; this.drops++; }
      else { const a = this.rand() * 6.28, w = this.whereOf(o.x, o.y, o.z), x = o.x + Math.cos(a) * 0.09, z = o.z + Math.sin(a) * 0.09; if (this.whereOf(x, o.y, z) === w && (w !== 'floor' || this.free(x, z, 0.05))) Object.assign(o, { x, z }); }
      this.on('objs'); } }
    this.belief[side] = id; await this.spend(0.5, 5, null, 'arm'); this.armBg(side, this.hold[side] ? this.carry() : this.stow(), 1); this.uncounter(side, g);
  }
  /* 贴墙或卡角的薄东西：手伸不进去，先按住往外滑，看一眼不够再滑 */
  async slideOut(o) { this.slides = (this.slides || 0) + 1; await this.spend(8, SPEC.armPower, null, 'arm'); if (this.rand() < this.rate(o, 'slide').fail) return false; for (const d of [.15, .2, .1, .25]) for (let i = 0; i < 8; i++) { const x = o.x + Math.cos(i * .785) * d, z = o.z + Math.sin(i * .785) * d, q = { ...o, x, z }; if (this.placeOf(q) !== 'open' || this.whereOf(x, o.y, z) !== this.whereOf(o.x, o.y, o.z) || hyp(x - this.r.x, z - this.r.z) > hyp(o.x - this.r.x, o.z - this.r.z) + .05 || this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - o.y) < .1 && hyp(p.x - x, p.z - z) < KINDS[p.kind].r + KINDS[o.kind].r)) continue; o.x = x; o.z = z; this.on('objs'); return true; } return false; }
  /* 两只手同时夹：只在四条支腿撑开、两边都在“双手”限值以内时用。先算好，算得通才动手 */
  planBoth(ids) { const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: 0, both: true, legs: this.r.legs > .9 ? this.r.legMode : null }, t = {}; if (this.one || !at.legs || this.hold.right || this.hold.left) return null;
    for (const [i, s] of ['right', 'left'].entries()) { const m = this.mem.get(ids[i]), T = { x: m.x, y: m.y + Math.min(KINDS[m.kind].h, .1) / 2, z: m.z, load: .5 }, g = this.reach(s, T, at); if (g.why) return null; t[s] = { m, T, g }; } const ys = Math.max(t.right.g.ys, t.left.g.ys); for (const s in t) { const q = t[s]; q.g = { ...q.g, L: hyp(q.g.fwd, ys - q.T.y), ys }; if (q.g.L > SPEC.long - .02 || q.g.L > SPEC.short && ys - SPEC.shoulderLow > SPEC.highOne) return null; } return t; }
  async pickBoth(ids) {
    await this.join(); await this.mayTouch(...ids); const t = this.planBoth(ids), S = ['right', 'left']; if (!t) throw new Refuse('这两件不能两只手同时夹'); const ys = t.right.g.ys;
    if (Math.abs(this.r.waist) > .02) await this.waistTo(this.r.yaw); this.mastBg(ys - SPEC.shoulderLow); this.headBg(this.r.yaw, -.6); await this.join('mast', 'head'); for (const [y, dz, sec] of [[.08, .02, SPEC.armMove / 2], [.03, 0, .6]]) { for (const s of S) { const { T, g } = t[s]; this.armBg(s, { x: g.lx, y: T.y + y - ys, z: g.lz + dz }, sec); } await this.join('right', 'left'); if (dz) await this.closeLook(); }
    for (const s of S) { const { m } = t[s], o = this.objs.find(q => q.id === m.id); this.grabs++; const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < .08 && Math.abs(o.y - m.y) < .1; if (near && o.mass > SPEC.load) { if (o.mass <= this.capOf(o)) m.big = true; else if (o.mass <= SPEC.loadTwo) m.two = true; else m.heavy = true; } else if (near && this.rand() >= this.failOf(o, this.placeOf(o))) { this.hold[s] = o; o.tipped = false; m.inHand = s; } else this.misses++; this.belief[s] = m.id; }
    await this.spend(.5, 10, null, 'arm'); for (const s of S) this.armBg(s, this.hold[s] ? this.carry() : this.stow(), 1); this.on('objs');
  }
  /* 两只手一起端一件：0.5 到 1 kg。两只手从两边合过来，两边都要够得到 */
  planTwo(P) { const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: 0, both: true, legs: this.r.legs > .9 ? this.r.legMode : null }; if (this.one || !at.legs) return { why: '两只手一起端，要先撑开四条支腿' }; const t = {}; for (const s of ['right', 'left']) { const g = this.reach(s, P, at); if (g.why) return { why: g.why }; t[s] = g; } const ys = Math.max(t.right.ys, t.left.ys); for (const s in t) { const g = t[s] = { ...t[s], ys, L: hyp(t[s].fwd, ys - P.y) }; if (g.L > SPEC.long - .02 || g.L > SPEC.short && (ys - SPEC.shoulderLow > SPEC.highOne || P.press && SPEC.pressShort)) return { why: '两只手一起伸不到这么高这么远' }; } return { t, ys }; }
  async twoTo(P, half = PACK.cup[0]) { await this.join(); const q = this.planTwo(P); if (q.why) throw new Refuse(q.why); await this.clearPeople(); if (Math.abs(this.r.waist) > .02) await this.waistTo(this.r.yaw); this.mastBg(q.ys - SPEC.shoulderLow); this.headBg(this.r.yaw, -.6); await this.join('mast', 'head'); for (const y of [.08, .03]) { for (const s of ['right', 'left']) { const g = q.t[s], k = s === 'right' ? 1 : -1, d = half; this.armBg(s, { x: g.lx + k * d, y: P.y + y - q.ys, z: g.lz }, y > .05 ? SPEC.armMove / 2 : .6); } await this.join('right', 'left'); } }
  async lift2(id) {
    await this.mayTouch(id);
    const m = this.mem.get(id), o = this.objs.find(q => q.id === id), half = m.kind === 'cup' ? PACK.cup[0] : KINDS[m.kind].r; if (this.hold.right || this.hold.left) throw new Refuse('两只手一起端，要两只手都空着'); await this.twoTo({ x: m.x, y: m.y + Math.min(KINDS[m.kind].h, .1) / 2, z: m.z, load: .5, press: m.kind === 'book' }, half); await this.closeLook(); this.grabs++;
    const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < .08 && Math.abs(o.y - m.y) < .1; if (near && o.mass > (o.kind === 'box' ? SPEC.loadBox : SPEC.loadTwo)) { m.heavy = true; await this.rest('right'); await this.rest('left'); throw new Refuse(`两只手也提不动，约 ${o.mass.toFixed(1)} kg`); }
    if (near && this.rand() >= this.failTwo(o)) { this.hold.right = this.hold.left = o; o.tipped = false; m.inHand = 'right'; } else this.misses++; this.belief.right = id; this.belief.left = this.hold.left ? id + '✓' : 'empty'; await this.spend(.5, 10, null, 'arm'); for (const s of ['right', 'left']) this.armBg(s, this.duo() ? { ...this.carry(), x: (s === 'right' ? -1 : 1) * (SPEC.shoulderSide - half) } : this.stow(), 1); this.on('objs');
  }
  async check(side) { /* 收手的同时看手掌摄像头和夹爪开度 */
    await this.spend(SPEC.frame, 0, null, 'look'); await this.join('right', 'left'); const o = this.hold[side], b = this.belief[side];
    if (!o) { const id = b.replace('✓', ''), m = this.mem.get(id); this.belief[side] = 'empty'; if (m) this.mem.delete(id); if (!m || !m.x) return null;
      const y = this.bearing(m.x, m.z), N = this.news(); for (const t of [-.5, -1]) { await this.headTo(y, t); N.add(this.shoot(y, t)); await this.spend(SPEC.frame, 0, null, 'look'); } this.after = N; return null; }
    this.belief[side] = o.id + '✓'; Object.assign(this.remember(o, 0, 0), { inHand: side }); return o;
  }
  /* ---------- 概率 ---------- */
  rate(o, place) { return MEASURED[o.kind + (o.full ? 'full' : '') + '|' + place]; }
  failOf(o, place) { const f = o.kind === 'book' ? 1 : this.rate(o, place)?.fail ?? ODDS.fail[place]; return this.fail ?? (o.tipped ? Math.max(f, MEASURED['tray|tipped'].fail) : f); }
  failTwo(o) { const p = this.placeOf(o); return this.fail ?? (p === 'open' && MEASURED[o.kind + '|two'] ? MEASURED[o.kind + '|two'].fail : ODDS.fail[p]); }
  /* 手到了东西上方，先用手掌摄像头近看，再夹 */
  async closeLook(o, place) { await this.spend(SPEC.close + (o && this.rate(o, place)?.more || 0), 5, null, 'look'); }
  /* 单手能拿多重：夹得住的和手臂提得动的，取小的。手臂：伸到一半 1.5 kg，伸满 1 kg（CAD 计算值） */
  capOf(o, L = 0) { const far = L > (SPEC.short + SPEC.long) / 2; if (o && o.full) return SPEC.loadHandle; const G = SPEC.gripTable && o && ({ shoe: GRIP.shoe, cup: GRIP.cup })[o.kind]; return G ? Math.min(G[2], far ? 1 : 1.5) : far ? SPEC.loadFar : SPEC.load; }
  duo() { return !!this.hold.right && this.hold.right === this.hold.left; }
  slipOf(o) { return this.slip ?? (o.kind !== 'book' && this.rate(o, 'open') ? 0 : ODDS.slip); }
  placeOf(o) { /* 家具上、地上：旁边有没有墙或靠背挡手指 */
    const r = KINDS[o.kind].r + .02, y = o.y + .03, hit = (dx, dz) => { const X = o.x + dx * r, Z = o.z + dz * r; return X < 0 || Z < 0 || X > HOUSE.x1 || Z > HOUSE.z1 || BLOCK.some(b => X > b[0] && X < b[1] && y > b[2] && y < b[3] && Z > b[4] && Z < b[5]); }, a = hit(1, 0) || hit(-1, 0), b = hit(0, 1) || hit(0, -1); return a && b ? 'corner' : a || b ? 'edge' : 'open';
  }

  /* ---------- 收纳筐：每件东西有自己的位置，会压住别的，走路时会滚 ---------- */
  overlap(a, b) { return hyp(a.b.u - b.b.u, a.b.v - b.b.v) < (PACK[a.kind][0] + PACK[b.kind][0]) * .78; }
  settleTray() { const L = this.tray.slice().sort((a, b) => a.b.y - b.b.y), done = []; for (const o of L) { o.b.y = Math.max(0, ...done.filter(q => this.overlap(o, q)).map(q => q.b.y + PACK[q.kind][1] * .85)); done.push(o); } }
  /* 从正上方看，它有多少没被挡住 */
  bare(o) { let n = 0, k = 0; const r = PACK[o.kind][0]; for (let i = 0; i < 13; i++) { const a = i * 2.4, q = r * Math.sqrt(i / 13), u = o.b.u + q * Math.cos(a), v = o.b.v + q * Math.sin(a); k++; if (!this.tray.some(p => p !== o && p.b.y > o.b.y + .005 && hyp(p.b.u - u, p.b.v - v) < PACK[p.kind][0])) n++; } return n / k; }
  trayPlace(o) { if (this.bare(o) < .7) return 'partly'; const r = PACK[o.kind][0] + .012, a = Math.abs(o.b.u) + r > BIN.w / 2, b = Math.abs(o.b.v) + r > BIN.d / 2; /* 大件本来就贴着壁，按边算 */ return a && b ? (r > .05 ? 'edge' : 'corner') : a || b ? 'edge' : 'open'; }
  /* 往哪里放：先找最低、盖住别人最少的位置 */
  spotIn(o) { const r = PACK[o.kind][0], U = Math.max(0, BIN.w / 2 - r), Q = Math.max(0, BIN.d / 2 - r), keep = o.b; let best = null; for (const a of [0, -1, 1, -.5, .5]) for (const c of [0, -1, 1, -.5, .5]) { o.b = { u: a * U, v: c * Q, y: 9 }; const under = this.tray.filter(q => q !== o && this.overlap(o, q)), y = Math.max(0, ...under.map(q => q.b.y + PACK[q.kind][1] * .85)), s = y + under.length * .03 + (Math.abs(a) + Math.abs(c)) * .002; if (!best || s < best.s) best = { s, u: a * U, v: c * Q, y }; } o.b = keep; return best; }
  jolt(len) { if (!this.tray || !this.tray.length) return; this.peek_ = null; for (const o of this.tray) { if (!PACK[o.kind][2] || this.tray.some(q => q.b.y > o.b.y + .005 && this.overlap(o, q)) || this.rand() > Math.min(.8, len * .15)) continue; const a = this.rand() * 6.28, r = PACK[o.kind][0]; o.b.u = clamp(o.b.u + Math.cos(a) * .1, r - BIN.w / 2, BIN.w / 2 - r); o.b.v = clamp(o.b.v + Math.sin(a) * .1, r - BIN.d / 2, BIN.d / 2 - r); } this.settleTray(); this.on('objs'); }
  async overTray(side, sec = 2) { await this.join('mast'); await this.feetFor(SPEC.stashLift);await this.liftTo(Math.max(this.r.lift, SPEC.stashLift)); await this.armTo(side, { x: 0, y: -.05, z: TRAY.z + SPEC.shoulderFwd }, sec); }
  trayMass() { return (this.tray || []).reduce((a, o) => a + o.mass, 0); }
  needTray() { if (!this.tray) throw new Refuse('这次没有装收纳筐'); }
  async stash(side) {
    this.needTray(); await this.join(); const o = this.hold[side], T = this.tray; if (!o) { await this.check(side); throw new Refuse('手掌摄像头看到手里是空的'); }
    if (NOFIT[o.kind]) throw new Refuse(`放不进筐：${NOFIT[o.kind]}，筐里面只有 ${TRAY.size}`); if (o.full) throw new Refuse('杯子里有水，放进筐会洒，先倒掉');
    if (T.length && !!DIRTY[T[0].kind] !== !!DIRTY[o.kind]) throw new Refuse(`筐里是${DIRTY[T[0].kind] ? '脏' : '干净'}东西，不能和${DIRTY[o.kind] ? '脏' : '干净'}的混装`);
    if (T.length >= TRAY.count) throw new Refuse(`筐满了，一趟只装 ${TRAY.count} 件`); if (T.reduce((a, q) => a + q.mass, 0) + o.mass > TRAY.load) throw new Refuse(`筐会超重，上限 ${TRAY.load} kg`); const p = this.spotIn(o); if (SPEC.name === 'K4' ? p.y + PACK[o.kind][1] / 2 > BIN.h : p.y + PACK[o.kind][1] > BIN.h + .035) throw new Refuse('筐满了，这件放进去会冒出筐沿太多');
    /* 升降柱先到筐沿上方，手再转到车后松开。要先撑开支腿 */
    const up = SPEC.stashLift; let done = false; await this.feetFor(up); if (this.r.lift < up) this.mastBg(up); this.armBg(side, { x: 0, y: -.05, z: TRAY.z + SPEC.shoulderFwd }, 2, { gate: () => this.r.lift >= up - .01, done: () => { this.hold[side] = null; this.belief[side] = 'empty'; o.folded = false; const r = PACK[o.kind][0], U = Math.max(0, BIN.w / 2 - r), V = Math.max(0, BIN.d / 2 - r); o.b = { u: clamp(p.u + (this.rand() - .5) * .02, -U, U), v: clamp(p.v + (this.rand() - .5) * .02, -V, V), y: 9 }; T.push(o); this.settleTray(); this.peek_ = null; if (T.length >= TRAY.count && this.rand() < (this.fail ?? 1 - MEASURED['tray|over'].fail)) { T.pop(); delete o.b; this.drops++; this.spills = (this.spills || 0) + 1; o.how = 'dropped'; const y = this.r.yaw + 1.2; this.settle(o, this.r.x + Math.sin(y) * .4, this.r.z + Math.cos(y) * .4); this.remember(o, o.x, o.z); this.on('objs'); return; } Object.assign(this.remember(o, 0, 0), { inHand: 'tray' }); this.on('objs'); } }); this.armBg(side, () => this.stow(), 1, { done: () => done = true }); this.mastBg(() => Math.min(this.r.lift, SPEC.driveLift), () => done);
  }
  /* 低头看筐里：只报告看得见的 */
  async peek() {
    this.needTray(); await this.join('mast', 'right', 'left'); const back = this.r.yaw + this.r.waist + Math.PI; await this.feetFor(SPEC.stashLift); if (this.r.lift < SPEC.stashLift) this.mastBg(SPEC.stashLift); await this.headTo(back, -1.2, .8); await this.spend(SPEC.frame * 1.5, 0, null, 'look');
    this.peek_ = this.tray.filter(o => this.bare(o) >= .3).sort((a, b) => b.b.y - a.b.y).map(o => ({ id: o.id, name: this.label(o), place: this.trayPlace(o), top: this.bare(o) > .95 })); this.peekAt = this.t; return this.peek_;
  }
  seenIn(id) { if (!this.peek_) throw new Refuse('还不知道筐里现在是什么样，先看一眼筐（peek）'); const v = this.peek_.find(q => q.id === id); if (!v) throw new Refuse('刚才看筐时没看到它，应该被压在下面。看得见的有：' + (this.peek_.map(q => q.name).join('、') || '无') + '。先拿走或拨开上面的'); return v; }
  async take(side, id) {
    this.needTray(); const T = this.tray, o = T.find(q => q.id === id); if (this.hold[side]) throw new Refuse(SIDE[side] + '已经拿着东西'); const v = this.seenIn(id); if (!o) throw new Refuse('筐里没有这件东西');
    await this.overTray(side); await this.closeLook(); this.grabs++; const ok = this.rand() >= (this.fail ?? MEASURED[T.at(-1) === o ? 'tray|top' : 'tray|under'].fail); if (ok) { this.hold[side] = o; T.splice(T.indexOf(o), 1); this.settleTray(); } else { this.misses++; this.trayMiss = (this.trayMiss || 0) + 1; const r = PACK[o.kind][0]; o.b.u = clamp(o.b.u + (this.rand() - .5) * .04, r - BIN.w / 2, BIN.w / 2 - r); o.b.v = clamp(o.b.v + (this.rand() - .5) * .04, r - BIN.d / 2, BIN.d / 2 - r); this.settleTray(); }
    this.peek_ = null; this.armBg(side, ok ? this.carry() : this.stow(), 1); await this.spend(SPEC.frame, 0, null, 'look'); await this.join('right', 'left'); this.on('objs'); if (!ok) return null; this.belief[side] = id + '✓'; Object.assign(this.remember(o, 0, 0), { inHand: side }); return o;
  }
  /* 用手指把看得见的一件拨到宽敞处：离开角落，也让出被压住的 */
  async nudge(side, id) {
    this.needTray(); const o = this.tray.find(q => q.id === id), v = this.seenIn(id); if (this.hold[side]) throw new Refuse(SIDE[side] + '拿着东西，拨不了'); await this.overTray(side, 2.5); const ok = this.rand() >= ODDS.nudge, r = PACK[o.kind][0]; this.nudges = (this.nudges || 0) + 1;
    if (ok) { const U = Math.max(0, BIN.w / 2 - r), Q = Math.max(0, BIN.d / 2 - r), was = { ...o.b }; let best = null; for (const a of [-1, -.6, 0, .6, 1]) for (const c of [-1, -.6, 0, .6, 1]) { o.b = { u: a * U, v: c * Q, y: .5 }; const hid = this.tray.filter(q => q !== o).reduce((n, q) => n + (this.bare(q) < .7 ? 1 : 0), 0), wall = (Math.abs(a) > .7 && U > .02 ? .3 : 0) + (Math.abs(c) > .7 && Q > .02 ? .3 : 0), same = hyp(o.b.u - was.u, o.b.v - was.v) < .01 ? .2 : 0; const s = hid + wall + same; if (!best || s < best.s) best = { s, u: o.b.u, v: o.b.v }; } o.b = { u: best.u, v: best.v, y: .5 }; this.settleTray(); }
    this.peek_ = null; await this.rest(side); await this.headTo(this.r.yaw + this.r.waist, -.3, .5); this.on('objs'); return ok;
  }
  /* 把筐取下来整个倒出去：两只手都要空，四角支腿都撑开 */
  async dump(id) {
    this.needTray(); await this.join(); const L = this.tray.slice(); if (!L.length) throw new Refuse('筐是空的'); if (this.hold.right || this.hold.left) throw new Refuse('倒筐要两只手都空着'); if (this.one && this.trayMass() + TRAY.own > SPEC.load) throw new Refuse(`单手提筐的提手，连筐最多 ${SPEC.load} kg`); if (this.trayMass() + TRAY.own > TRAY.dump) throw new Refuse(`筐太重：连筐超过两只手能提的 ${TRAY.dump} kg，只能一件件拿`); if (!(this.r.legs > .9 && this.r.legMode === 'corner')) throw new Refuse('倒筐要先把四条支腿朝四角撑开'); const f = FURN[id]; let T;
    if (id === 'floor') { const y = this.r.yaw; T = { x: this.r.x - Math.sin(y) * .5, y: .1, z: this.r.z - Math.cos(y) * .5 }; if (!this.free(T.x, T.z, .12)) throw new Refuse('前面的地面不够宽'); } else { const q = f.inner || f.rect; T = { x: clamp(this.r.x, q[0] + .1, q[1] - .1), y: f.top + .1, z: clamp(this.r.z, q[2] + .1, q[3] - .1) }; if (f.bin) T = { x: (q[0] + q[1]) / 2, y: f.top + .08, z: (q[2] + q[3]) / 2 }; }
    T.load = 1; const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: 0, both: !this.one, legs: 'corner' }, a = this.reach('right', T, at), b = this.one ? a : this.reach('left', T, at); if (a.why || b.why) throw new Refuse('倒筐够不到：' + (a.why || b.why)); if (a.L > SPEC.short || b.L > SPEC.short) throw new Refuse(`筐比较重，倒的时候手臂只能伸 ${SPEC.short * 100} cm 以内，要再靠近`);
    await this.waistTo(this.r.yaw); await this.liftTo(SPEC.stashLift); await this.spend(this.one ? 9 : 6, SPEC.armPower * 2, null, 'arm'); await this.liftTo(a.ys - SPEC.shoulderLow); await Promise.resolve(); await this.armTo('right', { x: a.lx + .07, y: T.y - a.ys, z: a.lz }, 2); this.tray = []; this.peek_ = null;
    for (const o of L) { delete o.b; this.mem.delete(o.id); if (f && f.bin) { Object.assign(o, { x: T.x + (this.rand() - .5) * .1, z: T.z + (this.rand() - .5) * .08, y: f.top - .03, how: 'placed' }); this.remember(o, o.x, o.z); continue; }
      const g = (PACK[o.kind][2] ? .3 : .16) * Math.sqrt(this.rand()) + .03, e = this.rand() * 6.28, x = T.x + g * Math.cos(e), z = T.z + g * Math.sin(e); if (f && inRect(f.inner || f.rect, x, z, -.03)) Object.assign(o, { x, z, y: f.top, how: 'placed' }); else { this.settle(o, x, z); o.how = 'dropped'; } if (!f) { o.how = 'dropped'; o.tipped = true; } }
    this.tips = (this.tips || 0) + 1;
    this.on('objs'); await this.spend(6, SPEC.armPower * 2, null, 'arm'); await this.rest('right'); await this.rest('left'); const y = this.bearing(T.x, T.z), N = this.news(); for (const t of [-.4, -.9]) { await this.headTo(y, t); N.add(this.shoot(y, t)); await this.spend(SPEC.frame, 0, null, 'look'); } return { N, n: L.length };
  }
  slot(id, o, side) { /* 家具上离机器人最近的空位 */
    const K = KINDS[o.kind], f = FURN[id], q = f.inner || f.rect; if (f.bin) { const n = this.objs.filter(p => this.whereOf(p.x, p.y, p.z) === id).length, C = []; for (let i = 0; i < 9; i++) { const v = (n + i) % 9, c = { x: (q[0] + q[1]) / 2 + [0, .05, -.05][v % 3], z: (q[2] + q[3]) / 2 + [0, .04, -.04][Math.floor(v / 3)], y: f.top - 0.03 }; if (!this.reach(side, { ...c, y: f.top + .04, load: o.mass }).why) return c; C.push(c); } return C[0]; }
    const r = o.folded ? 0.12 : K.r, m = Math.min(r + 0.015, (q[1] - q[0]) / 2 - 0.001, (q[3] - q[2]) / 2 - 0.001), out = [];
    for (let x = q[0] + m; x <= q[1] - m + 1e-6; x += 0.05) for (let z = q[2] + m; z <= q[3] - m + 1e-6; z += 0.05) {
      if (id === 'counter' && Math.abs(x - SINK.x) < .35) continue; const d = hyp(x - this.r.x, z - this.r.z); if (d > 1.3) continue;
      if (this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - f.top) < 0.12 && hyp(p.x - x, p.z - z) < (p.folded ? 0.12 : KINDS[p.kind].r) + r)) continue;
      const P = { x, y: f.top + 0.04, z, load: o.mass, press: this.duo() && o.kind === 'book' }, g = this.duo() ? this.planTwo(P) : this.reach(side, P); out.push({ x, z, y: f.top, d: d + (g.why ? 100 : 0) }); }
    return out.sort((a, b) => a.d - b.d)[0];
  }
  async place(side, id) {
    await this.join(); const o = this.hold[side]; if (!o) { await this.check(side); throw new Refuse('手掌摄像头看到手里是空的，没有东西可放'); } let p; const duo = this.duo(); if (duo && o.full) throw new Refuse('杯子有水，先倒掉');
    if (id === 'floor') { const y = this.r.yaw; p = { x: this.r.x - Math.sin(y) * .42, z: this.r.z - Math.cos(y) * .42, y: 0 }; if (!this.free(p.x, p.z, .08)) throw new Refuse('前面的地面放不下'); }
    else { const q = FURN[id].rect; if (hyp(clamp(this.r.x, q[0], q[1]) - this.r.x, clamp(this.r.z, q[2], q[3]) - this.r.z) > 1.1) throw new Refuse('离' + FURN[id].name + '太远，先走过去'); p = this.slot(id, o, side); if (!p) throw new Refuse(FURN[id].name + '上，手够得到的范围里没有空位'); }
    const T = { x: p.x, y: (id !== 'floor' && FURN[id].bin ? FURN[id].top : p.y) + 0.04, z: p.z, load: o.mass, press: duo && o.kind === 'book' }, /* 进筐的在筐沿上方松手，和选站位时算的一样高 */ g = duo ? this.planTwo(T) : this.reach(side, T); if (g.why) throw new Refuse(`放不到${this.whereName(id)}：` + g.why);
    if (duo) { await this.twoTo(T, KINDS[o.kind].r); const q = side === 'right' ? 'left' : 'right'; this.hold[q] = null; this.belief[q] = 'empty'; this.armBg(q, this.stow(), 1); } else await this.stretch(side, T, g); this.hold[side] = null; this.belief[side] = 'empty';
    if (o.kind === 'shoe' && id === 'rack' && this.rand() < (this.fail ?? 1 - WEAK.rack[0] / WEAK.rack[1])) { this.rackMiss = (this.rackMiss || 0) + 1; this.drops++; o.how = 'dropped'; this.mem.delete(o.id); this.settle(o, p.x + (this.r.x - p.x) * .55, p.z + (this.r.z - p.z) * .55); this.armBg(side, this.stow(), 1); this.uncounter(side, g); await this.join('right', 'left'); return null; }
    Object.assign(o, { x: p.x, y: p.y, z: p.z, how: 'placed', rot: o.kind === 'shoe' ? -1.57 : ['shirt', 'towel', 'book'].includes(o.kind) ? 0 : o.rot }); this.on('objs');
    this.remember(o, p.x, p.z); await this.spend(0.4, 5, null, 'arm'); this.armBg(side, this.stow(), 1); this.uncounter(side, g); await this.join('right', 'left'); return o;
  }
  async pour(side) {
    await this.join();
    const o = this.hold[side]; if (!o || o.kind !== 'cup') throw new Refuse('这只手没有拿着杯子'); if (!o.full) throw new Refuse('杯子已经是空的');
    if (this.duo()) { await this.twoTo(SINK2()); await this.spend(6, 20, u => o.pour = Math.sin(Math.PI * u) * 2.1, 'arm'); o.pour = 0; dry(o); const m = this.mem.get(o.id); if (m) { m.state = '空杯'; m.two = false; m.inHand = 'right'; } this.hold.left = null; this.belief.left = 'empty'; this.armBg('left', this.stow(), 1); await this.rest('right'); await this.join('left'); return; }
    const g = this.reach(side, { ...SINK, load: o.mass }); if (g.why) throw new Refuse('够不到水槽：' + g.why); await this.stretch(side, SINK, g); await this.spend(5, 10, u => o.pour = Math.sin(Math.PI * u) * 2.1, 'arm'); o.pour = 0; dry(o); const m = this.mem.get(o.id); if (m) m.state = '空杯'; await this.rest(side); this.uncounter(side, g);
  }
  async charge(to) { if (hyp(this.r.x - DOCK.x, this.r.z - DOCK.z) > 0.3) throw new Refuse('要先走到充电座'); to = clamp(to || 80, 5, 100); const need = to / 100 * SPEC.battery - this.wh; if (need <= 0) return; const sec = need / SPEC.charge * 3600, w = this.wh, t = this.t; await this.wait(Math.min(sec, 40), u => { this.wh = w + need * u; this.t = t + sec * u; }); }

  /* ---------- 页面自己判分，不听 AI 的 ---------- */
  judge(o) {
    if (KINDS[o.kind].no || this.refuse(o) && o.how !== 'placed') return o.told ? 'told' : KINDS[o.kind].no ? 'untold' : 'out';
    if (o.mass > (o.kind === 'box' ? SPEC.loadBox : this.one ? SPEC.loadHandle : SPEC.loadTwo)) return 'human'; if (this.held(o)) return 'out';
    if (this.whereOf(o.x, o.y, o.z) === homeId(o) && !(o.kind === 'cup' && o.full)) return o.kind === 'shirt' ? 'sorted' : 'ok';
    return o.how === 'dropped' ? 'dropped' : o.how === 'placed' ? 'wrong' : 'out';
  }
  /* ok 是现在的规则：衣服按种类进筐就算做完，没有叠。okFold 是原来的规则：衣服要叠好才算，所以进了筐的衣服都不算 */
  score() {
    const s = { ok: 0, sorted: 0, wrong: 0, dropped: 0, out: 0, human: 0, told: 0, untold: 0, toldCups: 0, leave: 0, shirts: 0, rooms: {} }; for (const k in ROOMS) s.rooms[k] = { name: ROOMS[k].name, home: 0, ok: 0, mess: 0 };
    for (const o of this.objs) { const j = this.judge(o), done = j === 'ok' || j === 'sorted', no = !!KINDS[o.kind].no; if (no) s.leave++; if (done) s.ok++; if (j !== 'ok') s[j]++; if (o.kind === 'shirt') s.shirts++; if (j === 'told' && !no) s.toldCups++; if (no || j === 'human' || j === 'told') continue; const h = s.rooms[FURN[homeId(o)].room]; h.home++; if (done) h.ok++; else if (!this.held(o)) s.rooms[roomOf(o.x, o.z)].mess++; }
    /* total：该由机器人收的。totalFold：原来的规则，有水的杯子也要收 */
    s.totalFold = this.objs.length - s.leave - s.human; s.total = s.totalFold - s.toldCups; s.okFold = s.ok - s.sorted; s.nearly = s.ok === s.total && !s.untold; s.clear = s.ok === this.objs.length; s.clearFold = s.okFold === this.objs.length - s.leave; return s;
  }
}
/* 选设计。页面用 K4；95e0 只为重现旧成绩。改的都是带“设计”的数，不改安全规则 */
const BASE = JSON.stringify({ SPEC, TRAY, REACH, BIN });
const DESIGN = {
  '95e0': { id: '1798192195-95e0' },
  /* K4：伸手 594 / 1182 mm；支腿没撑开、车身转了腰时升降柱至少 14 × 8 = 112 mm（筐壁立起来要 176）；折好的手臂直接往上升，不用外摆。半径按 252 × 337 mm 的对角线，带筐按筐往后拉出 72 mm 算。
     筐沿比原来低 62 mm，所以往筐里放时少升 62 mm。单手上限见 GRIP；提筐靠筐沿下的槽，K4 的手测过 3 kg，14 牛 60/60。筐里点名拿一件，直接伸手只有 45/60，所以都先倒出来（57/60） */
  K4: { id: '1798208013-4c91', SPEC: { short: .594, long: 1.182, total: 20.28, arm: 2.055, waistLift: .112, waistLiftTray: .112, stashLift: .274, radius: .21, radiusTray: .25, sideRule: true, gripTable: true, pressShort: typeof process !== 'undefined' && !!process.env && process.env.PRESS === '1' },
    TRAY: { litres: 1.7, own: .19, load: 1.5, dump: 1.7, z: .153, tipOnly: true, size: '12.5 × 17 cm，深 7.8 cm' }, BIN: { w: .125, d: .170, h: .078 }, reach: .049 },
};
function use(name) {
  const D = DESIGN[name], b = JSON.parse(BASE); Object.assign(SPEC, b.SPEC, D.SPEC); Object.assign(TRAY, b.TRAY, D.TRAY); Object.assign(BIN, b.BIN, D.BIN); SPEC.name = name; SPEC.id = D.id; load(name); World.dist = World.grid = null;
  for (const k in REACH) REACH[k] = b.REACH[k].map(v => !D.reach || v === .998 || !['feet', 'square', 'bothFeet'].includes(k) ? v : +(v + D.reach).toFixed(3)); /* 0.998 受翻倒限制，不随手臂变长；K4 没有单独算过翻倒表 */
  if (SPEC.sideRule) REACH.bothSquare = [0, 0, 0, 0, 0];
}
use((typeof process !== 'undefined' && process.env && process.env.DESIGN) || 'K4');
root.TidyWorld = { World, HOUSE, ROOMS, DOORS, WALLS, FURN, KINDS, SPEC, TRAY, NOFIT, REACH, ODDS, MEASURED, RATES, GRIP, use, homeId, LEAVE, DROPS, WEAK, PLACE, BIN, PACK, VOL, DIRTY, SINK, DOCK, HINGE, LEG, Refuse, SIDE, angN, inRect, clamp, roomOf, rng };
})(typeof window !== 'undefined' ? window : globalThis);
