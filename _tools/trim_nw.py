# -*- coding: utf-8 -*-
"""Remove <span class="nw"> wrappers whose text is longer than 8 chars.

iOS Safari では、長すぎる nowrap の塊が箱の幅を押し広げる原因になる。
8 文字（16.5px で約 132px）までなら 320px 幅の結論ボックス（実測 222px）にも収まる。
"""
import re, glob, pathlib
RE = re.compile(r'<span class="nw">([^<]*)</span>')
LIMIT = 8
total = 0
for pat in ["*.html", "articles/*.html"]:
    for f in sorted(glob.glob(pat)):
        p = pathlib.Path(f)
        s = p.read_text(encoding="utf-8")
        n = [0]
        def rep(m):
            if len(m.group(1)) > LIMIT:
                n[0] += 1
                return m.group(1)
            return m.group(0)
        out = RE.sub(rep, s)
        if out != s:
            p.write_text(out, encoding="utf-8")
            print(f, n[0]); total += n[0]
print("total:", total)
