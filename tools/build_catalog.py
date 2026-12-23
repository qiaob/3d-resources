#!/usr/bin/env python3
"""读取各资源的 meta.json，生成 catalog.json 和 README 里的清单，并检查缺漏。只用标准库。"""
import json, struct, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
USES = {'game': '游戏', 'print': '3D 打印'}
CATS = {'characters': '角色', 'creatures': '生物', 'buildings': '建筑', 'scenes': '场景', 'props': '道具', 'vehicles': '载具',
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

out = []
for use in USES.values():
    R = [r for r in rows if r['use'] == use]
    if not R: continue
    out += [f'### {use}', '', '| 预览 | 模型 | 分类 | 风格 | 三角面 | 格式 | 状态 |', '|---|---|---|---|---|---|---|']
    for r in R:
        sub = '' if r['name'] in r['asset'] else f'<br>属于 {r["asset"].split()[0]}'
        out.append(f'| <a href="{r["dir"]}"><img src="{r["thumb"]}" width="140"></a> | [{r["name"]}]({r["dir"]}){sub} | {r["category"]} | {"、".join(r["styles"])} | {r["triangles"]:,} | {" / ".join(r["formats"])} | {r["status"]} |')
    out.append('')
p = ROOT / 'README.md'; s = p.read_text('utf8'); a, b = '<!-- catalog:start -->', '<!-- catalog:end -->'
p.write_text(s[:s.index(a) + len(a)] + '\n\n' + '\n'.join(out) + '\n' + s[s.index(b):], 'utf8')
print(f'{len({r["dir"] for r in rows})} 个资源，{len(rows)} 个模型')
for x in problems: print('!', x)
sys.exit(bool(problems))
