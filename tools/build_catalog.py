#!/usr/bin/env python3
"""读取各资源的 meta.json，生成 catalog.json、docs/catalog.md、docs/catalog/ 和 README 里的徽章与预览，并检查缺漏。只用标准库。"""
import json, struct, sys
from pathlib import Path
from urllib.parse import quote
ROOT = Path(__file__).resolve().parent.parent
USES = {'game': '游戏', 'print': '3D 打印'}
CATS = {'characters': '角色', 'creatures': '生物', 'buildings': '建筑', 'scenes': '场景', 'props': '道具', 'weapons': '武器', 'furniture': '家具', 'facilities': '设施', 'vehicles': '载具',
        'nature': '自然', 'fruits': '水果', 'vegetables': '蔬菜', 'vfx': '特效', 'animations': '动作', 'textures': '贴图', 'figures': '摆件', 'articulated': '可动模型',
        'functional': '实用件', 'parts': '通用件'}
NEED = ('name', 'summary', 'platforms', 'styles', 'themes', 'status', 'license', 'cover', 'models')
MAIN = {'.glb', '.fbx', '.blend', '.3mf', '.step', '.stl', '.vrm', '.usdz'}
problems = []

def glb(path):
    b = path.read_bytes()
    j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    uses = {}
    for n in j.get('nodes', []):
        if 'mesh' in n: uses[n['mesh']] = uses.get(n['mesh'], 0) + 1
    tris = 0
    for i, m in enumerate(j.get('meshes', [])):
        for p in m['primitives']:
            k = p.get('indices', p['attributes']['POSITION'])
            tris += j['accessors'][k]['count'] // 3 * uses.get(i, 0)
    return tris, [a.get('name', '') for a in j.get('animations', [])]

rows = []
for meta in sorted(ROOT.glob('*/*/*/meta.json')):
    d = meta.parent; use, cat, aid = d.relative_to(ROOT).parts
    if use not in USES: continue
    m = json.loads(meta.read_text('utf8')); rel = d.relative_to(ROOT).as_posix()
    miss = [k for k in NEED if not m.get(k)]
    if cat not in CATS: problems.append(f'{rel}: 未知分类 {cat}')
    if miss: problems.append(f'{rel}: meta.json 缺少 {", ".join(miss)}'); continue
    if not (d / 'README.md').exists(): problems.append(f'{rel}: 缺少 README.md')
    if m['license'] != 'MIT' and not (d / 'LICENSE').exists(): problems.append(f'{rel}: 协议不是 MIT，需要附上 LICENSE 文件')
    if not (d / m['cover']).exists(): problems.append(f'{rel}: 找不到封面 {m["cover"]}')
    files = [dict(path=f.relative_to(ROOT).as_posix(), size=f.stat().st_size) for s in ('model', 'apps')
             for f in sorted((d / s).rglob('*')) if f.is_file() and f.suffix.lower() in MAIN]
    for f in d.rglob('*'):
        if f.is_file() and f.stat().st_size > 100e6: problems.append(f'{f.relative_to(ROOT)}: 超过 100 MB，需要 Git LFS')
    fmts = sorted({Path(f['path']).suffix[1:].upper() for f in files})
    for x in m['models']:
        src = d / x['file']
        if not src.exists(): problems.append(f'{rel}: 找不到模型 {x["file"]}'); continue
        thumb = d / 'preview' / 'thumbs' / (x['id'] + '.jpg')
        if not thumb.exists(): problems.append(f'{rel}: 缺少缩略图 {x["id"]}，运行 tools/thumbs.py')
        tris, anims = glb(src)
        rows.append(dict(id=x['id'], name=x['name'], note=x.get('note', ''), asset=m['name'], asset_id=aid, dir=rel, use=USES[use], category=CATS.get(x.get('category', cat), cat),
            platforms=m['platforms'], styles=m['styles'], themes=m['themes'], status=m['status'], license=m['license'], summary=m['summary'], specs=m.get('specs', {}),
            backdrop=m.get('backdrop', '#dddddd'), file=f'{rel}/{x["file"]}', thumb=thumb.relative_to(ROOT).as_posix(), size=src.stat().st_size,
            triangles=tris, animations=anims, animation=x.get('animation', ''), orbit=x.get('orbit', '-30deg 72deg auto'), exposure=x.get('exposure', 1), formats=fmts, files=files))
ids = [r['id'] for r in rows]
problems += [f'模型 id 重复：{i}' for i in sorted({i for i in ids if ids.count(i) > 1})]
(ROOT / 'catalog.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n', 'utf8')

