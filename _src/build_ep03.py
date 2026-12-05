# -*- coding: utf-8 -*-
"""Assemble articles/nayeon-mina-ep03-favorites.html
 - jpwrap をテンプレートに適用（片仮名8文字までを .nw に）
 - 楽天商品カード8点はプレースホルダに「無改変」で差し込む（jpwrap の後）
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_src'))
import jpwrap  # noqa: E402

items = Path('/workspace/work/oshi-closet-ep03-items.md').read_text(encoding='utf-8')
cards = re.findall(r'```html\n(.*?)\n```', items, re.S)
assert len(cards) == 8, len(cards)

tpl = (ROOT / '_src' / 'ep03_article.html').read_text(encoding='utf-8')
html = jpwrap.process(tpl)
for i, card in enumerate(cards, 1):
    tok = f'<!--CARD:{i}-->'
    assert tok in html, tok
    html = html.replace(tok, card.strip())

out = ROOT / 'articles' / 'nayeon-mina-ep03-favorites.html'
out.write_text(html, encoding='utf-8')
print('wrote', out, len(html))
