# -*- coding: utf-8 -*-
"""Assemble articles/tao-tsuchiya-in-the-bag.html
 - jpwrap をテンプレートに適用（片仮名8文字までを .nw に）
 - 楽天商品カード5点はプレースホルダに「無改変」で差し込む（jpwrap の後）
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_src'))
import jpwrap  # noqa: E402

cards_md = Path('/workspace/work/oshi-closet-cards.md').read_text(encoding='utf-8')
parts = re.split(r'<!--CARD:(\d)[^>]*-->', cards_md)
cards = {}
for i in range(1, len(parts), 2):
    cards[parts[i]] = parts[i + 1].strip()
assert sorted(cards) == ['1', '2', '3', '4', '5'], sorted(cards)

tpl = (ROOT / '_src' / 'tochigi_article.html').read_text(encoding='utf-8')
html = jpwrap.process(tpl)
for n, card in cards.items():
    tok = f'<!--CARD:{n}-->'
    assert tok in html, tok
    html = html.replace(tok, card)

out = ROOT / 'articles' / 'tao-tsuchiya-in-the-bag.html'
out.write_text(html, encoding='utf-8')
print('wrote', out, len(html))
