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
/* 瓶子：随机房子里没有，可以手动加。超过 0.5 kg 只能托着瓶口的环拿：夹瓶身的话，一断电就滑掉 */
Object.defineProperty(KINDS, 'bottle', { value: K_('瓶子', 'counter', .044, .3, [.5, 1.55], '放到厨房台面。托着瓶口的环拿，不夹瓶身'), enumerable: false });
const DRINK = '杯子里有水，机器人没有测温的传感器，分不出烫不烫';

/* 衣服按种类进不同的筐，别的东西每类一个家 */
const homeId = o => { const K = KINDS[o.kind]; return K.sorts ? K.sorts[o.sort || 'top'][1] : K.home; };

/* 机器人数据：来自 2026-12-25 保存的模型，下面先写 1798192195-95e0，再由 use() 换成 K4；摄像头和速度是假设 */
const SPEC = {
  shoulderLow: 0.245, lift: 1.096, shoulderSide: 0.099, shoulderFwd: 0.06,
  short: 0.545, long: 1.133, load: 0.5, loadFar: 0.5, loadHandle: 0.55, loadTwo: 1.0, loadBox: 1.0, swing: 0, close: 3, tipFactor: 1.5, total: 20.4, highOne: 0.8, soft: 0.04, softZone: 0.06, clearOf: 1.5, arm: 1.968,
  camLow: 0.475, camRate: 1, noLegs: false, noWaist: false, noTray: false, fovH: 78, fovV: 50, range: 6, rangeSmall: 3.6,
  drive: 0.6, fast: 0.6, slow: 0.3, door: 0.3, people: 0.3, peopleHigh: 0.15, peopleAt: 1.5, stopAt: 0.5, balance: true, accel: 0.98, sill: 0.1, turn: 60, shot: 0.2, scan: 0.7, mast: 0.16, mastOut: 0.08, mastN: 187, driveLift: 0.16, driveLiftFlat: 0.16, feetRule: true, waistLift: 0.208, waistLiftTray: 0.272, stashLift: 0.336, radiusTray: 0.225, loadShort: 0.5, legs: 4, armMove: 3, armShort: 0.8, armFull: 0.5, armPeople: 0.25, armRule: true, frame: 0.8, sideRule: false, gripTable: false, pressShort: false, bookEdge: false, mastDown: 9, foldRate: 0, sideNm: 14, armCap: [1.5, 1.5, 1],
  standby: 15, battery: 130, charge: 90, armPower: 30, radius: 0.2,
};
/* 可拆收纳筐，95e0：内部约 137 × 146 × 140 mm。书要斜着放，鞋放不进去 */
const TRAY = { litres: 2.8, count: 3, own: .25, load: .75, dump: 1, z: .141, tipOnly: false, roll: 0, stay: 0, size: '14 × 15 cm，深 14 cm' }, NOFIT = { shoe: '鞋长约 24 cm', box: '纸箱太大', bottle: '瓶子太高', book: '书要两只手端' };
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
  /* K5 的手。book|near/mid/far：把书拖到桌边露出约 43 mm，再用一只手 14 牛夹住；按书离桌边 150、250、400 mm 分。没成的是手指推不动的书，再试也不行。瓶子是托着瓶口的环，1 kg，断电也不掉 */
  K5: { 'cup|open': [60, 60, .3, 'K3'], 'cupfull|open': [116, 120, 0, 'K5'], 'toy|open': [60, 60, 0, 'K3'], 'sock|open': [60, 60, .3, '95e0'], 'shoe|open': [360, 360, 0, 'K5'], 'phone|open': [60, 60, 0, 'K5'], 'shirt|open': [56, 60, 3, 'K5'], 'towel|open': [59, 60, .3, '95e0'], 'book|open': [0, 60, 0, '95e0'], 'book|two': [58, 60, 0, 'K4'], 'phone|slide': [56, 60, 0, 'K5'],
    'book|near': [116, 120, 0, 'K5'], 'book|mid': [48, 52, 0, 'K5'], 'book|far': [56, 60, 0, 'K5'], 'bottle|open': [60, 60, 0, 'K5'], 'tray|top': [45, 60, 0, 'K4'], 'tray|tipped': [59, 60, 0, 'K5'], 'tray|over': [59, 60, 0, 'K5'] },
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
const BIN = { w: .137, d: .146, h: .140 }, PACK = { cup: [.04, .09], litter: [.03, .05, 1], shirt: [.06, .09], phone: [.04, .015], book: [.05, .15], toy: [.045, .12], towel: [.058, .08], sock: [.035, .04], paste: [.032, .035, 1], fruit: [.038, .075, 1], bottle: [.044, .3], shoe: [.05, .24], box: [.1, .14] };
const HINGE = [0.1195, 0.128], LEG = 0.23, SQ = 110; /* 前脚朝两侧其实是 110°：正侧 90° 时脚够不到地 */

const hyp = Math.hypot, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const angN = a => Math.atan2(Math.sin(a), Math.cos(a));
const inRect = (r, x, z, m = 0) => x >= r[0] - m && x <= r[1] + m && z >= r[2] - m && z <= r[3] + m;
/* 到矩形的真实距离是否小于 m（转角处按圆角算） */
const near = (r, x, z, m) => { const a = Math.max(r[0] - x, 0, x - r[1]), b = Math.max(r[2] - z, 0, z - r[3]); return a * a + b * b < m * m || !a && !b; };
const roomOf = (x, z) => Object.keys(ROOMS).find(k => ROOMS[k].rects.some(r => inRect(r, x, z))) || 'living';
const FL = Object.entries(FURN), BLOCK = FL.flatMap(([k, f]) => f.parts.map(p => Object.assign(p.slice(), { who: f.name })))
  .concat(WALLS.map(w => Object.assign([w[0], w[1], 0, 2.4, w[2], w[3]], { who: '墙' })));
/* 画出来有、以前没算进障碍的东西：椅子、电视柜、绿植；还有桌腿床腿、淋浴玻璃。椅子、电视柜、绿植走路也要绕开 */
const EXTRA = [[[8.8, 9.2, .41, .45, 2.78, 3.18], '餐椅'], [[9.5, 9.9, .41, .45, 2.78, 3.18], '餐椅'], [[6.6, 8.2, .22, .28, 8.25, 8.55], '电视柜'], [[3.76, 4.04, 0, .65, .21, .49], '绿植'], [[11.06, 11.34, 0, .65, 8.06, 8.34], '绿植']].map(([b, who]) => Object.assign(b, { who }));
const posts = (k, h, s) => { const q = FURN[k].rect, L = []; for (const x of [q[0] + s, q[1] - s]) for (const z of [q[2] + s, q[3] - s]) L.push(Object.assign([x - s / 2, x + s / 2, 0, h, z - s / 2, z + s / 2], { who: FURN[k].name + '的腿' })); return L; };
const POSTS = [...posts('bed', .2, .07), ...posts('desk', .7, .045), ...posts('table', .71, .05), ...posts('coffee', .36, .04), ...posts('towels', 1.08, .025)];
const SOLID = FL.flatMap(([, f]) => f.parts.map(p => Object.assign(p.slice(), { who: f.name, bin: f.bin }))).concat(WALLS.map(w => Object.assign([w[0], w[1], 0, 2.4, w[2], w[3]], { who: '墙' })), [[-.2, 0, 0, 2.4, -.2, 8.8], [11.6, 11.8, 0, 2.4, -.2, 8.8], [-.2, 11.8, 0, 2.4, -.2, 0], [-.2, 11.8, 0, 2.4, 8.6, 8.8]].map(b => Object.assign(b, { who: '墙' })), EXTRA, POSTS,
  [[5.75, 6.55, .06, 1.55, .94, .96], [5.74, 5.76, .06, 1.55, .05, .95]].map(b => Object.assign(b, { who: '淋浴玻璃' })));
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
/* ---------- 手臂：真实的关节、长度和外壳。规划、安全检查、页面画图都只用这一份 ----------
   尺寸来自 K4 的装配文件（1798208013-4c91）。关节：肩俯仰 p、外展 s、肘 e（只能往上弯）、腕 w、上臂加长 u、前臂加长 f。
   肘没有“绕肩和手的连线转”这个关节，所以越过床沿只能靠抬高、伸直、弯腕、外展。坐标原点在肩轴，x 向右，y 向上，z 向后 */
const ARM = { hinge: .042, up: .195, off: .022, fore: .2258, foff: .018, hand: .131, tip: .157, ext: .294, sh: [.099, .06],
  lim: { p: [-190, 120], s: [-20, 90], e: [0, 162], w: [-80, 80] },
  /* 外壳半径：上臂 36×40，肘 54 宽，肘电机往内侧伸 48，前臂 28×32，腕叉 62 宽，手掌 56×50，手指 */
  R: { upper: .02, elbow: .024, motor: .02, fore: .018, wrist: .024, palm: .027, finger: .014 } };
const RAD = Math.PI / 180, QK = ['p', 's', 'e', 'w', 'u', 'f'];
const STOW = { p: -160, s: 0, e: 160, w: 70, u: 0, f: 0 };
/* 返回各点：H 外展轴，A 上臂末端，E 肘轴，Q 肘电机内端，K 前臂起点，W 腕轴，J 手掌起点，P 手掌末端，G 夹点，T 指尖；C 手的方向，M 与手垂直、在手臂平面内 */
function armFK(q, sg) {
  if (ARM.yaw) return yawFK(q, sg);
  const sp = Math.sin(q.p * RAD), cp = Math.cos(q.p * RAD), ss = Math.sin(q.s * RAD), cs = Math.cos(q.s * RAD), F = [0, sp, -cp], N = [0, cp, sp], A = [sg * ss, cs * F[1], cs * F[2]], k = ARM;
  const at = (a, n) => [a * A[0], k.hinge * F[1] + a * A[1] + n * N[1], k.hinge * F[2] + a * A[2] + n * N[2]], se = Math.sin(q.e * RAD), ce = Math.cos(q.e * RAD), so = Math.sin((q.e + q.w) * RAD), co = Math.cos((q.e + q.w) * RAD);
  const a1 = k.up + q.u, L = k.fore + q.f, wa = a1 + L * ce + k.foff * se, wn = k.off + L * se - k.foff * ce, on = d => at(wa + d * co, wn + d * so), I = [-sg * cs, ss * F[1] * 1, ss * F[2] * 1];
  const E = at(a1, k.off); return { S: [0, 0, 0], H: at(0, 0), A: at(a1 - .03, 0), E, Q: [E[0] + I[0] * .045, E[1] + I[1] * .045, E[2] + I[2] * .045], K: at(a1 + .03 * ce + k.foff * se, k.off + .03 * se - k.foff * ce), W: on(0), J: on(.035), P: on(.062), G: on(k.hand), T: on(k.tip), I, C: [co * A[0], co * A[1] + so * N[1], co * A[2] + so * N[2]], M: [-so * A[0], -so * A[1] + co * N[1], -so * A[2] + co * N[2]] };
}
/* 多关节手臂（V7）：先绕竖直轴左右转 s（向外为正），再抬肩 p（平伸为 0，朝上 90），弯肘 e（负数是肘在上、小臂往下折），弯腕 w。手掌自己还能转；小臂也能转，这里没算进去。没有伸缩 */
function yawFK(q, sg) {
  const k = ARM, ss = Math.sin(q.s * RAD), cs = Math.cos(q.s * RAD), D = [sg * ss, -cs], dir = t => [D[0] * Math.cos(t), Math.sin(t), D[1] * Math.cos(t)], add = (a, d, m) => [a[0] + d[0] * m, a[1] + d[1] * m, a[2] + d[2] * m];
  const F = dir(q.p * RAD), L = dir((q.p + q.e) * RAD), t = (q.p + q.e + q.w) * RAD, C = dir(t), M = [-D[0] * Math.sin(t), Math.cos(t), -D[1] * Math.sin(t)], I = [-sg * cs, 0, -ss], S = [k.fwd * D[0], 0, k.fwd * D[1]], E = add(S, F, k.up), W = add(E, L, k.fore); /* 抬肩的轴在转底座的轴前面 fwd，手臂才能朝下伸而不撞自己的底座 */
  return { S, H: S, A: add(S, F, k.up - .03), E, Q: add(E, I, k.qo), K: add(E, L, .03), W, J: add(W, C, .035), P: add(W, C, .062), G: add(W, C, k.hand), T: add(W, C, k.tip), I, C, M };
}
/* 反解：在过肩的竖直平面里，夹点离肩水平 r、高 y。手的朝向每 10 度试一次，肘在上、在下都试 */
function yawIK(r, y) { const k = ARM, out = [], N = a => { a %= 360; return a > 180 ? a - 360 : a < -180 ? a + 360 : a; }; for (let o = -150; o <= 18; o += 7) { const u = r - k.fwd - k.hand * Math.cos(o * RAD), v = y - k.hand * Math.sin(o * RAD), d2 = u * u + v * v, c = (d2 - k.up * k.up - k.fore * k.fore) / (2 * k.up * k.fore); if (c < -1 || c > 1) continue; for (const g of [-1, 1]) { const e = g * Math.acos(c) / RAD, a = Math.atan2(v, u) - Math.atan2(k.fore * Math.sin(e * RAD), k.up + k.fore * Math.cos(e * RAD)); let p = N(a / RAD); if (p < k.lim.p[0]) p += 360; const w = N(o - p - e); if (p > k.lim.p[1] || e < k.lim.e[0] || e > k.lim.e[1] || w < k.lim.w[0] || w > k.lim.w[1]) continue; out.push({ p, s: 0, e, w, u: 0, f: 0 }); } } return out; }
/* 反解：夹点到 (x,y,z)，两段一共可以加长 max。返回所有离散解 */
function armIK(x, y, z, sg, max = 0, fine = 0) {
  const k = ARM, X = sg * x, R2 = y * y + z * z, out = [], el = Math.atan2(y, -z), Es = fine ? [0, 6, 12, 20, 30, 40, 52, 64, 78, 92, 106, 120, 135, 150, 162] : [0, 12, 28, 48, 70, 95, 120, 150];
  const got = (a, n, e, om, u, f) => { const c2 = a * a - X * X; if (c2 < 0) return 9; return (k.hinge + Math.sign(a) * Math.sqrt(c2)) ** 2 + n * n - R2; };
  const push = (a, n, e, om, u, f) => { const w = om - e; if (Math.abs(w) > 80.001 || Math.abs(got(a, n)) > .001) return; const s = Math.asin(clamp(X / a, -1, 1)) / RAD; if (s < k.lim.s[0] || s > k.lim.s[1]) return; let p = (el - Math.atan2(n, k.hinge + Math.sign(a) * Math.sqrt(Math.max(0, a * a - X * X)))) / RAD; while (p > 120) p -= 360; while (p < -190) p += 360; if (p > 120) return; out.push({ p, s, e, w, u, f }); };
  const AN = (e, om, u, f) => { const E = e * RAD, O = om * RAD, L = k.fore + f; return [k.up + u + L * Math.cos(E) + k.foff * Math.sin(E) + k.hand * Math.cos(O), k.off + L * Math.sin(E) - k.foff * Math.cos(E) + k.hand * Math.sin(O)]; };
  /* 不加长：对每个腕角，扫肘角找根 */
  for (let w = -80; w <= 80; w += fine ? 10 : 20) { let pv = null, pe = 0; for (let e = 0; e <= 162; e += 9) { const [a, n] = AN(e, e + w, 0, 0), v = Math.abs(a) < Math.abs(X) ? null : got(a, n); if (pv != null && v != null && pv * v <= 0) { let lo = pe, hi = e, vl = pv; for (let i = 0; i < 14; i++) { const m = (lo + hi) / 2, [a, n] = AN(m, m + w, 0, 0), vm = got(a, n); if (vl * vm <= 0) hi = m; else { lo = m; vl = vm; } } const m = (lo + hi) / 2, q = AN(m, m + w, 0, 0); push(q[0], q[1], m, m + w, 0, 0); } pv = v; pe = e; } }
  if (max > .001) for (const e of Es) for (let w = -80; w <= 80; w += fine ? 10 : 20) for (const kk of [.5, 1, 0]) { const mx = Math.min(max, kk === .5 ? 2 * k.ext : k.ext), v = t => { const [a, n] = AN(e, e + w, t * kk, t * (1 - kk)); return Math.abs(a) < Math.abs(X) ? -1 : got(a, n); }; let lo = 0, hi = mx, vl = v(0), vh = v(mx); if (vl * vh > 0) continue; for (let i = 0; i < 16; i++) { const m = (lo + hi) / 2, vm = v(m); if (vl * vm <= 0) hi = m; else { lo = m; vl = vm; } } const t = (lo + hi) / 2, [a, n] = AN(e, e + w, t * kk, t * (1 - kk)); push(a, n, e, e + w, t * kk, t * (1 - kk)); }
  return out;
}
/* 手里东西的外形：胶囊 [半径, 半长, 1=在手臂平面里横着，2=和手臂平面垂直]。软的布只算手里攥着的一团，垂下来的部分不算（布碰到家具会让开） */
const HELD = { cup: [.042, 0], shoe: [.045, .075, 1], litter: [.028, 0], shirt: [.03, 0], towel: [.025, 0], sock: [.02, 0], phone: [.012, .06, 2], book: [.02, .085, 1], toy: [.045, 0], paste: [.018, .045, 2], fruit: [.036, 0], box: [.065, 0], bottle: [.04, 0] };
/* 一只手臂的外壳：[名字, 起点, 终点, 半径]，坐标同 armFK */
function armShell(q, sg, kind) {
  const P = armFK(q, sg), R = ARM.R, L = [['上臂', P.H, P.A, R.upper], ['手肘', P.E, P.E, R.elbow], ['手肘', P.E, P.Q, R.motor], ['前臂', P.K, P.W, R.fore], ['手腕', P.W, P.W, R.wrist], ['手掌', P.J, P.P, R.palm], ['手指', P.P, P.T, R.finger]], h = kind && HELD[kind];
  if (h) { const D = h[2] === 2 ? P.I : h[2] ? P.M : P.C, a = P.G; L.push(['手里的东西', a.map((v, i) => v + D[i] * h[1]), a.map((v, i) => v - D[i] * h[1]), h[0]]); } L.P = P; return L;
}
/* 点到盒子的带符号距离，盒子 [x0,x1,y0,y1,z0,z1] */
function boxDist(x, y, z, b) { const dx = Math.max(b[0] - x, x - b[1]), dy = Math.max(b[2] - y, y - b[3]), dz = Math.max(b[4] - z, z - b[5]); if (dx <= 0 && dy <= 0 && dz <= 0) return Math.max(dx, dy, dz); const a = Math.max(dx, 0), c = Math.max(dy, 0), d = Math.max(dz, 0); return Math.sqrt(a * a + c * c + d * d); }
/* 自己的车身、筐（随车转），躯干、头（随腰转，以肩高为准） */
const SELF = { base: [[-.098, .098, 0, .1, -.16, .16], [-.078, .078, .1, .214, -.144, .144]], tray: [-.077, .077, .206, .298, .064, .17], torso: [[-.078, .078, -.049, .023, -.092, .06], [-.044, .044, .03, .125, 0, .06]] };
/* 升降柱，和装在柱顶的头（只有 V6；K4 的头在 torso 里）。高度以地面为准 */
const mastBoxes = lift => { const m = SELF.mast; if (!m) return ARM.yaw ? SPEC.lift ? [[-.035, .035, .11, SPEC.shoulderLow + lift - .11, -.075, -.005]] : [] : [[-.036, .036, .2, SPEC.shoulderLow + lift, -.036, .036]]; const t = m.top + lift / 2; return [[-m.w, m.w, .1, t, -m.back, m.front], [-m.head[0], m.head[0], t, t + m.head[1], -m.head[2], m.head[2]]]; };
/* 手臂平时的样子：折在头两侧、朝上，离车身中心最远 0.18 米，低头伸手时从上面过去。STOW 是收纳时的样子 */
const UP = { p: 80, s: 0, e: 135, w: 80, u: 0, f: 0 }, qMix = (a, b, t) => ({ p: a.p + (b.p - a.p) * t, s: a.s + (b.s - a.s) * t, e: a.e + (b.e - a.e) * t, w: a.w + (b.w - a.w) * t, u: a.u + (b.u - a.u) * t, f: a.f + (b.f - a.f) * t });
/* 从 a 到 b 手和肘大约要走多远 */
const qGap = (a, b) => Math.hypot(a.p - b.p, a.s - b.s) * RAD * (.6 + Math.max(a.u + a.f, b.u + b.f)) + Math.abs(a.e - b.e) * RAD * (.36 + Math.max(a.f, b.f)) + Math.abs(a.w - b.w) * RAD * .16 + Math.abs(a.u - b.u) + Math.abs(a.f - b.f);
const IKT = new Map();
/* 反解按 (向外, 到肩轴的距离) 每 8 mm 存一次，挑中以后再修到准 */
function ikTable(X, R, long) { const a = Math.round(X / .008), b = Math.round(R / .008), k = (long ? 1e8 : 0) + (a + 500) * 1000 + b; let v = IKT.get(k); if (!v) { if (IKT.size > 60000) IKT.clear(); v = armIK(a * .008, 0, -b * .008, 1, long ? 2 * ARM.ext : 0); IKT.set(k, v); } return v; }
function qRefine(q, G, sg) { q = { ...q }; const V = q.u + q.f > .02 ? ['p', 's', q.u >= q.f ? 'u' : 'f'] : ['p', 's', 'e'], H = { p: .5, s: .5, e: .5, u: .003, f: .003 }; for (let n = 0; n < 6; n++) { const g = armFK(q, sg).G, d = [G[0] - g[0], G[1] - g[1], G[2] - g[2]]; if (hyp(...d) < .0008) return ok(q); const J = V.map(k => { const h = armFK({ ...q, [k]: q[k] + H[k] }, sg).G; return [(h[0] - g[0]) / H[k], (h[1] - g[1]) / H[k], (h[2] - g[2]) / H[k]]; }), D = (a, b, c) => a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]), T = D(...J); if (Math.abs(T) < 1e-12) return null; const x = [D(d, J[1], J[2]) / T, D(J[0], d, J[2]) / T, D(J[0], J[1], d) / T]; V.forEach((k, i) => q[k] += clamp(x[i], k < 'g' && k !== 'f' || k === 'p' || k === 's' ? -8 : -.05, k < 'g' && k !== 'f' || k === 'p' || k === 's' ? 8 : .05)); } return null;
  function ok(q) { const L = ARM.lim; return q.p >= L.p[0] && q.p <= L.p[1] && q.s >= L.s[0] - 1e-6 && q.s <= L.s[1] + 1e-6 && q.e >= L.e[0] && q.e <= L.e[1] && q.u >= -1e-6 && q.f >= -1e-6 && q.u <= ARM.ext && q.f <= ARM.ext ? { ...q, u: Math.max(0, q.u), f: Math.max(0, q.f) } : null; } }

