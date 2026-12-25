#!/usr/bin/env python3
"""把 world.js、brain.js、app.js 塞进 page.html，生成单文件网页 index.html。用法：python build.py"""
from pathlib import Path
here = Path(__file__).resolve().parent
page = (here / 'page.html').read_text('utf8')
for name in ('world', 'brain', 'app'):
    page = page.replace(f'/*{name.upper()}*/', (here / f'{name}.js').read_text('utf8'), 1)
(here / 'index.html').write_text(page, 'utf8')
print('index.html', len(page))
