# -*- coding: utf-8 -*-
"""まとめハブ（favorites-index.html）への内部リンクを追加する一回限りの補助。
 - 全ページのナビ「最新記事」の隣に「愛用品まとめ」を追加
 - 記事末「ほかの記事」の先頭にまとめカードを追加
 - _src のテンプレート（ep03 / tochigi）にも同じ変更を入れて、再ビルドで消えないようにする
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAV_RE = re.compile(r'<a href="([^"]*)index\.html#latest">最新記事</a>')
CARD = (
    '        <a class="related-card" href="../favorites-index.html">\n'
    '          <span class="related-card__cat">まとめ / 愛用品</span>\n'
    '          <span class="related-card__title">TWICE 愛用品まとめ｜K-POPアイドルのバッグの中身・アイドル愛用品まとめ（全13記事）</span>\n'
    '        </a>\n'
)


def add_nav(html):
    if 'favorites-index.html' in html.split('</nav>')[0]:
        return html
    m = NAV_RE.search(html)
    if not m:
        return html
    prefix = m.group(1)
    ins = m.group(0) + '\n      <a href="' + prefix + 'favorites-index.html">愛用品まとめ</a>'
    return html[:m.start()] + ins + html[m.end():]


def add_related(html):
    if 'related-card" href="../favorites-index.html"' in html:
        return html
    marker = '<h2>ほかの記事</h2>\n'
    i = html.find(marker)
    if i < 0:
        return html
    j = i + len(marker)
    return html[:j] + CARD + html[j:]


def main():
    files = sorted(ROOT.glob('*.html')) + sorted((ROOT / 'articles').glob('*.html'))
    files += [ROOT / '_src' / 'ep03_article.html', ROOT / '_src' / 'tochigi_article.html']
    for f in files:
        if f.name == 'favorites-index.html':
            continue
        s = f.read_text(encoding='utf-8')
        new = add_nav(s)
        if f.parent.name in ('articles', '_src'):
            new = add_related(new)
        if new != s:
            f.write_text(new, encoding='utf-8')
            print('updated', f.relative_to(ROOT))


if __name__ == '__main__':
    main()