/* 点到线段的距离 */
const segDist = (x, y, z, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], l = dx * dx + dy * dy + dz * dz, u = l ? clamp(((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / l, 0, 1) : 0; return hyp(x - a[0] - dx * u, y - a[1] - dy * u, z - a[2] - dz * u); };
/* 拿着某类东西时，离车身中心最近、又不碰自己的折叠姿势。只算一次 */
const CARRY = {}, GIRTH = {};
function selfPen(q, kind) { let w = -9; const Y = SPEC.shoulderLow; for (const [n, a, b, R] of armShell(q, 1, kind)) { const m = Math.max(1, Math.ceil(hyp(a[0] - b[0], a[1] - b[1], a[2] - b[2]) / .03)); for (let i = 0; i <= m; i++) { const u = i / m, x = a[0] + (b[0] - a[0]) * u + ARM.sh[0], y = a[1] + (b[1] - a[1]) * u, z = a[2] + (b[2] - a[2]) * u - ARM.sh[1]; for (const B of SELF.torso) w = Math.max(w, R - boxDist(x, y, z, B)); for (const B of SPEC.noTray ? SELF.base : [...SELF.base, SELF.tray]) w = Math.max(w, R - boxDist(x, y + Y, z, B)); if (n !== '上臂' || SELF.mast) for (const v of SELF.mast ? [0, .1, .2, .35, .5, .7, SPEC.lift] : [0]) for (const B of mastBoxes(v)) w = Math.max(w, R - boxDist(x, y + Y + v, z, B)); w = Math.max(w, R - y - Y, R - x + .004); } } return w; }
const outOf = (q, kind) => { let m = 0; for (const [, a, b, R] of armShell(q, 1, kind)) for (const p of [a, b]) m = Math.max(m, hyp(p[0] + ARM.sh[0], p[2] - ARM.sh[1]) + R); return m; };
function carryFor(kind) { let best = null; if (ARM.yaw) { const L = ARM.lim; for (const down of [true, false]) { for (let p = 0; p <= L.p[1]; p += 5) for (let s = 0; s <= (kind === 'shoe' ? 160 : 40); s += 20) for (let e = L.e[0]; e <= -40; e += 5) for (let w = L.w[0]; w <= L.w[1]; w += 15) { /* 肘一直朝同一边弯：换边要先把手臂伸直，又慢又占地方 */ const q = { p, s, e, w, u: 0, f: 0 }, P = yawFK(q, 1); if (down && P.C[1] > -.7 || P.G[1] + SPEC.shoulderLow < .16) continue; const c = outOf(q, kind) + Math.max(0, P.E[1] - .3) * .1 + Math.max(0, P.G[1] - .1) * .3 + s * .0006; if (best && c >= best.c || selfPen(q, kind) > -.003) continue; best = { c, q }; } if (best) return best.q; } return UP; } for (const down of [true, false]) { for (let p = 0; p <= 120; p += 10) for (let s = 0; s <= 20; s += 5) for (let e = 0; e <= 162; e += 9) for (let w = -80; w <= 80; w += 10) { const q = { p, s, e, w, u: 0, f: 0 }, P = armFK(q, 1); if (down && P.C[1] > -.7) continue; const c = outOf(q, kind) + Math.max(0, P.G[1] - .25) * .3 + s * .0003; if (best && c >= best.c || selfPen(q, kind) > -.003) continue; best = { c, q }; } if (best) return best.q; } return UP; }
function duoFor() { let best = null; for (let p = -40; p <= ARM.lim.p[1]; p += 5) for (let e = ARM.lim.e[0]; e <= (ARM.yaw ? -40 : ARM.lim.e[1]); e += 9) for (let w = ARM.lim.w[0]; w <= ARM.lim.w[1]; w += 10) { const q = { p, s: 0, e, w, u: 0, f: 0 }, P = armFK(q, 1), G = [0, P.G[1], P.G[2] - ARM.sh[1]]; const c = Math.max(outOf(q, null), Math.abs(G[2]) + .1) + Math.max(0, G[1] - .3) * .3; if (best && c >= best.c || SELF.torso.some(b => boxDist(...G, b) < .095) || ARM.yaw && SELF.base.some(b => boxDist(0, G[1] + SPEC.shoulderLow, G[2], b) < .075) || G[1] + SPEC.shoulderLow < .42 || selfPen(q, null) > -.003) continue; best = { c, q }; } return best.q; }
const smooth = u => u * u * (3 - 2 * u), SIDE = { right: '右手', left: '左手' };
class Refuse extends Error {}

class World {
  constructor(o = {}) {
    this.seed = o.seed ?? 1; this.rand = rng(this.seed); this.fail = o.fail; this.slip = o.slip;
    this.wait = o.wait || (async (sec, cb) => cb && cb(1)); /* 页面换成会播放动画的版本 */
    this.tray = o.tray === false ? null : []; this.person = o.person ? {} : null; this.one = o.arms === 1; this.hazards = o.hazards ?? 2; this.allCold = !!o.allCold; this.live = !!o.live; this.noDrops = !!o.noDrops; this.sides = this.one ? ['right'] : ['right', 'left']; this.n = 0; this.objs = []; this.on = () => {}; this.resetRobot(o.charge ?? 60); if (!o.empty) this.scatter(null, o.count); this.ex = true;
  }
  resetRobot(charge = 60) {
    this.r = { x: DOCK.x, z: DOCK.z, yaw: Math.PI, waist: 0, lift: 0, legs: 0, head: 0, tilt: -0.25, arm: {}, q: {} }; for (const k of ['right', 'left']) this.setArm(k, UP);
    this.hold = { right: null, left: null }; if (this.tray) this.tray = []; this.belief = { right: 'empty', left: 'empty' }; this.mem = new Map(); this.cold = new Set(); this.footAt = null; this.footStops = 0;
    this.t = 0; this.wh = SPEC.battery * charge / 100; this.used = 0; this.dist = 0; this.grabs = 0; this.misses = 0; this.drops = 0; this.by = {}; this.seenPts = this.coveragePoints(); this.lanes = { mast: [], right: [], left: [], head: [] };
  }
  stow() { return UP; }
  carry(k = 'right') { return this.restQ(k); }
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
    for (const o of this.objs) { const b = o.y < .05 && EXTRA.find(b => b.who === '绿植' && near([b[0], b[1], b[4], b[5]], o.x, o.z, KINDS[o.kind].r)); if (b) for (let d = .05, ok = 0; d < 1 && !ok; d += .05) for (let a = 0; a < 6.28 && !ok; a += .4) { const x = o.x + d * Math.cos(a), z = o.z + d * Math.sin(a); if (this.free(x, z, KINDS[o.kind].r + .02) && !near([b[0], b[1], b[4], b[5]], x, z, KINDS[o.kind].r + .02) && !this.objs.some(p => p !== o && p.y < .1 && hyp(p.x - x, p.z - z) < KINDS[p.kind].r + KINDS[o.kind].r + .02)) { Object.assign(o, { x, z }); ok = 1; } } } /* 原来有东西落在花盆里 */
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
  add(kind, p = {}) { const ex = this.ex; this.ex = false; const o = this.add_(kind, p); this.ex = ex; return o; } /* 位置和以前一样抽，免得换了房子没法对比 */
  add_(kind, p) {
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
  camPos() { const r = this.r, y = r.yaw + r.waist; return [r.x + 0.042 * Math.sin(y), SPEC.camLow + r.lift * SPEC.camRate, r.z + 0.042 * Math.cos(y)]; }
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
  remember(o, x, z) { const old = this.mem.get(o.id), w = this.whereOf(o.x, o.y, o.z), m = { id: o.id, kind: o.kind, sort: o.sort, name: this.label(o), x, y: o.y, z, where: w, room: roomOf(o.x, o.z), seen: this.t, state: this.stateOf(o), heavy: old && old.heavy, stuck: old && old.stuck, two: o.kind === 'book' && !(this.hardTop(w) && !(old && old.stuck)) || old && old.two && o.kind !== 'book' && o.mass > this.capOf(o), big: old && old.big, tipped: !!o.tipped }; this.mem.set(o.id, m); return m; }
  shoot(yaw, tilt) {
    if (SPEC.armCam && this.hold.right && this.hold.left) return { found: [], gone: [] }; /* 摄像头在手臂上：两只手都拿着东西时不拿它找东西，只靠底盘雷达走路 */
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
  canSee(x, y, z) { for (let r = .35; r < 1.7; r += .22) for (let a = 0; a < 6.28; a += .39) { const X = x + r * Math.cos(a), Z = z + r * Math.sin(a); if (this.free(X, Z) && (this.clear([X, Math.min(1.5, SPEC.camLow + SPEC.lift * SPEC.camRate), Z], [x, y + .02, z]) || this.clear([X, SPEC.camLow, Z], [x, y + .02, z]))) return true; } return false; }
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
    const r = this.r, was = { lift: r.lift }, S = ['right', 'left'], prev = this.back; this.back = 'fold'; const why = foot ? 'legs' : 'people'; if (foot) { this.footAt = null; this.footStops++; this.on('foot'); } else this.retreats = (this.retreats || 0) + 1; const L = S.map(k => this.armLine(k, { ...r.arm[k] })), at = this.here(), duo = this.duo();
    const W = S.map(k => { const Q = r.q[k], to = duo ? this.duoQ() : this.restQ(k), o = duo ? { other: null } : this.ctx(k, { okey: 'back', other: null }), P = duo ? this.wayTwo(Q, to, at, { kind: this.hold.right.kind, om: this.om }) : this.way(k, Q, to, at, o); if (!P) this.forced = (this.forced || 0) + 1; return P || [Q, to]; }), go = async W => { const T = W.map(P => this.wayTimes(P)), n = Math.max(...T.map(t => t.at(-1))); if (n > .01) { const F = S.map((k, i) => this.follow(k, W[i], T[i].map(t => T[i].at(-1) ? t * n / T[i].at(-1) : n))); await this.spend(n + .1, SPEC.armPower, u => F.forEach(f => f(u)), why); } }, lift = async y => { const a = r.lift, d = y - a; if (Math.abs(d) > .005) await this.spend(this.liftSec(a, d), d > 0 ? SPEC.mastN * d / this.liftSec(a, d) / .6 : 0, u => r.lift = a + d * u, why); };
    await go(W); await lift(Math.min(was.lift, Math.max(foot ? 0 : SPEC.driveLift, Math.abs(r.waist) > .02 ? this.minWaist() : 0))); if (foot) { await this.spend(SPEC.legs, 20, u => r.legs = 1 - u, why); await this.spend(SPEC.legs, 20, u => r.legs = u, why); } await this.waitFor(() => this.gapSeen(...L) >= SPEC.clearOf + .3); this.back = 'return'; await lift(was.lift); await go(W.map(P => P.slice().reverse())); this.back = prev || null; /* 往回伸的时候脚又离了地，也要再退一次 */
  }
  /* 停着等了 8 秒，就请人让一让。假设人会走开，25 秒后离得够远才再出现 */
  askAway() { this.asks = (this.asks || 0) + 1; this.stall = 0; this.person.away = this.t + 25; }
  async waitFor(ok) { for (let i = 0; i < 16 && !ok(); i++) { if (i === 15) { this.askAway(); return; } await this.spend(.5, 0, null, 'people'); } }
  use(j) { const e = j / 3600; this.used += e; this.wh = Math.max(0, this.wh - e); }
  /* 同时进行的动作：升降柱、两只手、头各排一队，走路或收脚时一起往前走。gate 没满足就等着 */
  queue(lane, t) { this.lanes[lane].push({ el: 0, sec: 0, watts: 0, ...t }); }
  busy(...n) { return (n.length ? n : ['mast', 'right', 'left', 'head']).some(k => this.lanes[k].length); }
  advance(d, c) { while (d > 1e-9 && this.busy()) { const h = Math.min(d, .1); d -= h; for (const k in this.lanes) this.stepLane(this.lanes[k], h, k === 'head' ? null : c); } }
  stepLane(L, h, c) { while (L.length && h > 1e-9) { const t = L[0]; if (!t.on) { if (t.gate && !t.gate()) return; t.on = true; if (t.init && t.init(t) === 'wait') { t.on = false; return; } } let u = Math.min(h, Math.max(0, t.sec - t.el)); if (c && t.cb && u > 0) { const f = this.fit(c, x => t.cb(Math.min(1, (t.el + u * x) / t.sec))); if (f < 1) { h = u *= f; if (f < .01 && c.hold) c.stuck = true; } } t.el += u; h -= u; if (u > 0) this.use(u * t.watts); t.cb && t.cb(t.sec ? Math.min(1, t.el / t.sec) : 1); if (t.el < t.sec - 1e-9) return; L.shift(); t.done && t.done(); } }
  async join(...n) { n = n.length ? n : ['mast', 'right', 'left', 'head']; for (let i = 0; i < (this.person ? 90000 : 900) && this.busy(...n); i++) { const all = Object.keys(this.lanes).filter(k => this.lanes[k].length); for (const k of all) if (!this.lanes[k][0].on) this.stepLane(this.lanes[k], 1e-6); const on = Object.keys(this.lanes).filter(k => this.lanes[k][0]?.on); if (!this.busy(...n)) break; await this.spend(on.length ? Math.max(.02, Math.min(...on.map(k => this.lanes[k][0].sec - this.lanes[k][0].el))) : .05, 0, null, on.includes('mast') ? 'lift' : on.some(k => k !== 'head') ? 'arm' : 'look'); } }
  mastBg(y, gate) { this.queue('mast', { gate, hi: typeof y !== 'function' && y > SPEC.driveLift, init: t => { const a = this.r.lift, lo = Math.abs(this.r.waist) > .02 ? this.minWaist() : 0, d = clamp(Math.max(lo, typeof y === 'function' ? y() : y), 0, this.topLift()) - a; /* 腰还转着就不能降到会碰到机身的高度 */ t.sec = Math.abs(d) < .005 ? (this.person ? .1 : 0) : this.liftSec(a, d); t.watts = d > 0 && t.sec ? SPEC.mastN * d / t.sec / .6 : 0; t.cb = u => this.r.lift = a + d * u; } }); }
  headBg(yaw, tilt, sec = .4) { this.lanes.head = []; this.queue('head', { sec, watts: 2, init: t => { const r = this.r, a = r.head, b = r.tilt; t.cb = u => { const d = angN(yaw - r.yaw - r.waist - a); r.head = a + d * u; r.tilt = b + (tilt - b) * u; }; } }); }
  /* ---------- 手臂：位置、碰撞、路线 ---------- */
  setArm(k, q) { this.r.q[k] = q; const G = armFK(q, k === 'right' ? 1 : -1).G; this.r.arm[k] = { x: G[0], y: G[1], z: G[2] }; }
  /* 平时和拿着东西时的姿势。拿着东西：手心朝下，折在头旁边，离车身中心最近的那个 */
  restQ(k, kind) { if (this.duo() && !kind) return this.duoQ(); const h = kind === undefined ? this.hold[k] && this.hold[k].kind : kind; return h ? CARRY[h] ||= carryFor(h) : UP; }
  duoQ() { return CARRY.two ||= duoFor(); }
  here() { const r = this.r; return { x: r.x, z: r.z, yaw: r.yaw, waist: r.waist, lift: r.lift, legs: r.legs > .9 ? r.legMode || 'corner' : null }; }
  /* 一处站位周围的盒子 */
  boxes(x, z) { const c = this.bx; if (c && c.x === x && c.z === z) return c.L; const L = SOLID.filter(b => near([b[0], b[1], b[4], b[5]], x, z, 1.5)); this.bx = { x, z, L }; return L; }
  /* 手臂姿势 q 碰到什么。at：站位、朝向、腰、升降。返回最深的一处 {pen, part, who}；stop 给出允许值时，一超过就返回 */
  touch(k, q, at, o = {}) {
    const sg = k === 'right' ? 1 : -1, S = armShell(q, sg, o.kind), ta = at.yaw + (at.waist || 0), sn = Math.sin(ta), cs = Math.cos(ta), w = at.waist || 0, wn = Math.sin(w), wc = Math.cos(w), Y = SPEC.shoulderLow + (at.lift || 0), B = this.boxes(at.x, at.z), other = o.other, feet = at.legs && !SPEC.noLegs ? this.footLines(at) : null, mast = mastBoxes(at.lift || 0); let best = { pen: -9 };
    const tolOf = n => o.tol != null ? o.tol : n === '手指' || n === '手里的东西' ? .004 : -.004;
    for (const [n, a, b, R] of S) {
      const tol = tolOf(n), len = hyp(a[0] - b[0], a[1] - b[1], a[2] - b[2]), m = Math.max(1, Math.ceil(len / .03)), mx = (a[0] + b[0]) / 2 + sg * ARM.sh[0], mz = (a[2] + b[2]) / 2 - ARM.sh[1], CX = at.x + mx * cs + mz * sn, CZ = at.z - mx * sn + mz * cs, CY = (a[1] + b[1]) / 2 + Y, near_ = [], reach = len / 2 + R + .02;
      for (const q of B) if (boxDist(CX, CY, CZ, q) < reach) near_.push(q);
      const put = (p, who, t = tol) => { if (p - t > best.pen - (best.tol || 0)) best = { pen: p, part: n, who, tol: t }; }, own = Math.max(tol, .002); /* 手臂和车身之间 CAD 本来就只留 1 mm */
      for (let i = 0; i <= m; i++) {
        const u = i / m, x = a[0] + (b[0] - a[0]) * u + sg * ARM.sh[0], y = a[1] + (b[1] - a[1]) * u, z = a[2] + (b[2] - a[2]) * u - ARM.sh[1], X = at.x + x * cs + z * sn, Z = at.z - x * sn + z * cs, H = y + Y;
        put(R - H, '地面'); for (const q of near_) { if (n === '手里的东西' && q.bin) continue; put(R - boxDist(X, H, Z, q), q.who); }
        for (const q of SELF.torso) put(R - boxDist(x, y, z, q), '自己的躯干', own); const rx = x * wc + z * wn, rz = -x * wn + z * wc; if (H < (SELF.baseTop || .4)) { for (const q of SELF.base) put(R - boxDist(rx, H, rz, q), '自己的车身', own); if (this.tray && !(o.over && (n === '手指' || n === '手里的东西'))) put(R - boxDist(rx, H, rz, SELF.tray), '自己的筐', own); } if (n !== '上臂' || SELF.mast) for (const q of mast) put(R - boxDist(rx, H, rz, q), '升降柱', own);
        if (feet && H < .12 + R) for (const f of feet) put(R + .014 - segDist(X, H, Z, f[0], f[1]), '自己的支脚');
        if (other) for (const c of other) put(R + c[3] - segDist(x, y, z, c[1], c[2]), '另一只手臂');
      }
      if (o.stop && best.pen > best.tol) return best;
    }
    return best;
  }
  hits(k, q, at, o) { const t = this.touch(k, q, at, { ...o, stop: true }); return t.pen > t.tol ? t : null; }
  /* 另一只手臂的外壳，坐标以躯干为准 */
  shellOf(k, q = this.r.q[k], kind = this.duo() ? null : this.hold[k] && this.hold[k].kind) { const sg = k === 'right' ? 1 : -1, mv = p => [p[0] + sg * ARM.sh[0], p[1], p[2] - ARM.sh[1]]; return armShell(q, sg, kind).map(([n, a, b, r]) => [n, mv(a), mv(b), r]); }
  footLines(at, t = 1) { const s = Math.sin(at.yaw), c = Math.cos(at.yaw), P = (x, y, z) => [at.x + x * c + z * s, y, at.z - x * s + z * c]; return [[1, -1], [-1, -1], [1, 1], [-1, 1]].map(([a, b]) => { const g = t * (b < 0 && at.legs === 'square' ? SQ : 135) * RAD, y = b < 0 ? .028 : .062; return [P(a * HINGE[0], y, b * HINGE[1]), P(a * (HINGE[0] + LEG * Math.sin(g)), .02, b * HINGE[1] - b * LEG * Math.cos(g))]; }); }
  /* 从 a 直接转到 b，中间会不会碰到 */
  sweepOk(k, a, b, at, o) { const n = Math.max(1, Math.ceil(qGap(a, b) / .03)); for (let i = 1; i <= n; i++) if (this.hits(k, qMix(a, b, i / n), at, o)) return false; return true; }
  /* 一条不碰东西的路：先直走，再试几个固定的中间姿势，最后随机搜索（种子固定，结果可重复）。找不到返回 null */
  way(k, a, b, at, o = {}) {
    const key = [k, at.x.toFixed(3), at.z.toFixed(3), at.yaw.toFixed(3), (at.waist || 0).toFixed(3), at.lift.toFixed(3), at.legs, o.kind, o.over ? 1 : 0, ...QK.map(q => a[q].toFixed(2)), ...QK.map(q => b[q].toFixed(2)), o.okey || ''].join(), M = this.ways ||= new Map(); if (M.has(key)) return M.get(key); if (M.size > 4000) M.clear();
    const ok = (p, q) => this.sweepOk(k, p, q, at, o), r = this.findWay(k, a, b, at, o, ok); M.set(key, r); return r;
  }
  findWay(k, a, b, at, o, ok) {
    if (this.hits(k, b, at, o)) return null; if (ok(a, b)) return [a, b];
    const long = Math.min(a.u + a.f, b.u + b.f), V = ARM.yaw ? [UP, { ...UP, s: b.s }, { ...UP, s: 45 }, { p: 95, s: b.s, e: -100, w: -60, u: 0, f: 0 }, { p: 95, s: 0, e: -100, w: -60, u: 0, f: 0 }, { p: 70, s: b.s, e: -60, w: -80, u: 0, f: 0 }, { p: 120, s: b.s, e: -140, w: -40, u: 0, f: 0 }, { p: 95, s: 60, e: -110, w: -60, u: 0, f: 0 }] : [UP, { ...UP, s: 35 }, { p: 60, s: 0, e: 70, w: 20, u: 0, f: 0 }, { p: 60, s: 45, e: 70, w: 20, u: 0, f: 0 }, { p: 30, s: 0, e: 110, w: 60, u: 0, f: 0 }, { p: 10, s: 60, e: 120, w: 40, u: 0, f: 0 }, { p: -30, s: 80, e: 120, w: 20, u: 0, f: 0 }]; let best = null; const len = P => P.slice(1).reduce((s, q, i) => s + qGap(P[i], q), 0);
    for (const v of V) { if (this.hits(k, v, at, o)) continue; if (ok(a, v) && ok(v, b)) { const P = [a, v, b]; if (!best || len(P) < len(best)) best = P; } }
    const tr = (this.trail || {})[k]; if (!best && tr && qGap(tr.at(-1), a) < .02) { const P = [a, ...tr.slice().reverse()]; for (let i = P.length; i > 1 && !best; i--) { const Q = P.slice(0, i); if (Q.every((q, j) => !j || ok(Q[j - 1], q)) && ok(Q.at(-1), b)) best = [...Q, b]; } }
    if (!best) {
      const R = rng(977), L = ARM.lim, xm = at.legs ? ARM.ext : 0, A = [{ q: a, p: -1 }], Z = [{ q: b, p: -1 }], step = .22, grow = (T, g) => { let n = 0, d = 1e9; T.forEach((t, i) => { const e = qGap(t.q, g); if (e < d) { d = e; n = i; } }); const f = Math.min(1, step / (d || 1)), q = qMix(T[n].q, g, f); if (!ok(T[n].q, q)) return null; T.push({ q, p: n }); return { i: T.length - 1, end: f === 1 }; };
      let P = null; for (let i = 0; i < (o.more ? 2500 : 350) && !P; i++) { const [T, U] = i % 2 ? [Z, A] : [A, Z], g = { p: L.p[0] + R() * (L.p[1] - L.p[0]), s: L.s[0] + R() * (L.s[1] - L.s[0]), e: L.e[0] + R() * (L.e[1] - L.e[0]), w: L.w[0] + R() * (L.w[1] - L.w[0]), u: xm * R() * R(), f: xm * R() * R() }, x = grow(T, g); if (!x) continue; for (let j = 0; j < 14; j++) { const y = grow(U, T[x.i].q); if (!y) break; if (y.end) { const line = (T, i) => { const r = []; while (i >= 0) { r.push(T[i].q); i = T[i].p; } return r; }, l1 = line(T, x.i), l2 = line(U, y.i); P = T === A ? l1.reverse().concat(l2.slice(1)) : l2.reverse().concat(l1.slice(1)); break; } } }
      if (!P) return null; best = P;
    }
    /* 抄近路 */
    const R = rng(31); for (let n = 0; n < 40 && best.length > 2; n++) { const i = Math.floor(R() * (best.length - 1)), j = Math.min(best.length - 1, i + 2 + Math.floor(R() * 4)); if (j - i > 1 && ok(best[i], best[j])) best = best.slice(0, i + 1).concat(best.slice(j)); }
    return best;
  }
  /* 走完一条路要几秒：手和肘的速度上限（收短 0.8、伸长 0.5 米/秒），关节 90°/秒是假设 */
  wayTimes(P) { const T = [0]; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], v = Math.max(a.u + a.f, b.u + b.f) > .005 ? SPEC.armFull : SPEC.armShort, n = Math.max(2, Math.ceil(qGap(a, b) / .06)); let d = 0, pa = armFK(a, 1); for (let j = 1; j <= n; j++) { const pb = armFK(qMix(a, b, j / n), 1), f = (x, y) => hyp(x[0] - y[0], x[1] - y[1], x[2] - y[2]); d = Math.max(d, n * f(pa.G, pb.G), n * f(pa.E, pb.E)); pa = pb; } /* 按一段里最快的那一小步算，免得中间超速 */ T.push(T[i - 1] + Math.max(d / v * 1.2, Math.max(...['p', 's', 'e', 'w'].map(q => Math.abs(a[q] - b[q]))) / 90, SPEC.foldRate ? Math.max(0, b.e - a.e) / SPEC.foldRate : 0)); } return T; }
  follow(k, P, T) { const N = T.at(-1) || 1e-9; return u => { const t = glide(u) * N; let i = 1; while (i < P.length - 1 && t > T[i]) i++; const d = T[i] - T[i - 1]; this.setArm(k, qMix(P[i - 1], P[i], d ? clamp((t - T[i - 1]) / d, 0, 1) : 1)); }; }
  /* 另一只手此刻的样子；o.kind 不写就是这只手里真拿着的 */
  ctx(k, more = {}) { const q = k === 'right' ? 'left' : 'right', busy = this.lanes[q].length && this.lanes[q][0].on && this.lanes[q][0].goal, Q = busy || this.r.q[q]; return { kind: this.duo() ? null : this.hold[k] && this.hold[k].kind, other: this.duo() ? null : busy ? this.shellOf(q, Q).concat(this.shellOf(q)) : this.shellOf(q), /* 正在动的那只：现在的样子和要去的样子都避开 */ okey: QK.map(x => Q[x].toFixed(1) + (busy ? ',' + this.r.q[q][x].toFixed(1) : '')).join('/'), ...more }; }
  plan(k, goal, more, busy) { const a = this.r.q[k], c = this.ctx(k, more), P = this.way(k, a, goal, this.here(), c) || !busy && this.findWay(k, a, goal, this.here(), { ...c, more: 1 }, (p, q) => this.sweepOk(k, p, q, this.here(), c)); if (P) { (this.trail ||= {})[k] = P; return P; } if (busy) return null; this.forced = (this.forced || 0) + 1; (this.forcedAt ||= []).push([this.seed, k, JSON.stringify(a), JSON.stringify(goal), this.r.lift]); return [a, goal]; }
  armBg(k, goal, sec, more = {}) { this.queue(k, { sec: 1, watts: SPEC.armPower, ...more, init: t => { const g = typeof goal === 'function' ? goal() : goal, O = this.lanes[k === 'right' ? 'left' : 'right'][0], P = this.plan(k, g, more.ctx, O && O.on); if (!P) return 'wait'; /* 另一只手正在动、会挡路，就等它动完 */ t.goal = g; const T = this.wayTimes(P); t.sec = T.at(-1) < .01 ? 0 : T.at(-1) + .15; t.cb = this.follow(k, P, T); } }); }
  async armTo(k, goal, ctx) { await this.join(k); const P = this.plan(k, goal, ctx), T = this.wayTimes(P); if (T.at(-1) < .01) return; await this.spend(T.at(-1) + .15, SPEC.armPower, this.follow(k, P, T), 'arm'); }
  armsOut() { return ['right', 'left'].some(k => this.r.q[k].u + this.r.q[k].f > .005 || hyp(this.r.arm[k].x, this.r.arm[k].z) > .36); }
  async rest(k) { await this.armTo(k, this.restQ(k)); }

  /* 支腿收着，或者前脚只能朝两侧时，升降柱不能高过 +160 mm，站着和走路都一样 */
  topLift(legs = this.r.legs > .9, mode = this.r.legMode) { return legs && !(SPEC.sideRule && mode === 'square') || !SPEC.feetRule ? SPEC.lift : SPEC.driveLift; }
  async feetFor(y) { if (y > SPEC.driveLift) await this.clearPeople(); if (y <= this.topLift() + .005) return; const lm = this.legMode(); if (!lm || SPEC.sideRule && lm !== 'corner') throw new Refuse('要升高就得把四条支腿朝四角撑开，这里撑不开'); await this.legsTo(1); }
  /* 往下的最后 60 mm 放慢到 40 mm/秒 */
  liftSec(a, d) { const v = Math.min(this.armsOut() ? SPEC.mastOut : SPEC.mast, d < 0 ? SPEC.mastDown : 9), slow = d < 0 ? Math.max(0, Math.min(a, SPEC.softZone) - (a + d)) : 0; return (Math.abs(d) - slow) / v + slow / Math.min(v, SPEC.soft) + (SPEC.swing && a <= .05 && a + d > .05 ? SPEC.swing : 0); }
  /* 人在 1.5 米内就不升高，等人走开；等 8 秒后假设人会让开 */
  async clearPeople() { if (!this.person || this.gapSeen() >= SPEC.clearOf + .05) return; if (this.r.lift > SPEC.driveLift) await this.liftTo(SPEC.driveLift); await this.waitFor(() => this.gapSeen() >= SPEC.clearOf + .05); }
  /* 配重手要扫过的地方，1.5 米内没有人才伸 */
  async sweepClear(g) { if (this.person && g.cb) await this.waitFor(() => this.gapSeen(this.armLine(g.cb.side, g.cb.p)) >= SPEC.clearOf + .1); }
  minWaist() { return this.tray ? SPEC.waistLiftTray : SPEC.waistLift; }
  async liftTo(y) { await this.join('mast'); y = clamp(y, 0, this.topLift()); const a = this.r.lift, d = y - a; if (Math.abs(d) < 0.01) return; const s = this.liftSec(a, d); await this.spend(s, d > 0 ? SPEC.mastN * d / s / 0.6 : 0, u => this.r.lift = a + d * u, 'lift'); }
  async headTo(yaw, tilt, sec = 0.4) { this.lanes.head = []; const r = this.r, a = r.head, d = angN(yaw - r.yaw - r.waist - a), b = r.tilt; await this.spend(sec, 2, u => { r.head = a + d * u; r.tilt = b + (tilt - b) * u; }, 'look'); }
  async waistTo(world) { const r = this.r, a = r.waist, d = angN(world - r.yaw - a); if (Math.abs(d) < 0.01) return; if (r.lift < this.minWaist()) await this.liftTo(this.minWaist()); await this.spend(Math.abs(d) * 57.3 / 90 + 0.3, 10, u => r.waist = a + d * u, 'turn'); r.waist = angN(r.waist); }
  /* 拍一张要停 0.2 秒，识别在后台做，头接着转；最后一张等识别完 */
  async look(dir, height) {
    if (SPEC.armCam) { if (this.hold.right && this.hold.left) return this.news(); await this.join(); await this.spend(2.4, SPEC.armPower, null, 'look'); } /* 把空着的那只手臂抬起来看、看完收回，按 2.4 秒算（假设） */
    const r = this.r, y = { low: 0, mid: 0.16, high: SPEC.scan, top: 1.0 }[height] ?? 0.16, N = this.news(); await this.join(); if (y > .16) { const lm = this.legMode(); if (lm === 'corner' || lm && !SPEC.sideRule) await this.feetFor(y); } this.mastBg(y); const base = r.yaw + r.waist + r.head, yaws = dir == null ? [0, 1, 2, 3, 4].map(i => base + i * Math.PI * 2 / 5) : [dir]; if (dir != null || height === 'low') await this.join('mast');
    for (const [n, t] of [-0.75, -0.12].entries()) { if (n) await this.join('mast'); for (const y of n ? yaws.slice().reverse() : yaws) { await this.headTo(y, t); N.add(this.shoot(y, t)); await this.spend(SPEC.shot, 0, null, 'look'); } }
    await this.spend(SPEC.frame - SPEC.shot, 0, null, 'look'); return N;
  }
  news() { const f = new Map(), g = new Map(); return { f, g, add(s) { s.found.forEach(m => { f.set(m.id, m); g.delete(m.id); }); s.gone.forEach(m => { g.set(m.id, m); f.delete(m.id); }); }, get found() { return [...f.values()]; }, get gone() { return [...g.values()]; } }; }

  /* ---------- 走路 ---------- */
  /* 走路要留的半径：手里的东西收起来以后还伸在底盘外面，就按它算 */
  girth() { let m = this.tray === null ? SPEC.radius : SPEC.radiusTray; if (ARM.yaw && !this.duo()) for (const k of ['right', 'left']) { const h = this.hold[k]; if (h) m = Math.max(m, (GIRTH[h.kind] ||= Math.ceil((outOf(this.restQ(k), h.kind) + .004) * 200) / 200)); } return m; }
  free(x, z, m = this.girth()) { return x > m && x < HOUSE.x1 - m && z > m && z < HOUSE.z1 - m && !WALLS.some(w => near(w, x, z, m)) && !FL.some(([, f]) => !f.flat && near(f.rect, x, z, m)) && !(this.ex && EXTRA.some(b => near([b[0], b[1], b[4], b[5]], x, z, m))); }
  field(from = this.r, plain) { if (from === this.r && this.r.nudge && ARM.yaw) from = { x: this.r.x + Math.sin(this.r.yaw) * this.r.nudge, z: this.r.z + Math.cos(this.r.yaw) * this.r.nudge }; /* 底盘还伸在家具下面：从退出来以后的位置算路 */ if (plain) return this.flood(from, plain); /* 位置和地上的东西都没变，就用上次算好的 */
    const k = from.x + ',' + from.z + ',' + !!this.tray + this.girth() + this.objs.map(o => o.y < .05 && !this.held(o) ? o.x + ' ' + o.z + (KINDS[o.kind].no && this.mem.has(o.id) ? '!' : '') : '').join(); if (!this.memo || this.memo.k !== k) this.memo = { k, f: this.flood(from) }; return this.memo.f; }
  flood(from, plain) {
    const S = 0.08, nx = Math.round(HOUSE.x1 / S), nz = Math.round(HOUSE.z1 / S), id = (i, j) => j * nx + i, X = i => (i + 0.5) * S, Z = j => (j + 0.5) * S, I = x => clamp(Math.floor(x / S), 0, nx - 1), J = z => clamp(Math.floor(z / S), 0, nz - 1);
    const base = (World.grid ||= {})[(this.tray ? 't' : 'n') + this.girth()] ||= (() => { const c = new Float32Array(nx * nz); for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) c[id(i, j)] = this.free(X(i), Z(j)) ? 1 : 0; return c; })(), cost = base.slice();
    if (!plain) for (const o of this.objs) if (o.y < 0.05 && !this.held(o)) for (let j = J(o.z - .3); j <= J(o.z + .3); j++) for (let i = I(o.x - .3); i <= I(o.x + .3); i++) if (hyp(X(i) - o.x, Z(j) - o.z) < (KINDS[o.kind].no ? .24 : 0.17) + KINDS[o.kind].r) cost[id(i, j)] *= !KINDS[o.kind].no ? 9 : this.mem.has(o.id) && hyp(X(i) - o.x, Z(j) - o.z) < .14 + KINDS[o.kind].r ? 0 : 60; /* 看到了的、不能碰的东西：宁可不过去，也不从上面压过去 */
    const s = id(I(from.x), J(from.z)), D = new Float64Array(nx * nz).fill(1e9), P = new Int32Array(nx * nz).fill(-1); D[s] = 0; cost[s] ||= 1;
    /* 二叉堆放在两个定长数组里，免得反复分配 */
    const cap = nx * nz * 8, H = World.heap ||= { k: new Float64Array(cap), v: new Int32Array(cap) }, K = H.k, U = H.v; let m = 1; K[0] = 0; U[0] = s;
    const put = (d, e) => { let k = m++; while (k) { const p = k - 1 >> 1; if (K[p] <= d) break; K[k] = K[p]; U[k] = U[p]; k = p; } K[k] = d; U[k] = e; }, SQ = S * Math.SQRT2;
    while (m) { const d = K[0], c = U[0], ld = K[--m], lv = U[m]; if (m) { let k = 0; for (;;) { let q = 2 * k + 1; if (q >= m) break; if (q + 1 < m && K[q + 1] < K[q]) q++; if (ld <= K[q]) break; K[k] = K[q]; U[k] = U[q]; k = q; } K[k] = ld; U[k] = lv; }
      if (d > D[c]) continue; const i = c % nx, j = (c - i) / nx; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const u = i + a, v = j + b; if (!a && !b || u < 0 || v < 0 || u >= nx || v >= nz) continue; const e = v * nx + u; if (!cost[e]) continue; const w = d + (a && b ? SQ : S) * cost[e]; if (w < D[e] - 1e-12) { D[e] = w; P[e] = c; put(w, e); } } }
    return { D, X, Z, nx, nz, id, I, J, cost, path: (x, z) => { let c = id(I(x), J(z)); if (D[c] > 1e8) return null; const r = [[x, z]]; while ((c = P[c]) >= 0 && c !== s) r.push([X(c % nx), Z(Math.floor(c / nx))]); return r.reverse(); } };
  }
  /* 四只脚能不能都撑开：corner 四角；square 前脚朝两侧（床边、沙发边） */
  legMode(x = this.r.x, z = this.r.z, yaw = this.r.yaw) { if (SPEC.noLegs) return 'corner'; return !this.legClear(x, z, yaw).length ? 'corner' : !this.legClear(x, z, yaw, true).length ? 'square' : null; }
  legClear(x, z, yaw, square) {
    const s = Math.sin(yaw), c = Math.cos(yaw), bad = [], P = (lx, lz) => [x + lx * c + lz * s, z - lx * s + lz * c], F = SOLID.filter(q => q[2] < .07 && near([q[0], q[1], q[4], q[5]], x, z, .6)); /* 从贴着车身一路摆到位，每 5° 看一次 */
    for (const [n, a, b] of [['右前', 1, -1], ['左前', -1, -1], ['右后', 1, 1], ['左后', -1, 1]]) {
      const end = square && b < 0 ? SQ : 135, h = P(a * HINGE[0], b * HINGE[1]); let hit = null;
      for (let g = 0; g <= end && !hit; g += 5) { const f = P(a * (HINGE[0] + LEG * Math.sin(g * RAD)), b * (HINGE[1] - LEG * Math.cos(g * RAD))); for (let i = 1; i <= 8 && !hit; i++) { const u = i / 8, px = h[0] + (f[0] - h[0]) * u, pz = h[1] + (f[1] - h[1]) * u, q = F.find(q => near([q[0], q[1], q[4], q[5]], px, pz, .018)); if (q) hit = q.who; } }
      if (hit) bad.push(n + '脚被' + hit + '挡住');
    }
    return bad;
  }
  bearing(x, z, px = this.r.x, pz = this.r.z) { return Math.atan2(-(x - px), -(z - pz)); }
  /* 选站位：sides 是要用的手。结果带上升降高度，走路时就能先准备 */
  stand(T, legs, sides = ['right', 'left'], both = false) {
    const G = this.field(), C = []; let best = null, n = 0, bad1 = 0; const walled = (x, z) => { for (let i = 1; i < 12; i++) { const u = i / 12, X = x + (T.x - x) * u, Z = z + (T.z - z) * u; if (WALLS.some(q => X > q[0] && X < q[1] && Z > q[2] && Z < q[3])) return true; } return false; }; /* 中间隔着墙的站位不用试 */
    for (let j = G.J(T.z - 1.3); j <= G.J(T.z + 1.3); j++) for (let i = G.I(T.x - 1.3); i <= G.I(T.x + 1.3); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)], h = hyp(T.x - x, T.z - z); if (d < 1e8 && h <= (legs && !SPEC.noLegs ? 1.3 : SPEC.short + .126) && h >= .26) C.push({ x, z, h, base: d + Math.abs(h - (legs && !SPEC.noLegs ? .65 : .42)) * .5 }); }
    C.sort((a, b) => a.base - b.base); /* 从最省时间的开始试，整条手臂的路线都走得通才停 */
    for (const { x, z, h, base } of C) { if (n > 260 || bad1 > 24) break; if (!this.free(x, z) || walled(x, z)) continue; const yaw = this.bearing(T.x, T.z, x, z) + (both ? 0 : (sides[0] === 'right' ? 1 : -1) * Math.asin(Math.min(.9, ARM.sh[0] / h))); /* 单手：让这条手臂的肩正对目标 */
      for (const nudge of legs ? ARM.yaw ? [0, .05, .1, .15] : [0, .05, .1] : [0]) { /* 够不到就正对着再往前蹭几厘米，车头离家具至少留 1.5 cm */
        const X = x - Math.sin(yaw) * nudge, Z = z - Math.cos(yaw) * nudge, lm = legs ? this.legMode(X, Z, yaw) : null; if (nudge && !this.frontClear(X, Z, yaw)) break; if (legs && (!lm || legs === 'corner' && lm !== 'corner')) continue;
        const at = { x: X, z: Z, yaw, waist: 0, legs: lm, both }; n++; let g, why; if (both) { g = this.planTwo({ ...T, at }); why = g.why; g = g.g; } else { g = this.reach(sides[0], T, at); why = g.why || T.also && (T.also(at, sides[0], g) || {}).why; if (!why) { why = this.verify(sides[0], g, T); if (why) bad1++; } }
        if (!why) return { s: base + nudge * 9, x, z, yaw, ok: true, nudge, lift: g.lift }; const s = base + 60 + h * 10; if (!best || s < best.s) best = { s, x, z, yaw, ok: false, why, nudge, lift: null }; }
    }
    return best;
  }
  /* 离这里最近、撑得开支腿的位置：低头看筐里要升高，得先撑开支腿 */
  legSpot(corner) { const G = this.field(); let b = null; for (let j = G.J(this.r.z - 1.5); j <= G.J(this.r.z + 1.5); j++) for (let i = G.I(this.r.x - 1.5); i <= G.I(this.r.x + 1.5); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)]; if (d > 1e8 || b && b.s <= d || !this.free(x, z)) continue; for (const yaw of [this.r.yaw, this.r.yaw + Math.PI / 2]) if (corner || SPEC.sideRule ? this.legMode(x, z, yaw) === 'corner' && (!corner || this.free(x - Math.sin(yaw) * .5, z - Math.cos(yaw) * .5, .16)) : this.legMode(x, z, yaw)) { b = { s: d, x, z, yaw }; break; } } return b; }
  /* 找一个真能看到这个点的位置：同一个房间、中间没东西挡、要升高时撑得开支腿 */
  viewSpot(u, lift) { const G = this.field(), room = roomOf(u.x, u.z), y = SPEC.camLow + Math.min(lift, SPEC.lift) * SPEC.camRate; let b = null; for (let j = G.J(u.z - 1.8); j <= G.J(u.z + 1.8); j++) for (let i = G.I(u.x - 1.8); i <= G.I(u.x + 1.8); i++) { const x = G.X(i), z = G.Z(j), d = G.D[G.id(i, j)], h = hyp(x - u.x, z - u.z), s = d + Math.abs(h - .8) * .8; if (d > 1e8 || h < .3 || b && b.s <= s || roomOf(x, z) !== room || !this.free(x, z)) continue; const yaw = this.bearing(u.x, u.z, x, z); if (lift > this.topLift(false) && !(SPEC.sideRule ? this.legMode(x, z, yaw) === 'corner' : this.legMode(x, z, yaw)) || !this.clear([x, y, z], [u.x, (u.y || 0) + .03, u.z])) continue; b = { s, x, z, yaw }; } return b; }
  /* 离台阶、楼梯口 1 米内走 0.3；过门槛要抬起护板，前后 0.5 米也走 0.3，压过去时 0.1。这套房子没有台阶 */
  /* 雷达和地图给出的限速：门口、人附近慢 */
  /* 最快走多快。K5 平时 0.3；主人说过家里没有台阶、没有会掉下去的地方，才走 0.6 */
  top() { return this.noDrops ? SPEC.fast : SPEC.drive; }
  speedAt(x, z) { if (DOORS.some(d => d.sill && hyp(d.x - x, d.z - z) < .25)) return SPEC.sill; let v = this.top(); if (this.r.lift > .02 || DROPS.some(d => near(d, x, z, 1))) v = Math.min(v, SPEC.slow); if (DOORS.some(d => hyp(d.x - x, d.z - z) < .5)) v = Math.min(v, SPEC.door); return v; }
  /* 走动的人（可选）：在几个房间之间来回走，停一会儿再走。机器人停下等 8 秒后，假设人会让开 */
  personAt(t = this.t) { if (!this.person || t < (this.person.away || 0)) return null; const P = this.person;  if (!P.legs) { P.legs = []; let a = { x: 8.2, z: 6.4 }, T = 0; const R = rng(this.seed + 991), S = [[3, 1.7], [8.1, 1.4], [8.2, 6.4], [2.6, 6.6], [10, 4.4]]; for (let i = 0; i < 60; i++) { const q = S[Math.floor(R() * S.length)], path = this.field(a, true).path(q[0], q[1]) || []; for (const [x, z] of path) { const L = hyp(x - a.x, z - a.z); P.legs.push([T, a.x, a.z, x, z, L / .8]); T += L / .8; a = { x, z }; } P.legs.push([T, a.x, a.z, a.x, a.z, 20 + R() * 40]); T += P.legs.at(-1)[5]; } } const g = P.legs.find(g => t < g[0] + g[5]) || P.legs.at(-1), u = clamp((t - g[0]) / (g[5] || 1), 0, 1), q = { x: g[1] + (g[3] - g[1]) * u, z: g[2] + (g[4] - g[2]) * u }; if (P.away) { if (hyp(q.x - this.r.x, q.z - this.r.z) < 3) return null; P.away = 0; } return q; }
  /* 把格子路线拉直：中间没有障碍也不碰地上的东西，就直接走过去 */
  /* 抄近道：格子有 8 cm，只看格子会贴墙太近，新结构再按实际位置查一遍 */
  pull(path, G) { const near0 = ARM.yaw ? SPEC.radius - .002 : 0, ok = (a, b) => { const L = hyp(b[0] - a[0], b[1] - a[1]), n = Math.ceil(L / .04); for (let i = 0; i <= n; i++) { const u = i / n; if (near0 && i && !this.free(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, near0)) return false; if (G.cost[G.id(G.I(a[0] + (b[0] - a[0]) * u), G.J(a[1] + (b[1] - a[1]) * u))] !== 1) return false; } return true; }, out = []; let a = [this.r.x, this.r.z], i = 0; while (i < path.length) { let k = i; for (let j = path.length - 1; j > i; j--) if (ok(a, path[j])) { k = j; break; } out.push(a = path[k]); i = k + 1; } return out; }
  async drive(p) {
    const r = this.r, G = this.field(), raw = G.path(p.x, p.z); if (!raw) throw new Refuse('没有能走过去的路'); const N = this.news(); N.dropped = []; N.len = 0;
    await this.join('right', 'left'); if (Math.abs(r.waist) > 0.02) await this.waistTo(r.yaw); 
    /* 站得离家具近时，手臂降下来会擦到台面：升着先慢慢退开几厘米，再降 */
    if (SPEC.noLegs && r.nudge) { await this.creep(-r.nudge); r.nudge = 0; }
    if (SPEC.noLegs && r.lift > .02) for (const d of [0, .05, .1, .15]) { const X = r.x + Math.sin(r.yaw) * d, Z = r.z + Math.cos(r.yaw) * d; if (d && !this.free(X, Z)) break; if (!this.lowerHits(X, Z)) { if (d) await this.creep(-d); break; } }
    if (r.legs > 0.01) await this.legsTo(0); if (r.nudge) { await this.creep(-r.nudge); r.nudge = 0; }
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
  /* 手臂保持现在的样子，从现在的高度降到底，会不会碰到家具 */
  lowerHits(x, z) { const r = this.r, two = this.duo(), o = two && { kind: this.hold.right.kind, om: this.om }; for (let v = r.lift; v > -.04; v -= .04) { const at = { ...this.here(), x, z, lift: Math.max(0, v) }; if (two ? this.hitsTwo(r.q.right, at, null, o) : ['right', 'left'].some(k => this.hits(k, r.q[k], at, { other: null }))) return true; } return false; }
  frontClear(x, z, yaw) { if (ARM.yaw) { /* 底盘只有 11 cm 高，能伸进床底；只要底盘、短柱、肩座都不碰东西就行，手臂另外检查 */
      const sn = Math.sin(yaw), cs = Math.cos(yaw), B = this.boxes(x, z); if (this.objs.some(o => !this.held(o) && o.y < .12 && this.mem.has(o.id) && hyp(o.x - x, o.z - z) < SPEC.body + KINDS[o.kind].r)) return false;
      for (const q of SELF.base) for (let i = 0; i <= 4; i++) for (let j = 0; j <= 4; j++) { const a = q[0] + (q[1] - q[0]) * i / 4, b = q[4] + (q[5] - q[4]) * j / 4, X = x + a * cs + b * sn, Z = z - a * sn + b * cs; if (X < .012 || Z < .012 || X > HOUSE.x1 - .012 || Z > HOUSE.z1 - .012) return false; for (const b of B) { const y = clamp((b[2] + b[3]) / 2, q[2], q[3]); if (boxDist(X, y, Z, b) < .012) return false; } } return true; }
    if (SPEC.noLegs) return this.free(x, z, SPEC.body + .012); const s = Math.sin(yaw), c = Math.cos(yaw); for (const a of [-.12, -.06, 0, .06, .12]) for (const b of [.05, .16]) { if (!this.free(x + a * c - b * s, z - a * s - b * c, .015)) return false; } return true; }
  async creep(d) { const r = this.r, x = r.x, z = r.z; await this.spend(Math.abs(d) / .1, 10, u => { r.x = x - Math.sin(r.yaw) * d * u; r.z = z - Math.cos(r.yaw) * d * u; }, 'drive'); }
  drop(side) { const o = this.hold[side], y = this.r.yaw, s = side === 'right' ? 1 : -1; if (!o) return; this.drops++; if (this.duo()) { const q = side === 'right' ? 'left' : 'right'; this.hold[q] = null; this.belief[q] = 'empty'; this.lanes[q] = []; this.armBg(q, UP); } this.hold[side] = null; Object.assign(o, { how: 'dropped', folded: false }); this.mem.delete(o.id); this.belief[side] = 'empty';
    this.settle(o, this.r.x - Math.sin(y) * 0.34 + Math.cos(y) * 0.12 * s, this.r.z - Math.cos(y) * 0.34 - Math.sin(y) * 0.12 * s); }
  settle(o, x, z) { for (let i = 0; i < 40 && !this.free(x, z, 0.06); i++) { x += (this.r.x - x) * 0.12; z += (this.r.z - z) * 0.12; } Object.assign(o, { x, z, y: 0 }); dry(o); this.on('objs'); }
  async legsTo(v) { await this.join('right', 'left'); if (!v && this.lanes.mast.some(t => t.hi)) await this.join('mast'); /* 还排着要升高的，先做完再收脚 */ const r = this.r, a = r.legs; if (!v && r.lift > SPEC.driveLiftFlat && a > .01) await this.liftTo(SPEC.driveLiftFlat); if (v) r.legMode = this.legMode() || 'corner'; if (Math.abs(a - v) < .01) return; await this.spend(SPEC.legs, 20, u => r.legs = a + (v - a) * u, 'legs'); }

  /* ---------- 手臂 ---------- */
  reach(side, T, at) { /* 返回 {q 关节, qh 正上方的关节, L 手臂长度, ys 肩高, torso 躯干朝向, why 不行的原因} */
    const R = this.r, r = at || { x: R.x, z: R.z, yaw: R.yaw, waist: R.waist, legs: R.legs > 0.9 ? R.legMode || 'corner' : null }, h = hyp(T.x - r.x, T.z - r.z), S = SPEC, cm = v => (v * 100).toFixed(0) + ' cm';
    if (h < 0.24) return { why: '目标贴着机身，手臂弯不进来，要退开一点' }; if (h > S.long + 0.12) return { L: h, why: `水平距离 ${cm(h)}，超过手臂最长的 ${cm(S.long)}` };
    const lim = this.limit(r, T, r.both); if (h > lim) return { L: h, why: lim ? `${r.both ? '两只手一起' : '单手'}在这个方向最多伸到离车身中心 ${cm(lim)}，这里要 ${cm(h)}，再远会有翻倒危险` + (r.legs ? '' : '；撑开四条支腿能伸更远') : '两只手一起朝这个方向伸，要先撑开四条支腿，不然会翻倒' };
    const load = T.load ?? .3; return this.solve(side, T, r, { test: g => { let k = g.k = this.tip(side, g, r, load); if (k < S.tipFactor && r.legs && !r.both) { this.counter(side, g, r, true); if (g.cb) { g.force = true; k = g.k = this.tip(side, g, r, load); } } return k >= S.tipFactor ? '' : `伸 ${cm(g.L)} 拿 ${load} kg，另一只手也有东西，抗倾倒系数只有 ${k.toFixed(2)}，低于 ${S.tipFactor}，有翻倒危险`; } });
  }
  /* ---------- 够不够得到：真实关节反解 + 整条手臂都不碰东西 ----------
     T：目标点；T.y0 台面高度；T.kind 手里或要拿的东西；T.shift 两只手一起时向外偏多少。o：{ys, torso} 指定肩高和躯干朝向 */
  solve(side, T, r, o = {}) {
    const S = SPEC, sg = side === 'right' ? 1 : -1, cm = v => (v * 100).toFixed(0) + ' cm', kind = T.kind, y0 = T.y0 ?? T.y - .04, G = { x: T.x, y: Math.max(T.y, y0 + .028, kind && HELD[kind] ? y0 + HELD[kind][0] : 0), z: T.z }, long = !!r.legs && !(T.press && S.pressShort) && !o.short;
    const h = hyp(T.x - r.x, T.z - r.z), turned = this.bearing(T.x, T.z, r.x, r.z) + Math.atan2(sg * S.shoulderSide, Math.sqrt(Math.max(1e-6, h * h - S.shoulderSide ** 2))), TO = o.torso != null ? [o.torso] : [r.yaw + (r.waist || 0)]; if (o.torso == null) { if (Math.abs(r.waist || 0) > .02) TO.push(r.yaw); if (!r.both && r.legs && !SPEC.noWaist) TO.push(turned); }
    const C = [], top = this.topLift(!!r.legs, r.legs); let near1 = 9;
    for (const [n, torso] of TO.entries()) {
      const tw = angN(torso - r.yaw), low = Math.abs(tw) > .02 ? this.minWaist() : 0, sn = Math.sin(torso), cs = Math.cos(torso), sx = r.x + cs * sg * ARM.sh[0] - sn * ARM.sh[1], sz = r.z - sn * sg * ARM.sh[0] - cs * ARM.sh[1], dx = T.x - sx, dz = T.z - sz, lx = dx * cs - dz * sn + sg * (T.shift || 0), lz = dx * sn + dz * cs, X = sg * lx, a = G.y - S.shoulderLow, LF = o.lift != null ? [o.lift] : [];
      if (!LF.length) { const lo = clamp(a - .45, low, top), hi = clamp(a + .7, low, top); for (let v = lo; v <= hi + 1e-6; v += .07) LF.push(v); if (hi - LF.at(-1) > .02) LF.push(hi); }
      for (const lift of LF) { if (r.both && lift > S.highOne && long && o.lift == null) { /* 升高超过 80 cm 时两只手只能收短 */ } const y = G.y - S.shoulderLow - lift, R = hyp(y, lz); near1 = Math.min(near1, hyp(X, R)); if (hyp(X, R) > (long ? S.long + .018 : S.short + .026)) continue; const ex = long && !(r.both && lift > S.highOne), el = Math.atan2(y, -lz) / RAD;
        const YS = ARM.yaw ? Math.atan2(X, -lz) / RAD : 0; if (ARM.yaw && (YS < ARM.lim.s[0] || YS > ARM.lim.s[1])) continue;
        for (const q0 of ARM.yaw ? yawIK(hyp(X, lz), y) : ikTable(X, R, ex)) { let p = q0.p + (ARM.yaw ? 0 : el); if (ARM.yaw) q0.s = YS; else { while (p > 120) p -= 360; while (p < -190) p += 360; if (p > 120) continue; } const om = (q0.e + q0.w) * RAD, cy = ARM.yaw ? Math.sin(p * RAD + om) : Math.cos(om) * Math.cos(q0.s * RAD) * Math.sin(p * RAD) + Math.sin(om) * Math.cos(p * RAD); if (cy > (ARM.yaw ? y > .3 ? .3 : y < -.35 ? .06 : -.08 : -.08)) continue; /* 比肩高 30 cm 以上的毛巾架、柜面，手可以平着或稍微朝上伸过去 */ const t = q0.u + q0.f;
          C.push({ c: lift * (1 / S.mast + 1 / Math.min(S.mast, S.mastDown)) * .8 + t * 3 + (cy > -.35 ? 2 : cy > -.6 ? .7 : 0) + Math.abs(q0.e) / 160 + (ARM.yaw && q0.e > 0 ? 3 : 0) + Math.abs(q0.s) / (ARM.yaw ? 400 : 90) + n * 1.2 + (r.both ? Math.abs(p + q0.e + q0.w + 90) / 15 : 0), /* 两只手端：手尽量竖直朝下，这样拿起和放下时东西都是平的 */ q: { ...q0, p }, lift, torso, tw, rel: [lx, y, lz], n }); } }
    }
    if (!C.length) return { L: 9, why: near1 > (long ? S.long - .002 : S.short + .006) ? `要伸 ${cm(near1)}，超过${long ? '手臂最长的 ' + cm(S.long) : (r.legs ? '收短时的 ' : '没撑支腿时的 ') + cm(S.short)}` : '手臂弯不成能到那里的样子' };
    C.sort((a, b) => a.c - b.c); let bad = null, tries = 0, looked = 0; const why = {}, note = t => { const k = t.say || t.part + '|' + t.who; (why[k] ||= { n: 0, t }).n++; }, B = this.boxes(r.x, r.z).filter(b => near([b[0], b[1], b[4], b[5]], T.x, T.z, 1.3));
    /* 先只看肘、前臂中间、腕三个点，明显碰到的不细算 */
    const mid = (a, b, u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u], quick = c => { const P = armFK(c.q, sg), ta = c.torso, sn = Math.sin(ta), cs = Math.cos(ta), wn = Math.sin(c.tw), wc = Math.cos(c.tw), Y = S.shoulderLow + c.lift; for (const [p, R] of [[P.W, .027], [mid(P.K, P.W, .8), .021], [mid(P.K, P.W, .6), .021], [mid(P.K, P.W, .3), .021], [P.E, .027], [P.J, .03], [P.P, .03], [P.A, .023], [P.Q, .023], [mid(P.H, P.A, .5), .023]]) { const x = p[0] + sg * ARM.sh[0], z = p[2] - ARM.sh[1], X = r.x + x * cs + z * sn, Z = r.z - x * sn + z * cs, H = p[1] + Y; if (H < R) return { part: '手臂', who: '地面' }; for (const b of B) if (boxDist(X, H, Z, b) < R) return { part: '手臂', who: b.who }; if (H < (SELF.baseTop || .24)) { const rx = x * wc + z * wn, rz = -x * wn + z * wc; for (const b of SELF.base) if (boxDist(rx, H, rz, b) < R - .008) return { part: '手臂', who: '自己的车身' }; } } return null; };
    const seen = {}, ob = o.other !== undefined ? o.other : this.duo() || r.both ? null : this.shellOf(side === 'right' ? 'left' : 'right'), key = c => c.lift.toFixed(2) + c.n + '|' + Math.round(c.q.e / 25) + '|' + Math.round(c.q.w / 25) + '|' + Math.round(c.q.s / 25) + '|' + Math.round((c.q.u + c.q.f) * 5);
    for (const c of C) { if (tries >= (o.tries || 60) || ++looked > 2500) break; const kk = key(c); if (seen[kk]) continue; const f = quick(c); if (f) { note(f); continue; } seen[kk] = 1; tries++;
      const q = qRefine(c.q, c.rel, sg); if (!q) continue; const at = { x: r.x, z: r.z, yaw: r.yaw, waist: c.tw, lift: c.lift, legs: r.legs }, cx = { kind, other: ob, over: o.over }, t = this.hits(side, q, at, cx); if (t) { note(t); continue; }
      const H = this.above(side, q, c.rel, at, cx, o.up ?? .08); if (!H) { note({ part: '手臂', who: '旁边的东西' }); continue; }
      const g = { q, qh: H, ys: S.shoulderLow + c.lift, torso: c.torso, L: S.short + q.u + q.f, lx: c.rel[0], lz: c.rel[2], fwd: Math.max(.02, hyp(c.rel[0], c.rel[2])), lift: c.lift, at }; const no = o.test && o.test(g); if (no) { note({ say: no }); continue; } return g; }
    bad = Object.values(why).sort((a, b) => b.n - a.n)[0]; bad = bad && bad.t;
    return { L: 9, why: bad && bad.say ? bad.say : bad ? `${bad.part}会碰到${bad.who}，换了几种姿势都避不开` : '手臂弯不成能到那里的样子' };
  }
  /* 正上方的姿势，从它直着落下去 */
  above(side, q, rel, at, cx, up) { const sg = side === 'right' ? 1 : -1; for (const d of [up, up / 2]) { let p = q; const n = 4; for (let i = 1; i <= n && p; i++) p = qRefine(p, [rel[0], rel[1] + d * i / n, rel[2]], sg); if (p && this.sweepOk(side, q, p, at, cx)) return p; } return null; }
  /* 站在那里，从平时的姿势伸过去、再拿着东西收回来，整条路都走得通吗；升降的时候收着的手臂会不会刮到 */
  verify(side, g, T) { const at = g.at, H = this.hold[side], k0 = H ? H.kind : null, k1 = T.kind && !H ? T.kind : null, other = this.shellOf(side === 'right' ? 'left' : 'right', this.restQ(side === 'right' ? 'left' : 'right')), rest0 = this.duo() ? UP : this.restQ(side, k0), rest1 = this.restQ(side, k1); const okey = 'v' + QK.map(x => this.restQ(side === 'right' ? 'left' : 'right')[x]).join('/');
    for (let v = 0; v <= g.lift + .001; v += .05) for (const [k, q, kind] of [[side, rest0, k0], [side, rest1, k1], [side === 'right' ? 'left' : 'right', this.restQ(side === 'right' ? 'left' : 'right'), this.hold[side === 'right' ? 'left' : 'right'] && this.hold[side === 'right' ? 'left' : 'right'].kind]]) { const t = this.hits(k, q, { ...at, waist: 0, lift: v }, { kind, tol: .006 }); if (t) return `升降时${t.part}会刮到${t.who}`; }
    if (!this.way(side, rest0, g.qh, at, { kind: k0, other, okey })) return '手臂伸过去的路上避不开家具'; if (!this.way(side, g.qh, rest1, at, { kind: k1, other, okey })) return '拿着东西收回来的路上避不开家具'; return null; }
  /* 查表：按方向插值 */
  limit(r, T, both) { const t = REACH[(both ? 'both' : '') + (SPEC.noLegs ? (both ? 'Feet' : 'feet') : r.legs === 'corner' ? (both ? 'Feet' : 'feet') : r.legs === 'square' ? (both ? 'Square' : 'square') : both ? 'None' : 'none')], a = Math.abs(angN(this.bearing(T.x, T.z, r.x, r.z) - r.yaw)) / (Math.PI / 4), i = Math.min(3, Math.floor(a)); return both && (!t[i] || !t[i + 1] && a - i > .1) ? t[Math.round(a)] || 0 : t[i] + (t[i + 1] - t[i]) * (a - i); }
  tip(side, g, r, load) {
    if (SPEC.masses) return this.tipReal(side, g, r, load);
    const s = side === 'right' ? 1 : -1, w = g.torso - r.yaw, sn = Math.sin(w), cs = Math.cos(w), R = (x, z) => [x * cs + z * sn, -x * sn + z * cs], ux = (g.lx || 0) / (g.fwd || 1), uz = g.lz == null ? -1 : g.lz / (g.fwd || 1), S = SPEC, e = clamp((g.L - S.short) / 6, 0, 0.098), f = g.fwd / (g.L || 1);
    const ms = [[S.total - 2 * S.arm, 0, 0]], put = (m, l) => ms.push([m, ...R(s * S.shoulderSide + l * f * ux, -S.shoulderFwd + l * f * uz)]), H = 0.233 + 3 * e, T = H + 0.162 + 3 * e;
    if (S.gripTable) { const h = .253 + 3 * e, t = h + .182 + 3 * e; put(.52, 0); put(.3, .14); put(.239, .238 + 3 * e); put(.16, h + .08); put(.231, t + .02); put(.235, t + .11); [.07, .061, .052].forEach((m, i) => put(m, .16 + e * (i + 1))); [.052, .043, .034].forEach((m, i) => put(m, h + .1 + e * (i + 1))); } else { put(.48, 0); put(.38, .132); [.07, .061, .052].forEach((m, i) => put(m, .142 + e * (i + 1))); put(.103, .218 + 3 * e); put(.38, H + .08); [.052, .043, .034].forEach((m, i) => put(m, H + .096 + e * (i + 1))); put(.12, T + .02); put(.06, T + .07); put(.128, T + .115); } if (this.tray) ms.push([this.tray.reduce((a, o) => a + o.mass, 0), 0, S.gripTable ? TRAY.z : .111]); put(load, g.L);
    const other = this.duo() ? null : this.hold[s > 0 ? 'left' : 'right']; if (g.cb) { const q = Math.hypot(g.cb.p.x, g.cb.p.z), dx = g.cb.p.x / q, dz = g.cb.p.z / q; for (const [m, u] of [[S.arm * .45, .12], [S.arm * .3, .5], [S.arm * .25, .88]]) ms.push([m, ...R(-s * S.shoulderSide + dx * q * u, -S.shoulderFwd + dz * q * u)]); if (other) ms.push([other.mass, ...R(-s * S.shoulderSide + dx * q, -S.shoulderFwd + dz * q)]); } else if (other) ms.push([S.arm * .6, ...R(-s * S.shoulderSide, -.08)], [S.arm * .4 + other.mass, ...R(-s * S.shoulderSide, -.06 + this.r.arm[s > 0 ? 'left' : 'right'].z)]); else ms.push([S.arm, ...R(-s * S.shoulderSide, -.05)]);
    const Q = [[.272, .284], [-.272, .284]].concat(r.legs === 'square' ? [[HINGE[0] + LEG * Math.sin(SQ * RAD), LEG * Math.cos(SQ * RAD) - HINGE[1]], [-HINGE[0] - LEG * Math.sin(SQ * RAD), LEG * Math.cos(SQ * RAD) - HINGE[1]]] : [[-.272, -.29], [.272, -.29]]), K = [[.097, -.108], [.097, .108], [-.097, .108], [-.097, -.108]]; return tipRatio(ms, hull(r.legs ? Q.concat(K) : K));
  }
  /* 每一段手臂按关节角算出真实位置，再对支撑多边形取力矩。两只手一起端：两条手臂都伸着，各分一半 */
  tipReal(side, g, r, load) {
    const M = SPEC.masses, ms = [[M.base, 0, 0], [M.torso, 0, -.05]], tw = g.torso - r.yaw, sn = Math.sin(tw), cs = Math.cos(tw), both = r.both || this.duo();
    const arm = (k, q, extra) => { const sg = k === 'right' ? 1 : -1, P = armFK(q, sg), mid = (a, b) => a.map((v, i) => (v + b[i]) / 2); for (const [m, p] of [[M.shoulder, P.S], [M.upper, mid(P.H, P.A)], [M.elbow, P.E], [M.fore, mid(P.K, P.W)], [M.wrist, P.W], [M.hand, P.P], [extra, P.G]]) { const x = p[0] + sg * ARM.sh[0], z = p[2] - ARM.sh[1]; ms.push([m, x * cs + z * sn, -x * sn + z * cs]); } };
    const o = side === 'right' ? 'left' : 'right'; arm(side, g.q, both ? load / 2 : load); if (both) arm(o, g.q, load / 2); else { const h = this.hold[o]; arm(o, this.r.q[o], h ? h.mass : 0); }
    return tipRatio(ms, hull(SPEC.feet.map(p => p.slice())));
  }
  /* 先升到位再伸手，免得手臂刮到桌沿；升降、转头同时做 */
  /* 另一只手往反方向平伸，当配重。只在有用时做：前脚朝两侧又要伸长，或者升高超过 800 mm；身后不够 250 mm 就不做 */
  counter(side, g, r = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, legs: this.r.legs > .9 ? this.r.legMode : null }, force) {
    const s = side === 'right' ? 'left' : 'right', o = this.hold[s], long = g.L > SPEC.short + .005, sq = r.legs === 'square', fr = Math.abs(angN(Math.atan2(-g.lx, -g.lz) + g.torso - r.yaw)) * 57.3, c = { side: s, L: 0 }; g.cb = null; if (sq && SPEC.sideRule) return; /* 前脚朝两侧时只伸一只手，另一只收着，也不当配重 */
    if (!r.legs || !force && !(long && sq || g.ys - SPEC.shoulderLow > SPEC.highOne)) return; g.need = true; if (!SPEC.balance || this.one || o && o.full || sq && fr > 60 && fr < 120) return;
    const sg = s === 'right' ? 1 : -1, n = hyp(g.lx, g.lz) || 1, ux = -g.lx / n, sig = Math.asin(clamp(sg * ux, -.34, 1)) / RAD, at = { x: r.x, z: r.z, yaw: r.yaw, waist: angN(g.torso - r.yaw), lift: g.ys - SPEC.shoulderLow, legs: r.legs }, kind = o && o.kind, sh = this.shellOf(side, g.q, null);
    for (const L of [SPEC.long, .995, .845, .695, SPEC.short]) { const x = (L - SPEC.short) / 2, q = { p: -180, s: sig, e: 0, w: 0, u: x, f: x }; if (this.hits(s, q, at, { kind, other: sh }) || !this.way(s, this.restQ(s), q, at, { kind, other: sh, okey: 'cb' + QK.map(k => g.q[k].toFixed(1)).join('/') })) continue; const G = armFK(q, sg).G; c.L = L; c.q = q; c.p = { x: G[0], y: G[1], z: G[2] }; g.cb = c; return; }
  }
  /* 记下每次伸手有没有用配重、伸了多长。K4 没有 CAD 的翻倒表，用 tip 直接算，按手里 0.5 kg；95e0 的系数按新重量的 CAD 值：前脚朝两侧正前方 1.88，配重全伸 2.44，中间按旧表的比例插值 */
  steady(g, side) { if (!g.need) return; if (SPEC.gripTable) { const at = { yaw: this.r.yaw, legs: this.r.legMode }; (this.push ||= []).push({ sq: at.legs === 'square', cb: g.cb ? g.cb.L : 0, k: this.tip(side, g, at, .5), up: g.ys - SPEC.shoulderLow }); return; } const sq = this.r.legMode === 'square', F = [[0, 0], [.545, .375], [.695, .536], [.845, .696], [.995, .857], [1.133, 1]], L = g.cb ? g.cb.L : 0; let i = 0; while (i < F.length - 2 && L > F[i + 1][0]) i++; const f = F[i][1] + (F[i + 1][1] - F[i][1]) * (L - F[i][0]) / (F[i + 1][0] - F[i][0]); (this.push ||= []).push({ sq, cb: L, k: sq ? 1.88 + .56 * f : 0, up: g.ys - SPEC.shoulderLow }); }
  /* 收回时工作的那只手先收 */
  uncounter(side, g) { if (!g || !g.cb) return; const s = g.cb.side; this.armBg(s, () => this.restQ(s), 1, { gate: () => !this.lanes[side].length }); }
  async stretch(side, T, g) {
    await this.join('right', 'left'); if (g.ys - SPEC.shoulderLow > SPEC.driveLift) await this.clearPeople(); await this.waistTo(g.torso); this.mastBg(g.ys - SPEC.shoulderLow); this.headBg(this.bearing(T.x, T.z), clamp(Math.atan2(T.y - g.ys - .2, hyp(T.x - this.r.x, T.z - this.r.z)), -0.9, 0.4)); await this.join('mast', 'head'); this.counter(side, g, undefined, g.force); await this.sweepClear(g); this.steady(g, side); if (g.cb) { this.armBg(g.cb.side, g.cb.q); if (g.ys - SPEC.shoulderLow > SPEC.highOne) await this.join(g.cb.side); } /* 升得高时，配重手先到位，另一只手才伸 */
    const cx = g.over && { over: true }; await this.armTo(side, g.qh, cx); if (g.cb) await this.join(g.cb.side); await this.armTo(side, g.q, cx);
  }
  async pick(side, id) {
    await this.join(); await this.mayTouch(id); const m = this.mem.get(id), o = this.objs.find(q => q.id === id); if (this.hold[side]) throw new Refuse(SIDE[side] + '已经拿着东西'); if (m.kind === 'book' && SPEC.bookEdge && !m.two) return this.pickEdge(side, id);
    const T = this.tOf(m), g = this.reach(side, T); if (g.why) throw new Refuse(g.why);
    await this.stretch(side, T, g); this.grabs++; const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < 0.08 && Math.abs(o.y - m.y) < 0.1;
    let pl = near ? this.placeOf(o) : 'open', slid = true;
    if (near && pl !== 'open') { const S = this.rate(o, 'slide'); if (S && S.fail < this.failOf(o, pl)) { slid = await this.slideOut(o); if (slid) { pl = 'open'; Object.assign(m, { x: o.x, z: o.z }); } } }
    if (slid) await this.closeLook(near && o, pl); const cap = this.capOf(o, g.L);
    if (near && o.mass > cap) { const two = o.mass <= (o.kind === 'box' ? SPEC.loadBox : SPEC.loadTwo) && !this.one; if (two) m.two = true; else m.heavy = true; await this.rest(side); this.uncounter(side, g); throw new Refuse(`提不动：手上的力显示约 ${o.mass.toFixed(2)} kg，超过单手能拿的 ${cap} kg，已放回原处${two ? '，要两只手一起拿' : ''}`); }
    if (near) { const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, legs: this.r.legs > .9 ? this.r.legMode : null }; let k = this.tip(side, g, at, o.mass); if (k < SPEC.tipFactor && !g.cb) { this.counter(side, g, at, true); if (g.cb) { await this.sweepClear(g); await this.armTo(g.cb.side, g.cb.q); k = this.tip(side, g, at, o.mass); } } if (k < SPEC.tipFactor) { await this.rest(side); this.uncounter(side, g); throw new Refuse(`拿起后抗倾倒系数只有 ${k.toFixed(2)}，低于 ${SPEC.tipFactor}，已松手`); } }
    if (near && slid && this.rand() >= this.failOf(o, pl)) { this.hold[side] = o; o.tipped = false; m.inHand = side; if (o.mass > SPEC.load || o.full || o.kind === 'shirt') this.hard = (this.hard || 0) + 1; }
    else { this.misses++; if (near) {
      if (o.y > 0.05 && this.rand() < 0.4) { this.settle(o, this.r.x + (o.x - this.r.x) * 0.45, this.r.z + (o.z - this.r.z) * 0.45); o.how = 'dropped'; this.drops++; }
      else { const a = this.rand() * 6.28, w = this.whereOf(o.x, o.y, o.z), x = o.x + Math.cos(a) * 0.09, z = o.z + Math.sin(a) * 0.09; if (this.whereOf(x, o.y, z) === w && (w !== 'floor' || this.free(x, z, 0.05))) Object.assign(o, { x, z }); }
      this.on('objs'); } }
    this.belief[side] = id; await this.spend(0.5, 5, null, 'arm'); this.home(side, g); this.uncounter(side, g);
  }
  tOf(m, load) { return { x: m.x, y: m.y + Math.min(KINDS[m.kind].h, .1) / 2, z: m.z, y0: m.y, kind: m.kind, ...(load ? { load } : {}) }; }
  /* 先直着抬起来，再收回去 */
  home(side, g, more) { if (g && g.qh) this.armBg(side, g.qh); this.armBg(side, () => this.restQ(side), 1, more); }
  /* 贴墙或卡角的薄东西：手伸不进去，先按住往外滑，看一眼不够再滑 */
  async slideOut(o) { this.slides = (this.slides || 0) + 1; await this.spend(8, SPEC.armPower, null, 'arm'); if (this.rand() < this.rate(o, 'slide').fail) return false; for (const d of [.15, .2, .1, .25]) for (let i = 0; i < 8; i++) { const x = o.x + Math.cos(i * .785) * d, z = o.z + Math.sin(i * .785) * d, q = { ...o, x, z }; if (this.placeOf(q) !== 'open' || this.whereOf(x, o.y, z) !== this.whereOf(o.x, o.y, o.z) || hyp(x - this.r.x, z - this.r.z) > hyp(o.x - this.r.x, o.z - this.r.z) + .05 || this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - o.y) < .1 && hyp(p.x - x, p.z - z) < KINDS[p.kind].r + KINDS[o.kind].r)) continue; o.x = x; o.z = z; this.on('objs'); return true; } return false; }
  /* 两只手同时夹：只在四条支腿撑开、两边都在“双手”限值以内时用。先算好，算得通才动手 */
  planBoth(ids) { const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: 0, both: true, legs: this.r.legs > .9 ? this.r.legMode : null }, t = {}; if (this.one || !at.legs || this.hold.right || this.hold.left) return null;
    const P = ids.map(id => this.tOf(this.mem.get(id), .5)), a = this.reach('right', P[0], at), b = a.why ? a : this.reach('left', P[1], at); if (b.why) return null;
    for (const lift of [Math.max(a.lift, b.lift), Math.min(a.lift, b.lift)]) { const x = this.solve('right', P[0], at, { lift, torso: at.yaw }); if (x.why) continue; const y = this.solve('left', P[1], at, { lift, torso: at.yaw, other: this.shellOf('right', x.q, P[0].kind) }); if (y.why || [x, y].some(g => g.L > SPEC.long - .02 || g.L > SPEC.short + .001 && lift > SPEC.highOne) || this.verify('right', x, P[0]) || this.verify('left', y, P[1])) continue; t.right = { m: this.mem.get(ids[0]), T: P[0], g: x }; t.left = { m: this.mem.get(ids[1]), T: P[1], g: y }; return t; } return null; }
  async pickBoth(ids) {
    await this.join(); await this.mayTouch(...ids); const t = this.planBoth(ids), S = ['right', 'left']; if (!t) throw new Refuse('这两件不能两只手同时夹');
    if (Math.abs(this.r.waist) > .02) await this.waistTo(this.r.yaw); this.mastBg(t.right.g.lift); this.headBg(this.r.yaw, -.6); await this.join('mast', 'head'); for (const w of ['qh', 'q']) { for (const s of S) this.armBg(s, t[s].g[w]); await this.join('right', 'left'); if (w === 'qh') await this.closeLook(); }
    for (const s of S) { const { m } = t[s], o = this.objs.find(q => q.id === m.id); this.grabs++; const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < .08 && Math.abs(o.y - m.y) < .1; if (near && o.mass > SPEC.load) { if (o.mass <= this.capOf(o)) m.big = true; else if (o.mass <= SPEC.loadTwo) m.two = true; else m.heavy = true; } else if (near && this.rand() >= this.failOf(o, this.placeOf(o))) { this.hold[s] = o; o.tipped = false; m.inHand = s; } else this.misses++; this.belief[s] = m.id; }
    await this.spend(.5, 10, null, 'arm'); for (const s of S) this.home(s, t[s].g); this.on('objs');
  }
  /* ---------- 一只手拿平放的书：手指压着拖到桌边，露出约 43 mm，再夹住 ----------
     只在硬的台面上能这样做；床、沙发是软的，地上没有边 */
  hardTop(w) { const f = FURN[w]; return SPEC.bookEdge && !!f && w !== 'bed' && !f.bin && !f.flat && !f.inner && !f.spare; }
  /* 这本书能往哪几条边拖。d 是书边离桌边多远，只到测过的 400 mm */
  edgesOf(m) { const f = FURN[m.where], q = f.rect, H = .075, out = []; for (const [nx, nz, E, D] of [[-1, 0, [q[0], m.z], m.x - q[0]], [1, 0, [q[1], m.z], q[1] - m.x], [0, -1, [m.x, q[2]], m.z - q[2]], [0, 1, [m.x, q[3]], q[3] - m.z]]) { const d = Math.max(0, D - H); if (d > .4) continue; const e = { x: E[0] + nx * .02, z: E[1] + nz * .02 }, ox = e.x + nx * .13, oz = e.z + nz * .13; if (ox < .02 || oz < .02 || ox > HOUSE.x1 - .02 || oz > HOUSE.z1 - .02 || WALLS.some(w => inRect(w, ox, oz, .02)) || BLOCK.some(b => ox > b[0] && ox < b[1] && f.top > b[2] - .05 && f.top < b[3] + .05 && oz > b[4] && oz < b[5])) continue;
      if ([...this.mem.values()].some(p => { if (p.id === m.id || p.inHand || p.where !== m.where) return false; const dx = p.x - m.x, dz = p.z - m.z, along = dx * nx + dz * nz, side = Math.abs(dx * nz - dz * nx), R = KINDS[p.kind].r; return along > 0 && side < R + .09; })) continue; out.push({ nx, nz, d, e }); } return out.sort((a, b) => a.d - b.d); }
  /* 站在 at、用 side 这只手，能不能把书拖到边上再夹：书和桌边都要够得到，人在那条边的外侧，侧向的力矩不超过电机（拖要 15 牛） */
  edgeAt(m, at, side, g) { const S = SPEC, s = side === 'right' ? 1 : -1, tq = (P, h, n) => { const sn = Math.sin(h.torso), cs = Math.cos(h.torso), ax = P.x - (at.x + cs * s * S.shoulderSide - sn * S.shoulderFwd), az = P.z - (at.z - sn * s * S.shoulderSide - cs * S.shoulderFwd); return 15 * Math.abs(ax * n.nz - az * n.nx); };
    for (const n of this.edgesOf(m)) { if ((at.x - n.e.x) * n.nx + (at.z - n.e.z) * n.nz < .1 || tq(m, g, n) > S.sideNm) continue; const E = { x: n.e.x, y: m.y + .03, z: n.e.z, load: .45, y0: m.y }, h = this.reach(side, E, at); if (h.why || tq(E, h, n) > S.sideNm) continue; const drag = this.dragQ(side, g, n, n.d + .043); if (!drag) continue; return { ...n, E, g: h, drag }; } return null; }
  /* 手指压着书，从书那里直着拖 L 米：沿路的关节角，中间都不能碰到东西 */
  dragQ(side, g, n, L) { const sg = side === 'right' ? 1 : -1, c = Math.cos(g.torso), q = Math.sin(g.torso), lx = n.nx * c - n.nz * q, lz = n.nx * q + n.nz * c, G = armFK(g.q, sg).G, P = [g.q], N = Math.max(2, Math.ceil(L / .04)); for (let i = 1; i <= N; i++) { const d = L * i / N, p = qRefine(P.at(-1), [G[0] + lx * d, G[1], G[2] + lz * d], sg); if (!p || this.hits(side, p, g.at, { other: null })) return null; P.push(p); } return P; }
  async pickEdge(side, id) {
    const m = this.mem.get(id), o = this.objs.find(q => q.id === id), T = { x: m.x, y: m.y + .02, z: m.z, y0: m.y }, at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: this.r.waist, legs: this.r.legs > .9 ? this.r.legMode : null }, g = this.reach(side, T); if (g.why) throw new Refuse(g.why);
    const n = this.edgeAt(m, at, side, g); if (!n) throw new Refuse('平放的书要先拖到桌边才夹得住，站在这里够不到桌边');
    await this.stretch(side, T, g); this.grabs++; await this.closeLook(); this.belief[side] = id;
    const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < .08 && Math.abs(o.y - m.y) < .1, k = n.d <= .15 ? 'near' : n.d <= .25 ? 'mid' : 'far';
    if (!near) { this.misses++; await this.spend(.5, 5, null, 'arm'); this.home(side, g); this.uncounter(side, g); return; }
    /* 每拖一次：压住、拖、抬手 2 秒，再看一眼 3 秒，是假设；拖的速度按 0.1 米/秒。推得动的书 43/58 一次就够，其余 2 到 4 次 */
    o.stick ??= this.rand(); const stuck = o.stick < (this.fail ?? MEASURED['book|' + k].fail), N = stuck ? 4 : this.rand() < 43 / 58 ? 1 : 2 + Math.floor(this.rand() * 3), L = stuck ? 0 : n.d + .043, x = o.x, z = o.z; this.edged = (this.edged || 0) + 1; this.edgeBy ||= { near: 0, mid: 0, far: 0, stuck: 0 }; this.edgeBy[k]++; if (stuck) this.edgeBy.stuck++;
    for (let i = 0; i < N; i++) { const D = n.drag; await this.spend(2 + L / N / .1, SPEC.armPower, u => { o.x = x + n.nx * L * (i + u) / N; o.z = z + n.nz * L * (i + u) / N; if (!stuck) { const v = (i + u) / N * (D.length - 1), j = Math.min(D.length - 2, Math.floor(v)); this.setArm(side, qMix(D[j], D[j + 1], v - j)); } }, 'arm'); await this.spend(SPEC.close, 5, null, 'look'); } this.on('objs');
    if (stuck) { this.misses++; m.stuck = m.two = true; await this.rest(side); this.uncounter(side, g); this.belief[side] = 'empty'; throw new Refuse('手指压着也拖不动这本书，要两只手一起拿'); }
    Object.assign(m, { x: o.x, z: o.z }); this.uncounter(side, g); await this.rest(side); const at2 = { ...at, waist: this.r.waist }, h = this.reach(side, n.E, at2); if (h.why) throw new Refuse(h.why); await this.stretch(side, n.E, h); await this.closeLook();
    if (o.mass > .45) { m.stuck = m.two = true; await this.rest(side); this.uncounter(side, h); this.belief[side] = 'empty'; throw new Refuse(`这本书约 ${o.mass.toFixed(2)} kg，超过一只手能夹的 0.45 kg，要两只手一起拿`); }
    if (this.tip(side, h, at2, o.mass) < SPEC.tipFactor) { await this.rest(side); this.uncounter(side, h); this.belief[side] = 'empty'; throw new Refuse('拿起后抗倾倒不够，已松手'); }
    this.hold[side] = o; m.inHand = side; this.hard = (this.hard || 0) + 1; await this.spend(.5, 5, null, 'arm'); this.home(side, h); this.uncounter(side, h);
  }
  /* 两只手一起端一件：0.5 到 1 kg。两只手从两边合过来，两边都要够得到 */
  /* 两只手对称着动：人正对着目标，两只手一直隔 20 cm，所以两条手臂都在竖直平面里 */
  planTwo(P) { const r = this.r, at = { x: r.x, z: r.z, yaw: r.yaw, waist: 0, both: true, legs: r.legs > .9 ? r.legMode : null, ...P.at }; if (this.one || !at.legs) return { why: '两只手一起端，要先撑开四条支腿' }; const lim = this.limit(at, P, true), d = hyp(P.x - at.x, P.z - at.z); if (d > lim) return { why: lim ? `两只手一起在这个方向最多伸到离车身中心 ${(lim * 100).toFixed(0)} cm，再远会有翻倒危险` : '两只手一起朝这个方向伸，要先撑开四条支腿，不然会翻倒' };
    const face = angN(this.bearing(P.x, P.z, at.x, at.z) - at.yaw); if (Math.abs(face) * d > .03) return { why: '两只手一起端，车头要正对着它' }; const c = [Math.cos(at.yaw), Math.sin(at.yaw)], off = (P.x - at.x) * c[0] - (P.z - at.z) * c[1], g = this.solve('right', { ...P, kind: null, shift: ARM.sh[0] - off }, at, { torso: at.yaw, other: null, test: g => { if (Math.abs(g.q.s) > 1) return '两只手没法平行'; if (this.duo() && this.hold.right.kind === 'book' && Math.abs(g.q.p + g.q.e + g.q.w - this.om) > 20) return '书放下时不平'; g.q.s = g.qh.s = 0; if (this.tip('right', g, at, P.load ?? .5) < SPEC.tipFactor) return '两只手一起伸，抗倾倒不够'; const A = { ...at, lift: g.lift }; if (this.hitsTwo(g.q, A) || this.hitsTwo(g.qh, A)) return '两只手一起放不下，会碰到旁边'; const d2 = this.duo() && { kind: this.hold.right.kind, om: this.om }, o2 = !d2 && { kind: P.of || 'box', om: g.q.p + g.q.e + g.q.w }; /* 放下以后是空手抬起来 */ return ARM.yaw && !(this.wayTwo(g.qh, g.q, A, d2) && this.wayTwo(g.q, g.qh, A, o2)) ? '两只手最后伸下去的这一段避不开家具' : ''; } }); if (g.why) return { why: g.why };
    const D = this.duo() && { kind: this.hold.right.kind, om: this.om }, N = !D && { kind: P.of || 'box', om: g.q.p + g.q.e + g.q.w }, a = D ? this.duoQ() : UP, A = { ...at, lift: g.lift }; for (const [q0, q1, o] of [[a, g.qh, D], [g.qh, D ? UP : this.duoQ(), N]]) if (!this.wayTwo(q0, q1, A, o)) return { why: '两只手一起过去的路上避不开家具' }; for (let v = 0; v <= g.lift + .001; v += .05) if (this.hitsTwo(a, { ...at, lift: v }, .006, D)) return { why: '升降时会刮到旁边的家具' }; return { t: { right: g, left: g }, ys: g.ys, g }; }
  hitsTwo(q, at, tol, obj) { q = { ...q, s: 0 }; const o = { other: null, ...(tol != null ? { tol } : {}) }; const t = this.hits('right', q, at, o) || this.hits('left', q, at, o); if (t || !obj) return t; const s = Math.sin(at.yaw), c = Math.cos(at.yaw), B = this.boxes(at.x, at.z); for (const [y, z, R] of this.duoShape(q, obj)) { const Y = y + SPEC.shoulderLow + at.lift, b = B.find(b => R - boxDist(at.x + z * s, Y, at.z + z * c, b) > .005 && !b.bin) || SELF.torso.find(b => R - boxDist(0, y, z, b) > 0) || [...SELF.base, SELF.tray].find(b => R - boxDist(0, Y, z, b) > 0) || (R - Y > .005 ? { who: '地面' } : null); if (b) return { part: '两手端着的东西', who: b.who || '自己的车身' }; } return null; }
  /* 两只手中间的东西：书是 15 cm 宽的一块平板，箱子、筐是半径 6.5 cm 的球，跟着手一起转。om：夹住时手的角度，那时它是平的。返回 [高, 前后, 半径]，以躯干为准 */
  duoShape(q, obj) { const G = armFK(q, 1).G, z = G[2] - ARM.sh[1]; if (obj.kind !== 'book') return [[G[1], z, .065]]; const a = (q.p + q.e + q.w - obj.om) * RAD; return [-.075, -.0375, 0, .0375, .075].map(t => [G[1] + t * Math.sin(a), z - t * Math.cos(a), .016]); }
  wayTwo(a, b, at, obj) { a = { ...a, s: 0 }; b = { ...b, s: 0 }; const ok = (p, q) => { const n = Math.max(1, Math.ceil(qGap(p, q) / .03)); for (let i = 1; i <= n; i++) if (this.hitsTwo(qMix(p, q, i / n), at, null, obj)) return false; return true; }; if (this.hitsTwo(b, at, null, obj)) return null; if (ok(a, b)) return [a, b]; const key = 'two' + [at.x.toFixed(3), at.z.toFixed(3), at.yaw.toFixed(3), at.lift.toFixed(3), obj ? obj.kind + Math.round(obj.om) : '', ...QK.map(k => a[k].toFixed(2) + b[k].toFixed(2))], M = this.ways ||= new Map(); if (M.has(key)) return M.get(key); let best = null, L = 1e9; for (let p = -20; p <= (ARM.yaw ? 145 : 100); p += 15) for (let e = ARM.yaw ? -150 : 0; e <= 150; e += 30) for (const w of ARM.yaw ? [-100, -60, -20, 20, 60] : [-60, -20, 20, 60]) { const v = { p, s: 0, e, w, u: 0, f: 0 }, l = qGap(a, v) + qGap(v, b); if (l < L && !this.hitsTwo(v, at, null, obj) && ok(a, v) && ok(v, b)) { L = l; best = [a, v, b]; } } M.set(key, best); return best; }
  async moveTwo(q, obj) { await this.join('right', 'left'); const a = this.r.q.right, P = this.wayTwo(a, q, this.here(), obj) || (this.forced = (this.forced || 0) + 1, (this.forcedAt ||= []).push(['two', JSON.stringify(a), JSON.stringify(q), this.r.lift, obj]), [a, q]), T = this.wayTimes(P); if (T.at(-1) < .01) return; const f = this.follow('right', P, T), h = this.follow('left', P, T); await this.spend(T.at(-1) + .15, SPEC.armPower * 2, u => { f(u); h(u); }, 'arm'); }
  async twoTo(P) { await this.join(); const q = this.planTwo(P); if (q.why) throw new Refuse(q.why); await this.clearPeople(); if (Math.abs(this.r.waist) > .02) await this.waistTo(this.r.yaw); this.mastBg(q.g.lift); this.headBg(this.r.yaw, -.6); await this.join('mast', 'head'); const o = this.duo() && { kind: this.hold.right.kind, om: this.om }; await this.moveTwo(q.g.qh, o); await this.moveTwo(q.g.q, o); return q.g; }
  async lift2(id) {
    await this.mayTouch(id);
    const m = this.mem.get(id), o = this.objs.find(q => q.id === id); if (this.hold.right || this.hold.left) throw new Refuse('两只手一起端，要两只手都空着'); const G = await this.twoTo({ ...this.tOf(m, .5), press: m.kind === 'book', of: m.kind }); this.om = G.q.p + G.q.e + G.q.w; await this.closeLook(); this.grabs++;
    const near = o && !this.held(o) && hyp(o.x - m.x, o.z - m.z) < .08 && Math.abs(o.y - m.y) < .1; if (near && o.mass > (o.kind === 'box' ? SPEC.loadBox : SPEC.loadTwo)) { m.heavy = true; await this.moveTwo(G.qh); await this.moveTwo(UP); throw new Refuse(`两只手也提不动，约 ${o.mass.toFixed(1)} kg`); }
    if (near && this.rand() >= this.failTwo(o)) { this.hold.right = this.hold.left = o; o.tipped = false; m.inHand = 'right'; } else this.misses++; this.belief.right = id; this.belief.left = this.hold.left ? id + '✓' : 'empty'; await this.spend(.5, 10, null, 'arm'); const d = this.duo() && { kind: o.kind, om: this.om }; await this.moveTwo(G.qh, d); await this.moveTwo(d ? this.duoQ() : UP, d); this.on('objs');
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
  capOf(o, L = 0) { const far = L > (SPEC.short + SPEC.long) / 2; if (o && o.full) return SPEC.loadHandle; const G = SPEC.gripTable && o && ({ shoe: GRIP.shoe, cup: GRIP.cup, bottle: GRIP.neck, book: SPEC.bookEdge && [0, .45] })[o.kind], A = SPEC.armCap; return G ? Math.min(G[1], far ? A[2] : L > SPEC.short ? A[1] : A[0]) : far ? SPEC.loadFar : SPEC.load; }
  duo() { return !!this.hold.right && this.hold.right === this.hold.left; }
  slipOf(o) { return this.slip ?? ((o.kind !== 'book' ? this.rate(o, 'open') : SPEC.bookEdge && !this.duo()) ? 0 : ODDS.slip); }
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
  /* 手到筐上方：在自己身后。腰可以转过去 */
  traySpot(side, kind) { const r = this.r, legs = r.legs > .9 ? r.legMode : this.legMode(), T = { x: r.x + TRAY.z * Math.sin(r.yaw), z: r.z + TRAY.z * Math.cos(r.yaw), y0: .298, y: .298 + .045, kind }; let best = null, why = ''; for (const lg of [null, legs]) for (const w of [0, Math.PI, Math.PI / 2, -Math.PI / 2]) { const at = { x: r.x, z: r.z, yaw: r.yaw, waist: w, legs: lg }, g = this.solve(side, T, at, { torso: r.yaw + w, over: true, short: true, up: .05 }); if (g.why) { why = g.why; continue; } const v = this.verify(side, g, T); if (v) { why = v; continue; } const c = g.lift * (1 / SPEC.mast + 1 / Math.min(SPEC.mast, SPEC.mastDown)) + (w ? 2 + Math.abs(w) : 0) + (lg && r.legs < .9 ? SPEC.legs * 2 : 0); if (!best || c < best.c) best = { ...g, c, w, over: true }; } return best || { why }; }
  async overTray(side) { await this.join(); const g = this.traySpot(side, this.hold[side] && this.hold[side].kind); if (g.why) throw new Refuse('手到不了筐上方：' + g.why); await this.feetFor(g.lift); await this.liftTo(g.lift); await this.waistTo(this.r.yaw + g.w); const cx = { over: true }; await this.armTo(side, g.qh, cx); await this.armTo(side, g.q, cx); return g; }
  trayMass() { return (this.tray || []).reduce((a, o) => a + o.mass, 0); }
  needTray() { if (!this.tray) throw new Refuse('这次没有装收纳筐'); }
  async stash(side) {
    this.needTray(); await this.join(); const o = this.hold[side], T = this.tray; if (!o) { await this.check(side); throw new Refuse('手掌摄像头看到手里是空的'); }
    if (NOFIT[o.kind]) throw new Refuse(`放不进筐：${NOFIT[o.kind]}，筐里面只有 ${TRAY.size}`); if (o.full) throw new Refuse('杯子里有水，放进筐会洒，先倒掉');
    if (T.length && !!DIRTY[T[0].kind] !== !!DIRTY[o.kind]) throw new Refuse(`筐里是${DIRTY[T[0].kind] ? '脏' : '干净'}东西，不能和${DIRTY[o.kind] ? '脏' : '干净'}的混装`);
    if (T.length >= TRAY.count) throw new Refuse(`筐满了，一趟只装 ${TRAY.count} 件`); if (T.reduce((a, q) => a + q.mass, 0) + o.mass > TRAY.load) throw new Refuse(`筐会超重，上限 ${TRAY.load} kg`); const p = this.spotIn(o); if (SPEC.gripTable ? p.y + PACK[o.kind][1] / 2 > BIN.h : p.y + PACK[o.kind][1] > BIN.h + .035) throw new Refuse('筐满了，这件放进去会冒出筐沿太多');
    /* 升降柱先到筐沿上方，手再转到车后松开 */
    const g = await this.overTray(side); this.hold[side] = null; this.belief[side] = 'empty'; o.folded = false; const r = PACK[o.kind][0], U = Math.max(0, BIN.w / 2 - r), V = Math.max(0, BIN.d / 2 - r); o.b = { u: clamp(p.u + (this.rand() - .5) * .02, -U, U), v: clamp(p.v + (this.rand() - .5) * .02, -V, V), y: 9 }; T.push(o); this.settleTray(); this.peek_ = null;
    if (T.length >= TRAY.count && this.rand() < (this.fail ?? 1 - MEASURED['tray|over'].fail)) { T.pop(); delete o.b; this.drops++; this.spills = (this.spills || 0) + 1; o.how = 'dropped'; const y = this.r.yaw + 1.2; this.settle(o, this.r.x + Math.sin(y) * .4, this.r.z + Math.cos(y) * .4); this.remember(o, o.x, o.z); } else Object.assign(this.remember(o, 0, 0), { inHand: 'tray' }); this.on('objs'); await this.spend(.3, 5, null, 'arm');
    await this.offTray(side, g);
  }
  async offTray(side, g) { await this.armTo(side, g.qh, { over: true }); await this.rest(side); if (Math.abs(this.r.waist) > .02) await this.waistTo(this.r.yaw); if (this.r.lift > SPEC.driveLift) this.mastBg(SPEC.driveLift); }
  /* 低头看筐里：只报告看得见的 */
  async peek() {
    this.needTray(); await this.join('mast', 'right', 'left'); const back = this.r.yaw + this.r.waist + Math.PI; await this.feetFor(SPEC.stashLift); if (this.r.lift < SPEC.stashLift) this.mastBg(SPEC.stashLift); await this.headTo(back, -1.2, .8); await this.spend(SPEC.frame * 1.5, 0, null, 'look');
    this.peek_ = this.tray.filter(o => this.bare(o) >= .3).sort((a, b) => b.b.y - a.b.y).map(o => ({ id: o.id, name: this.label(o), place: this.trayPlace(o), top: this.bare(o) > .95 })); this.peekAt = this.t; return this.peek_;
  }
  seenIn(id) { if (!this.peek_) throw new Refuse('还不知道筐里现在是什么样，先看一眼筐（peek）'); const v = this.peek_.find(q => q.id === id); if (!v) throw new Refuse('刚才看筐时没看到它，应该被压在下面。看得见的有：' + (this.peek_.map(q => q.name).join('、') || '无') + '。先拿走或拨开上面的'); return v; }
  async take(side, id) {
    this.needTray(); const T = this.tray, o = T.find(q => q.id === id); if (this.hold[side]) throw new Refuse(SIDE[side] + '已经拿着东西'); const v = this.seenIn(id); if (!o) throw new Refuse('筐里没有这件东西');
    const g = await this.overTray(side); await this.closeLook(); this.grabs++; const ok = this.rand() >= (this.fail ?? MEASURED[T.at(-1) === o ? 'tray|top' : 'tray|under'].fail); if (ok) { this.hold[side] = o; T.splice(T.indexOf(o), 1); this.settleTray(); } else { this.misses++; this.trayMiss = (this.trayMiss || 0) + 1; const r = PACK[o.kind][0]; o.b.u = clamp(o.b.u + (this.rand() - .5) * .04, r - BIN.w / 2, BIN.w / 2 - r); o.b.v = clamp(o.b.v + (this.rand() - .5) * .04, r - BIN.d / 2, BIN.d / 2 - r); this.settleTray(); }
    this.peek_ = null; await this.offTray(side, g); await this.spend(SPEC.frame, 0, null, 'look'); this.on('objs'); if (!ok) return null; this.belief[side] = id + '✓'; Object.assign(this.remember(o, 0, 0), { inHand: side }); return o;
  }
  /* 用手指把看得见的一件拨到宽敞处：离开角落，也让出被压住的 */
  async nudge(side, id) {
    this.needTray(); const o = this.tray.find(q => q.id === id), v = this.seenIn(id); if (this.hold[side]) throw new Refuse(SIDE[side] + '拿着东西，拨不了'); const tg = await this.overTray(side); const ok = this.rand() >= ODDS.nudge, r = PACK[o.kind][0]; this.nudges = (this.nudges || 0) + 1;
    if (ok) { const U = Math.max(0, BIN.w / 2 - r), Q = Math.max(0, BIN.d / 2 - r), was = { ...o.b }; let best = null; for (const a of [-1, -.6, 0, .6, 1]) for (const c of [-1, -.6, 0, .6, 1]) { o.b = { u: a * U, v: c * Q, y: .5 }; const hid = this.tray.filter(q => q !== o).reduce((n, q) => n + (this.bare(q) < .7 ? 1 : 0), 0), wall = (Math.abs(a) > .7 && U > .02 ? .3 : 0) + (Math.abs(c) > .7 && Q > .02 ? .3 : 0), same = hyp(o.b.u - was.u, o.b.v - was.v) < .01 ? .2 : 0; const s = hid + wall + same; if (!best || s < best.s) best = { s, u: o.b.u, v: o.b.v }; } o.b = { u: best.u, v: best.v, y: .5 }; this.settleTray(); }
    this.peek_ = null; await this.offTray(side, tg); await this.headTo(this.r.yaw + this.r.waist, -.3, .5); this.on('objs'); return ok;
  }
  /* 把筐取下来整个倒出去：两只手都要空，四角支腿都撑开 */
  async dump(id) {
    this.needTray(); await this.join(); const L = this.tray.slice(); if (!L.length) throw new Refuse('筐是空的'); if (this.hold.right || this.hold.left) throw new Refuse('倒筐要两只手都空着'); if (this.one && this.trayMass() + TRAY.own > SPEC.load) throw new Refuse(`单手提筐的提手，连筐最多 ${SPEC.load} kg`); if (this.trayMass() + TRAY.own > TRAY.dump) throw new Refuse(`筐太重：连筐超过两只手能提的 ${TRAY.dump} kg，只能一件件拿`); if (!(this.r.legs > .9 && this.r.legMode === 'corner')) throw new Refuse('倒筐要先把四条支腿朝四角撑开'); const f = FURN[id]; let T; const stay = L.filter(() => TRAY.stay && this.rand() < TRAY.stay); for (const o of stay) L.splice(L.indexOf(o), 1); /* 偶尔有一件留在筐里没倒出来 */
    if (id === 'floor') { const y = this.r.yaw; T = { x: this.r.x - Math.sin(y) * .5, y: .1, z: this.r.z - Math.cos(y) * .5 }; if (!this.free(T.x, T.z, .12)) throw new Refuse('前面的地面不够宽'); } else { const q = f.inner || f.rect; T = { x: clamp(this.r.x, q[0] + .1, q[1] - .1), y: f.top + .1, z: clamp(this.r.z, q[2] + .1, q[3] - .1) }; if (f.bin) T = { x: (q[0] + q[1]) / 2, y: f.top + .08, z: (q[2] + q[3]) / 2 }; }
    T.load = 1; T.y0 = T.y - .05; const at = { x: this.r.x, z: this.r.z, yaw: this.r.yaw, waist: 0, legs: 'corner' }, a = this.one ? this.solve('right', T, at, { short: true, torso: at.yaw }) : this.planTwo({ ...T, press: true, basket: true }).g || this.planTwo({ ...T, press: true }); if (a.why) throw new Refuse('倒筐够不到：' + a.why);
    await this.waistTo(this.r.yaw); await this.liftTo(SPEC.stashLift); await this.spend(this.one ? 9 : 6, SPEC.armPower * 2, null, 'arm'); await this.liftTo(a.lift); if (this.one) { await this.armTo('right', a.qh); await this.armTo('right', a.q); } else { const N = { kind: 'box' }; await this.moveTwo(this.duoQ()); await this.moveTwo(a.qh, N); await this.moveTwo(a.q, N); } this.tray = stay; if (stay.length) this.settleTray(); this.peek_ = null; const far = !f && L.length && this.rand() < TRAY.roll ? L.find(o => PACK[o.kind][2]) || L[0] : null;
    for (const o of L) { delete o.b; this.mem.delete(o.id); if (f && f.bin) { Object.assign(o, { x: T.x + (this.rand() - .5) * .1, z: T.z + (this.rand() - .5) * .08, y: f.top - .03, how: 'placed' }); this.remember(o, o.x, o.z); continue; }
      const g = o === far ? .35 + 3 * this.rand() ** 3 : (PACK[o.kind][2] ? .3 : .16) * Math.sqrt(this.rand()) + .03, e = this.rand() * 6.28, x = T.x + g * Math.cos(e), z = T.z + g * Math.sin(e); if (f && inRect(f.inner || f.rect, x, z, -.03)) Object.assign(o, { x, z, y: f.top, how: 'placed' }); else { this.settle(o, x, z); o.how = 'dropped'; if (o === far) this.rolled = (this.rolled || 0) + 1; } if (!f) { o.how = 'dropped'; o.tipped = true; } }
    this.tips = (this.tips || 0) + 1;
    this.on('objs'); await this.spend(6, SPEC.armPower * 2, null, 'arm'); if (this.one) { await this.armTo('right', a.qh); await this.rest('right'); } else { await this.moveTwo(a.qh, { kind: 'box' }); await this.moveTwo(UP); } const y = this.bearing(T.x, T.z), N = this.news(); for (const t of [-.4, -.9]) { await this.headTo(y, t); N.add(this.shoot(y, t)); await this.spend(SPEC.frame, 0, null, 'look'); } return { N, n: L.length };
  }
  slot(id, o, side) { /* 家具上离机器人最近的空位 */
    const K = KINDS[o.kind], f = FURN[id], q = f.inner || f.rect; if (f.bin) { const n = this.objs.filter(p => this.whereOf(p.x, p.y, p.z) === id).length, C = []; for (let i = 0; i < 9; i++) { const v = (n + i) % 9, c = { x: (q[0] + q[1]) / 2 + [0, .05, -.05][v % 3], z: (q[2] + q[3]) / 2 + [0, .04, -.04][Math.floor(v / 3)], y: f.top - 0.03 }; if (!this.reach(side, { ...c, y: f.top + .04, y0: f.top, kind: o.kind, load: o.mass }).why) return c; C.push(c); } return C[0]; }
    if (this.duo()) { /* 两只手端着的，只能放在车头正前方那条线上 */ const y = this.r.yaw, mm = Math.min(.08, (q[1] - q[0]) / 2 - .001, (q[3] - q[2]) / 2 - .001); for (let d = .26; d < 1.3; d += .02) { const x = this.r.x - Math.sin(y) * d, z = this.r.z - Math.cos(y) * d; if (x < q[0] + mm || x > q[1] - mm || z < q[2] + mm || z > q[3] - mm || id === 'counter' && Math.abs(x - SINK.x) < .35 || this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - f.top) < .12 && hyp(p.x - x, p.z - z) < (p.folded ? .12 : KINDS[p.kind].r) + K.r)) continue; if (!this.planTwo({ x, y: f.top + .04, y0: f.top, z, load: o.mass, press: o.kind === 'book' }).why) return { x, z, y: f.top }; } return null; }
    const r = o.folded ? 0.12 : K.r, m = Math.min(r + 0.015, (q[1] - q[0]) / 2 - 0.001, (q[3] - q[2]) / 2 - 0.001), out = [];
    for (let x = q[0] + m; x <= q[1] - m + 1e-6; x += 0.05) for (let z = q[2] + m; z <= q[3] - m + 1e-6; z += 0.05) {
      if (id === 'counter' && Math.abs(x - SINK.x) < .35) continue; const d = hyp(x - this.r.x, z - this.r.z); if (d > 1.3) continue;
      if (this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - f.top) < 0.12 && hyp(p.x - x, p.z - z) < (p.folded ? 0.12 : KINDS[p.kind].r) + r)) continue;
      out.push({ x, z, y: f.top, d }); }
    out.sort((a, b) => a.d - b.d); /* 先试选站位时算通的那一点，再试最近的 24 个，最后在剩下的里隔着挑 24 个：只试最近的，会全挤在台面前沿，鞋就老放不上鞋架 */
    const A = this.aim && this.aim.id === id && inRect(q, this.aim.x, this.aim.z, .001 - m) && !this.objs.some(p => p !== o && !this.held(p) && Math.abs(p.y - f.top) < .12 && hyp(p.x - this.aim.x, p.z - this.aim.z) < (p.folded ? .12 : KINDS[p.kind].r) + r) ? [{ x: this.aim.x, z: this.aim.z, y: f.top, d: 0 }] : [], rest = out.slice(24), st = Math.max(1, rest.length / 24);
    for (const c of A.concat(out.slice(0, 24), Array.from({ length: Math.min(24, rest.length) }, (_, i) => rest[Math.floor(i * st)]))) { const T = { x: c.x, y: f.top + .04, y0: f.top, z: c.z, load: o.mass, kind: o.kind }, g = this.reach(side, T); if (!g.why && !this.verify(side, g, T)) return c; } return out[0];
  }
  async place(side, id) {
    await this.join(); const o = this.hold[side]; if (!o) { await this.check(side); throw new Refuse('手掌摄像头看到手里是空的，没有东西可放'); } let p; const duo = this.duo(); if (duo && o.full) throw new Refuse('杯子有水，先倒掉');
    if (id === 'floor') { const y = this.r.yaw, k = duo ? 0 : (side === 'right' ? 1 : -1) * ARM.sh[0], P = d => ({ x: this.r.x - Math.sin(y) * d + Math.cos(y) * k, z: this.r.z - Math.cos(y) * d - Math.sin(y) * k, y: 0 }); p = P(.5); for (const d of [.5, .56, .62, .7, .46]) { const q = P(d), T = { ...q, y: .04, y0: 0, load: o.mass, kind: o.kind, press: duo && o.kind === 'book' }; if (this.free(q.x, q.z, .08) && !this.objs.some(v => !this.held(v) && v.y < .05 && hyp(v.x - q.x, v.z - q.z) < KINDS[v.kind].r + KINDS[o.kind].r) && !(duo ? this.planTwo(T) : this.reach(side, T)).why) { p = q; break; } } if (!this.free(p.x, p.z, .08)) throw new Refuse('前面的地面放不下'); }
    else { const q = FURN[id].rect; if (hyp(clamp(this.r.x, q[0], q[1]) - this.r.x, clamp(this.r.z, q[2], q[3]) - this.r.z) > 1.1) throw new Refuse('离' + FURN[id].name + '太远，先走过去'); p = this.slot(id, o, side); if (!p) throw new Refuse(FURN[id].name + '上，手够得到的范围里没有空位'); }
    const T = { x: p.x, y: (id !== 'floor' && FURN[id].bin ? FURN[id].top : p.y) + 0.04, y0: id !== 'floor' && FURN[id].bin ? FURN[id].top : p.y, z: p.z, load: o.mass, kind: o.kind, press: duo && o.kind === 'book' }, /* 进筐的在筐沿上方松手，和选站位时算的一样高 */ g = duo ? this.planTwo(T) : this.reach(side, T); if (g.why) throw new Refuse(`放不到${this.whereName(id)}：` + g.why);
    if (!duo) { const v = this.verify(side, g, T); if (v) throw new Refuse(`放不到${this.whereName(id)}：` + v); } if (duo) { await this.twoTo(T); const q = side === 'right' ? 'left' : 'right'; this.hold[q] = null; this.belief[q] = 'empty'; } else await this.stretch(side, T, g); this.hold[side] = null; this.belief[side] = 'empty';
    if (o.kind === 'shoe' && id === 'rack' && this.rand() < (this.fail ?? 1 - WEAK.rack[0] / WEAK.rack[1])) { this.rackMiss = (this.rackMiss || 0) + 1; this.drops++; o.how = 'dropped'; this.mem.delete(o.id); this.settle(o, p.x + (this.r.x - p.x) * .55, p.z + (this.r.z - p.z) * .55); this.home(side, g); this.uncounter(side, g); await this.join('right', 'left'); return null; }
    Object.assign(o, { x: p.x, y: p.y, z: p.z, how: 'placed', rot: o.kind === 'shoe' ? -1.57 : ['shirt', 'towel', 'book'].includes(o.kind) ? 0 : o.rot }); this.on('objs');
    this.remember(o, p.x, p.z); await this.spend(0.4, 5, null, 'arm'); if (duo) { await this.moveTwo(g.g.qh); await this.moveTwo(UP); return o; } this.home(side, g); this.uncounter(side, g); await this.join('right', 'left'); return o;
  }
  async pour(side) {
    await this.join();
    const o = this.hold[side]; if (!o || o.kind !== 'cup') throw new Refuse('这只手没有拿着杯子'); if (!o.full) throw new Refuse('杯子已经是空的');
    if (this.duo()) { const G = await this.twoTo(SINK2()); await this.spend(6, 20, u => o.pour = Math.sin(Math.PI * u) * 2.1, 'arm'); o.pour = 0; dry(o); const m = this.mem.get(o.id); if (m) { m.state = '空杯'; m.two = false; m.inHand = 'right'; } this.hold.left = null; this.belief.left = 'empty'; await this.moveTwo(G.qh); await this.rest('right'); await this.rest('left'); return; }
    const TS = { ...SINK, y0: SINK.y - .05, kind: 'cup' }, g = this.reach(side, { ...TS, load: o.mass }); if (g.why) throw new Refuse('够不到水槽：' + g.why); await this.stretch(side, TS, g); await this.spend(5, 10, u => o.pour = Math.sin(Math.PI * u) * 2.1, 'arm'); o.pour = 0; dry(o); const m = this.mem.get(o.id); if (m) m.state = '空杯'; this.home(side, g); this.uncounter(side, g); await this.join(side);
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
  /* K5：还没有保存。整机、电池、速度上限来自 CAD 23:25 之后的几行；伸手先用 K4 的，等 K5 READY 再换。
     支腿 135° 按 15°/秒是 9 秒，踩实 2 秒是假设；肘往回折 20°/秒；升降柱往下全程 40 mm/秒 */
  K5: { id: '未保存', SPEC: { short: .594, long: 1.182, total: 21.6, arm: 2.055, waistLift: .112, waistLiftTray: .112, stashLift: .274, radius: .21, radiusTray: .25, sideRule: true, gripTable: true, pressShort: true, bookEdge: true, drive: .3, fast: .6, mastDown: .04, foldRate: 20, legs: 11, battery: 97, armCap: [2.49, 1.49, .99], sideNm: 14 },
    TRAY: { litres: 1.7, own: .19, load: 1.5, dump: 1.7, z: .153, tipOnly: true, roll: 8 / 60, stay: 2 / 180, size: '12.5 × 17 cm，深 7.8 cm' }, BIN: { w: .125, d: .170, h: .078 }, reach: .049 },
  /* V6 轻量版：直径 36 cm 的圆底盘，两个驱动轮加四个万向轮，没有支脚、配重、转腰、收纳筐；升降柱两节，每节走一半；手臂不伸缩。
     手沿用 K5 的手和 K4 的指垫。头装在里面那节的顶上，所以升得只有肩的一半快。重量是估计，等图纸出来再换。
     升 160、降 80 毫米/秒是假设。杯子改放厨房台面，因为够不到 1.5 米高柜 */
  V6: { id: '草稿', SPEC: { noLegs: true, noWaist: true, noTray: true, feetRule: false, sideRule: false, balance: false, gripTable: true, bookEdge: true, legs: 0,
      shoulderLow: .245, lift: .85, short: .723, long: .723, load: .5, loadFar: .5, loadHandle: .55, loadTwo: .8, loadBox: .8, armCap: [1, 1, 1], sideNm: 14, total: 10.9, arm: 1.65,
      camLow: .70, camRate: .5, scan: .7, drive: .3, fast: .6, mast: .16, mastDown: .08, mastN: 70, battery: 120, radius: .225, body: .18, highOne: 9,
      masses: { base: 6.95, torso: .65, shoulder: .45, upper: .38, elbow: .22, fore: .13, wrist: .21, hand: .26 },
      feet: [[.158, 0], [.079, -.137], [-.079, -.137], [-.158, 0], [-.079, .137], [.079, .137]] },
    TRAY: {}, BIN: {}, ext: 0, cup: 'counter', ARM: { up: .27, fore: .28 }, up: { p: 80, s: 0, e: 151, w: 40, u: 0, f: 0 },
    SELF: { base: [[.18, .062], [.165, .09], [.139, .129], [.09, .165], [.062, .18]].map(([a, b]) => [-a, a, .012, .11, -b, b]), torso: [[-.072, .072, -.049, .035, -.092, -.034]], mast: { w: .034, back: .032, front: .036, top: .63, head: [.055, .12, .045] } } },
};
DESIGN.V7 = { id: '草稿', SPEC: { ...DESIGN.V6.SPEC, shoulderLow: .55, lift: 0, short: .723, long: .723, armCam: true, camLow: .80, camRate: 0, scan: 0, total: 9.6, arm: 1.95,
      masses: { base: 5, torso: .7, shoulder: .66, upper: .15, elbow: .36, fore: .25, wrist: .15, hand: .38 } }, TRAY: {}, BIN: {}, ext: 0, cup: 'counter',
    ARM: { yaw: 1, fwd: .05, hinge: 0, off: 0, foff: 0, up: .29, fore: .302, qo: .03, lim: { p: [-60, 150], s: [-60, 170], e: [-140, 125], w: [-100, 100] } /* 图纸上关节能转的范围 */, R: { upper: .024, elbow: .03, motor: .029, fore: .021, wrist: .026, palm: .027, finger: .014 } },
    up: { p: 120, s: 0, e: -150, w: -60, u: 0, f: 0 }, SELF: null };
{ const E = { H7: .45, L7: .30, B7: .22, LEN: '.29,.315', HAND: .142, ...(typeof process !== 'undefined' && process.env || {}) }, V = DESIGN.V7, H = V.SPEC.shoulderLow = +(E.H7 || .55); if (E.LEN) { const [a, b] = E.LEN.split(',').map(Number); Object.assign(V.ARM, { up: a, fore: b }); } if (E.HAND) Object.assign(V.ARM, { hand: +E.HAND, tip: +(+E.HAND + .026).toFixed(3) }); /* 手腕到夹爪中心、到指尖 */ V.SPEC.short = V.SPEC.long = +(V.ARM.fwd + V.ARM.up + V.ARM.fore + (V.ARM.hand || ARM.hand)).toFixed(4); V.SPEC.camLow = +(H + .25).toFixed(3); const B7 = +(E.B7 || .18), k7 = B7 / .18; V.SPEC.body = B7; V.SPEC.feet = DESIGN.V6.SPEC.feet.map(p => p.map(v => +(v * (B7 - .022) / .158).toFixed(3))); if (E.M7) V.SPEC.masses.base = +E.M7;
  /* 圆底盘、一根固定短柱、两个肩座（竖轴电机竖着装在肩下面） */
  V.SELF = { base: [...DESIGN.V6.SELF.base.map(q => q.map((v, i) => i === 2 || i === 3 ? v : +(v * k7).toFixed(4))), [-.045, .045, .11, H - .11, -.085, .005], [-.13, .13, H - .11, H - .06, -.09, -.03]], baseTop: H + .1, torso: [] };
  if (+E.L7) { /* 短柱能升 L7 米：肩座跟着升 */ V.SPEC.lift = +E.L7; V.SPEC.camRate = 1; V.SPEC.masses.base += 1; V.SPEC.total += 1; V.SELF.torso = [V.SELF.base.pop().map((v, i) => i === 2 || i === 3 ? +(v - H).toFixed(3) : v)]; } }
