# -*- coding: utf-8 -*-
"""Assemble favorites-index.html（愛用品まとめハブ）
 - _src/hub_page.html に jpwrap を適用（片仮名8文字までを .nw に）
 - 生成物はリポジトリ直下の favorites-index.html
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_src'))
import jpwrap  # noqa: E402

tpl = (ROOT / '_src' / 'hub_page.html').read_text(encoding='utf-8')
html = jpwrap.process(tpl)

out = ROOT / 'favorites-index.html'
out.write_text(html, encoding='utf-8')
print('wrote', out, len(html))