# 完整清单：docs/catalog.md 是目录，docs/catalog/<类型>.md 是各类明细。GitHub 只显示 README 和 Markdown 的前 500 KB，所以要分页
n_assets = len({r['dir'] for r in rows})
PAGE = 500  # 每页最多这么多个模型
OUT = ROOT / 'docs' / 'catalog'; OUT.mkdir(exist_ok=True)
AUTO = '本页由 `tools/build_catalog.py` 自动生成，请不要手改。'
kinds = {}
for r in rows: kinds.setdefault(tuple(r['dir'].split('/')[:2]), []).append(r)
index = ['# 完整清单', '', f'共 {n_assets} 个资源、{len(rows)} 个模型。{AUTO}', '', '[返回首页](../README.md) · [在线预览](https://qiaob.github.io/3d-resources/)', '']
pages = {}
for use in USES:
    K = {c: kinds[use, c] for c in CATS if (use, c) in kinds}
    if not K: continue
    index += [f'## {USES[use]}', '', '| 类型 | 模型数 | 清单 |', '|---|--:|---|']
    for c, R in K.items():
        n = -(-len(R) // PAGE); names = [f'{c}.md' if i == 0 else f'{c}-{i + 1}.md' for i in range(n)]
        index.append(f'| {CATS[c]} | {len(R)} | ' + ' · '.join(f'[{"查看" if n == 1 else f"第 {i + 1} 页"}](catalog/{f})' for i, f in enumerate(names)) + ' |')
        for i, f in enumerate(names):
            nav = '[全部类型](../catalog.md) · [在线预览](https://qiaob.github.io/3d-resources/)' + ''.join(f' · [第 {q + 1} 页]({g})' for q, g in enumerate(names) if q != i)
            out = [f'# {CATS[c]}' + (f'（第 {i + 1} 页，共 {n} 页）' if n > 1 else ''), '', f'共 {len(R)} 个模型。{AUTO}', '', nav, '', '| 预览 | 模型 | 风格 | 三角面 | 格式 | 状态 |', '|---|---|---|--:|---|---|']
            for r in R[i * PAGE:(i + 1) * PAGE]:
                sub = '' if r['name'] in r['asset'] else f'<br>属于 {r["asset"].split()[0]}'
                out.append(f'| <a href="../../{r["dir"]}"><img src="../../{r["thumb"]}" width="120" alt="{r["name"]}"></a> | [{r["name"]}](../../{r["dir"]}){sub} | {"、".join(r["styles"])} | {r["triangles"]:,} | {" / ".join(r["formats"])} | {r["status"]} |')
            pages[f] = '\n'.join(out) + '\n'
    index.append('')
(ROOT / 'docs' / 'catalog.md').write_text('\n'.join(index).rstrip() + '\n', 'utf8')
for f in OUT.glob('*.md'):
    if f.name not in pages: f.unlink()
for f, text in pages.items(): (OUT / f).write_text(text, 'utf8')

# 首页：徽章和缩略图。每个资源一格，资源很少的分类合并成一组
COLS = 5
SHOW = 10  # 每类只显示这么多，其余放在完整清单里
firsts = {}
for r in rows: firsts.setdefault(r['dir'], r)
groups = {}
for r in firsts.values(): groups.setdefault(CATS[r['dir'].split('/')[1]], []).append(r)
groups = {k: groups[k] for k in CATS.values() if k in groups}
few = [k for k, v in groups.items() if len(v) < 3]
if len(few) > 1:
    merged = [r for k in few for r in groups.pop(k)]
    groups = {'、'.join(few): merged, **groups}
def cell(r):
    name = r['asset'].split()[0]
    return f'<td align="center" width="{100 // COLS}%"><a href="{r["dir"]}"><img src="{r["thumb"]}" width="100%" alt="{name}"><br>{name}</a></td>'
grid = []
for k, v in groups.items():
    grid += [f'### {k}（{len(v)}）' if len(v) > SHOW else f'### {k}', '', '<table>']
    for i in range(0, len(v[:SHOW]), COLS): grid.append('<tr>' + ''.join(map(cell, v[:SHOW][i:i + COLS])) + '</tr>')
    grid += ['</table>', '']
    if len(v) > SHOW: grid += [f'[查看全部 {len(v)} 个](docs/catalog/{v[0]["dir"].split("/")[1]}.md)', '']
badge = lambda label, value, color: f'<img src="https://img.shields.io/badge/{quote(label)}-{quote(value)}-{color}" alt="{label} {value}">'
CHECK = 'https://github.com/qiaob/3d-resources/actions/workflows/check.yml'
badges = [f'<a href="{CHECK}"><img src="{CHECK}/badge.svg?branch=main" alt="检查"></a>', f'<a href="docs/catalog.md">{badge("资源", str(n_assets), "d9822b")}</a>', f'<a href="docs/catalog.md">{badge("模型", str(len(rows)), "d9822b")}</a>', badge('格式', 'GLB | FBX | STL | 3MF', '4a7c59'), f'<a href="LICENSE">{badge("协议", "MIT", "3b6ea5")}</a>']
p = ROOT / 'README.md'; s = p.read_text('utf8')
def put(s, key, body):
    a, b = f'<!-- {key}:start -->', f'<!-- {key}:end -->'
    return s[:s.index(a) + len(a)] + '\n' + body + '\n' + s[s.index(b):]
s = put(s, 'badges', '\n'.join(badges)); s = put(s, 'catalog', '\n' + '\n'.join(grid)); p.write_text(s, 'utf8')
print(f'{len({r["dir"] for r in rows})} 个资源，{len(rows)} 个模型')
for x in problems: print('!', x)
sys.exit(bool(problems))