const UP0 = { ...UP }, SELF0 = JSON.stringify(SELF), ARM0 = JSON.stringify(ARM), CUP0 = [KINDS.cup.home, KINDS.cup.rule];
function use(name) {
  const D = DESIGN[name], b = JSON.parse(BASE); Object.assign(SPEC, b.SPEC, D.SPEC); Object.assign(TRAY, b.TRAY, D.TRAY); Object.assign(BIN, b.BIN, D.BIN); SPEC.name = name; SPEC.id = D.id; for (const k of ['masses', 'feet', 'body']) if (!(D.SPEC && k in D.SPEC)) delete SPEC[k];
  delete SELF.mast; delete SELF.baseTop; delete ARM.yaw; Object.assign(SELF, JSON.parse(SELF0), D.SELF); Object.assign(ARM, JSON.parse(ARM0), D.ARM); ARM.ext = D.ext ?? ARM.ext; Object.assign(UP, UP0, D.up); for (const k in CARRY) delete CARRY[k]; IKT.clear(); World.pts = null;
  [KINDS.cup.home, KINDS.cup.rule] = D.cup ? [D.cup, '空杯放到厨房台面；有水的不碰，你说过是凉的才先到水槽倒掉再放'] : CUP0; load(RATES[name] ? name : 'K5'); World.dist = World.grid = null;
  for (const k in REACH) REACH[k] = b.REACH[k].map(v => !D.reach || v === .998 || !['feet', 'square', 'bothFeet'].includes(k) ? v : +(v + D.reach).toFixed(3)); /* 0.998 受翻倒限制，不随手臂变长；K4 没有单独算过翻倒表 */
  if (SPEC.noLegs) for (const k in REACH) REACH[k] = [9, 9, 9, 9, 9]; /* 直接用 tip 算，不查表 */
  if (SPEC.sideRule) REACH.bothSquare = [0, 0, 0, 0, 0];
  if (ARM.yaw) Object.assign(UP, carryFor());
}
if (typeof process !== 'undefined' && process.env && process.env.LEN && process.env.DESIGN !== 'V7') { const [a, b] = process.env.LEN.split(',').map(Number), L = +(ARM.hinge + a + b + ARM.hand).toFixed(4); DESIGN.V6.ARM = { up: a, fore: b }; DESIGN.V6.SPEC.short = DESIGN.V6.SPEC.long = L; DESIGN.V6.up = process.env.UPQ ? JSON.parse(process.env.UPQ) : undefined; } /* 试手臂长度 */
if (typeof process !== 'undefined' && process.env && process.env.LIFT) { const L = +process.env.LIFT, V = DESIGN.V6; V.SPEC.camLow += (L - V.SPEC.lift) / 2; V.SELF.mast.top += (L - V.SPEC.lift) / 2; V.SPEC.lift = L; }
use((typeof process !== 'undefined' && process.env && process.env.DESIGN) || 'K4');
root.TidyWorld = { selfPen, outOf, carryFor, duoFor, World, HOUSE, ROOMS, DOORS, WALLS, FURN, KINDS, SPEC, TRAY, NOFIT, REACH, ODDS, MEASURED, RATES, GRIP, use, homeId, LEAVE, DROPS, WEAK, PLACE, BIN, PACK, VOL, DIRTY, SINK, DOCK, HINGE, LEG, SQ, ARM, HELD, UP, STOW, SOLID, SELF, mastBoxes, armFK, armShell, boxDist, segDist, qMix, Refuse, SIDE, angN, inRect, clamp, roomOf, rng };
})(typeof window !== 'undefined' ? window : globalThis);
