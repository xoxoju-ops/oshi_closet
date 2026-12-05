# -*- coding: utf-8 -*-
"""Wrap katakana runs in <span class="nw"> so words are not split mid-word in WebKit.

Usage: python3 _src/jpwrap.py [files...]   (default: all *.html)
Skips <script>, <style>, <title>, <textarea>, attributes, and existing .nw spans.

注意: 片仮名の連続は 8 文字までだけ nowrap にする。長い nowrap の塊は iOS Safari で
箱の幅を押し広げる（結論ボックスや記事カードからのはみ出し）原因になるため。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KATA = re.compile(r'[ァ-ヺー]{2,}')
MAX_NW = 8
SKIP_TAGS = {'script', 'style', 'title', 'textarea'}
TAG_RE = re.compile(r'<[^>]+>')


def wrap_segment(text, enabled):
    if not enabled:
        return text
    # 8 文字（16.5px で約 132px）を超える片仮名は nowrap にしない。
    # 長い nowrap の塊は iOS Safari で箱の幅を押し広げる原因になるため。
    return KATA.sub(
        lambda m: f'<span class="nw">{m.group(0)}</span>' if len(m.group(0)) <= MAX_NW else m.group(0),
        text,
    )


def process(html):
    out = []
    stack = []
    pos = 0
    for m in TAG_RE.finditer(html):
        text = html[pos:m.start()]
        skip = any(t in SKIP_TAGS for t in stack) or any('nw' in c for c in stack)
        out.append(wrap_segment(text, not skip))
        tag = m.group(0)
        out.append(tag)
        name_m = re.match(r'</?\s*([a-zA-Z0-9]+)', tag)
        name = name_m.group(1).lower() if name_m else ''
        if tag.startswith('</'):
            if name in stack:
                while stack and stack.pop() != name:
                    pass
        elif not tag.endswith('/>') and name not in ('meta', 'link', 'br', 'img', 'hr', 'input', 'source'):
            cls = ''
            cm = re.search(r'class="([^"]*)"', tag)
            if cm:
                cls = cm.group(1)
            stack.append(name if not cls else (name + '\x00' + cls))
        pos = m.end()
    out.append(wrap_segment(html[pos:], not any(t in SKIP_TAGS for t in stack)))
    return ''.join(out)


def main():
    files = [Path(a) for a in sys.argv[1:]] or sorted(ROOT.glob('*.html')) + sorted((ROOT / 'articles').glob('*.html'))
    for f in files:
        s = f.read_text(encoding='utf-8')
        new = process(s)
        if new != s:
            f.write_text(new, encoding='utf-8')
            print('wrapped', f)
        else:
            print('unchanged', f)


if __name__ == '__main__':
    main()
