#!/usr/bin/env python3
"""提交前检查：目录、命名、meta.json、说明、模型文件、链接，以及自动生成的文件是否最新。只用标准库。
用法：python tools/check.py    有错误时退出码为 1。CI 运行的也是它。"""
import json, os, re, struct, subprocess, sys
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parent.parent
CI = os.environ.get('GITHUB_ACTIONS') == 'true'
SLUG = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*')
TYPES = dict(name=str, summary=str, platforms=list, styles=list, themes=list, status=str, license=str, cover=str, models=list)
JUNK = re.compile(r'(^|/)(\.DS_Store|Thumbs\.db|__pycache__|\.env(\..*)?|id_rsa)(/|$)|\.(pem|key|p12|blend\d+|tmp)$')
GENERATED = ['catalog.json', 'docs/catalog.md', 'README.md']
errors, warns = [], []

def report(kind, bucket, path, msg):
    bucket.append(msg); path = str(path)
    print(f'::{kind} file={path}::{msg}' if CI else f'{"错误" if kind == "error" else "提醒"}  {path}：{msg}')
def err(path, msg): report('error', errors, path, msg)
def warn(path, msg): report('warning', warns, path, msg)
def rel(p): return p.relative_to(ROOT).as_posix()

sys.path.insert(0, str(ROOT / 'tools'))
src = (ROOT / 'tools/build_catalog.py').read_text('utf8')
CATS = set(re.findall(r"'([a-z]+)': '", src[src.index('CATS = {'):src.index('NEED =')]))
tracked = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf8').split('\0')
tracked = [f for f in tracked if f and (ROOT / f).is_file()]

# 1. 全部文件：垃圾文件、体积
for f in tracked:
    if JUNK.search(f): err(f, '不应提交的临时文件或密钥文件')
    mb = (ROOT / f).stat().st_size / 1e6
    if mb > 100: err(f, f'{mb:.0f} MB，超过 GitHub 的 100 MB 上限，需要 Git LFS')
    elif mb > 50: warn(f, f'{mb:.0f} MB，偏大，考虑压缩或用 Git LFS')

def glb(path):
    b = path.read_bytes()
    if len(b) < 20 or b[:4] != b'glTF': raise ValueError('不是 GLB 文件（可能是 Git LFS 指针或改了扩展名）')
    if struct.unpack('<I', b[8:12])[0] != len(b): raise ValueError('文件不完整')
    return json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])

# 2. 逐个资源
ids, count = {}, 0
for use in ('game', 'print'):
    for cat in sorted(p for p in (ROOT / use).iterdir() if p.is_dir()):
        if cat.name not in CATS: err(rel(cat), f'未知类型 {cat.name}：先在 tools/build_catalog.py 的 CATS 和 docs/conventions.md 里登记')
        for d in sorted(p for p in cat.iterdir() if p.is_dir()):
            here = rel(d); files = [f for f in tracked if f.startswith(here + '/')]
            if not files: continue
            count += 1
            if not SLUG.fullmatch(d.name): err(here, '文件夹名只能用小写英文、数字和连字符')
            meta = d / 'meta.json'
            if not meta.exists(): err(here, '缺少 meta.json，不会出现在清单里'); continue
            try: m = json.loads(meta.read_text('utf8'))
            except ValueError as e: err(rel(meta), f'不是有效的 JSON：{e}'); continue
            bad = [k for k, t in TYPES.items() if not isinstance(m.get(k), t) or not m[k]]
            if bad: err(rel(meta), f'缺少或类型不对：{"、".join(bad)}'); continue
            if m['name'].startswith('中文名') or m['summary'] == '一句话说明': err(rel(meta), '还是模板里的占位文字')
            if not (d / m['cover']).exists(): err(rel(meta), f'找不到封面 {m["cover"]}')
            if m['license'] != 'MIT' and not (d / 'LICENSE').exists(): err(here, '协议不是 MIT，需要附上原协议的 LICENSE 文件')
            if use == 'print' and not re.search('未实物打印|已实测', m['status']): err(rel(meta), 'status 要写明“未实物打印”或“已实测”')
            readme = d / 'README.md'
            if not readme.exists(): err(here, '缺少 README.md')
            else:
                s = readme.read_text('utf8')
                for h in ('## 来源', '## 许可'):
                    if h not in s: err(rel(readme), f'缺少“{h[3:]}”一节')
                if s.startswith('# 名称 English Name') or '写明作者和原始链接' in s: err(rel(readme), '还是模板里的占位文字')
            ext = {Path(f).suffix.lower() for f in files if f.startswith(here + '/model/')}
            if use == 'game' and '.glb' not in ext: err(here, 'model/ 里至少要有一个 GLB')
            if use == 'game' and cat.name in ('props', 'weapons', 'furniture', 'facilities', 'fruits', 'vegetables', 'creatures') and not any(f.endswith('_Collision.glb') for f in files): err(here, '缺少碰撞体 model/<名称>_Collision.glb，可用 tools/items/ 或 tools/produce/collision.py 生成')
            if use == 'print' and not ext & {'.3mf', '.stl'}: err(here, 'model/ 里至少要有 3MF 或 STL')
            for x in m['models']:
                if not isinstance(x, dict) or not all(x.get(k) for k in ('id', 'name', 'file')): err(rel(meta), 'models 每项都要有 id、name、file'); continue
                if not SLUG.fullmatch(x['id']): err(rel(meta), f'模型 id 格式不对：{x["id"]}')
                if x['id'] in ids: err(rel(meta), f'模型 id {x["id"]} 与 {ids[x["id"]]} 重复')
                ids[x['id']] = here
                if x.get('category') and x['category'] not in CATS: err(rel(meta), f'未知 category：{x["category"]}')
                f = d / x['file']
                if f.suffix.lower() != '.glb': err(rel(meta), f'{x["file"]} 必须是 GLB，素材库才能预览')
                elif not f.exists(): err(rel(meta), f'找不到模型 {x["file"]}')
                elif x.get('animation'):
                    try: names = [a.get('name') for a in glb(f).get('animations', [])]
                    except ValueError: names = [x['animation']]
                    if x['animation'] not in names: err(rel(meta), f'{x["file"]} 里没有动作 {x["animation"]}')
                if not (d / 'preview/thumbs' / f'{x["id"]}.jpg').exists(): err(here, f'缺少缩略图 {x["id"]}.jpg，运行 python tools/thumbs.py {x["id"]}')

# 3. GLB：能读、贴图内嵌、不依赖特殊扩展
for f in tracked:
    if not f.lower().endswith('.glb'): continue
    try: j = glb(ROOT / f)
    except ValueError as e: err(f, str(e)); continue
    out = [x['uri'] for k in ('buffers', 'images') for x in j.get(k, []) if x.get('uri') and not x['uri'].startswith('data:')]
    if out: err(f, f'引用了外部文件 {out[0]}，请把贴图内嵌进 GLB')
    if j.get('extensionsRequired'): warn(f, f'需要扩展 {"、".join(j["extensionsRequired"])}，部分软件打不开')

# 网页要发布的预览文件总量（GitHub Pages 站点上限约 1 GB，见 _config.yml）
if (ROOT / 'catalog.json').exists():
    web = {m[k] for m in json.loads((ROOT / 'catalog.json').read_text('utf8')) for k in ('file', 'thumb')}
    mb = sum((ROOT / p).stat().st_size for p in web if (ROOT / p).exists()) / 1e6
    if mb > 950: warn('_config.yml', f'网页预览文件共 {mb:.0f} MB，接近 GitHub Pages 的 1 GB 上限')

# 4. Markdown 里的本地链接
for f in tracked:
    if not f.endswith('.md') or f.startswith('docs/templates/'): continue
    s = re.sub(r'```.*?```|`[^`\n]*`', '', (ROOT / f).read_text('utf8'), flags=re.S)
    for a, b in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', s):
        u = unquote((a or b).split('#')[0])
        if u and not re.match(r'[a-z][a-z0-9+.-]*:|//', u) and not ((ROOT / f).parent / u).exists(): err(f, f'链接失效：{u}')

# 5. 自动生成的文件是否最新
gen = lambda: GENERATED + sorted(f.relative_to(ROOT).as_posix() for f in (ROOT / 'docs/catalog').glob('*.md'))
before = {g: (ROOT / g).read_bytes() if (ROOT / g).exists() else b'' for g in gen()}
r = subprocess.run([sys.executable, str(ROOT / 'tools/build_catalog.py')], capture_output=True, text=True, encoding='utf8', env={**os.environ, 'PYTHONIOENCODING': 'utf8'})
before = {**{g: b'' for g in gen()}, **before}
if r.returncode and not errors: err('tools/build_catalog.py', (r.stdout + r.stderr).strip().replace('\n', ' '))
for g, old in before.items():
    new = (ROOT / g).read_bytes() if (ROOT / g).exists() else b''
    if new != old:
        err(g, '不是最新的，运行 python tools/build_catalog.py 后一起提交')
        (ROOT / g).write_bytes(old)  # 只检查，不改动

print(f'检查了 {count} 个资源、{len(ids)} 个模型：{len(errors)} 个错误，{len(warns)} 个提醒')
sys.exit(bool(errors))
