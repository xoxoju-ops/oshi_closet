# -*- coding: utf-8 -*-
"""Character-accurate Japanese line analysis with tolerance for inline spans."""
import functools
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['index.html', 'articles/nayeon-gelatopique-pajama.html', 'about.html', 'privacy.html', '404.html']

JS = r"""() => {
  const out = [];
  const sels = 'h1,h2,h3,p,li,td,th,.btn__label,.spec__val,.color__name,.archive-item__title,.feature__title,.hero__title';
  for (const el of document.querySelectorAll(sels)) {
    if (!el.textContent.trim()) continue;
    if (el.querySelector('p,li,div,ul,ol')) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none') continue;
    const nodes = [];
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let total = '';
    let n;
    while ((n = walker.nextNode())) { nodes.push({node: n, start: total.length}); total += n.nodeValue; }
    if (nodes.length === 0 || total.length < 6) continue;
    const lastNode = nodes[nodes.length - 1];
    const lineCount = (endIndex) => {
      let node = lastNode.node, off = lastNode.node.nodeValue.length;
      for (const x of nodes) {
        if (endIndex <= x.start + x.node.nodeValue.length) { node = x.node; off = endIndex - x.start; break; }
      }
      const r = document.createRange();
      r.setStart(nodes[0].node, 0);
      r.setEnd(node, off);
      const seen = [];
      for (const rect of r.getClientRects()) {
        if (rect.width > 1 && rect.height > 1 && !seen.some(t => Math.abs(t - rect.top) < 5)) seen.push(rect.top);
      }
      return seen.length;
    };
    const totalLines = lineCount(total.length);
    if (totalLines < 2) continue;
    const starts = [0];
    let prev = 1;
    for (let k = 1; k < totalLines; k++) {
      let lo = prev, hi = total.length;
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if (lineCount(mid) >= k + 1) hi = mid; else lo = mid + 1;
      }
      starts.push(Math.max(0, lo - 1));
      prev = Math.max(lo, prev);
    }
    const texts = starts.map((st, i) => total.slice(st, i + 1 < starts.length ? starts[i + 1] : total.length).replace(/\s+/g, ' ').trim());
    const last = texts[texts.length - 1] || '';
    const single = texts.filter(t => t.length === 1);
    const badStart = texts.filter(t => /^[。、」』）／・…]/.test(t));
    if (last.length <= 2 || single.length || badStart.length) {
      out.push({tag: el.tagName, cls: (el.className || '').toString().slice(0, 30),
                fs: Math.round(parseFloat(cs.fontSize)), lines: texts,
                flags: {last: last.length, single, badStart}});
    }
  }
  return out;
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def translate_path(self, path):
        if path.startswith('/oshi_closet/'):
            path = path[len('/oshi_closet'):]
        return super().translate_path(path)


def main():
    srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    engines = sys.argv[1:] or ['webkit']
    widths = [390, 360, 320]
    with sync_playwright() as pw:
        for engine in engines:
            b = getattr(pw, engine).launch()
            for w in widths:
                ctx = b.new_context(viewport={'width': w, 'height': 844}, device_scale_factor=2)
                page = ctx.new_page()
                for p in PAGES:
                    page.goto(f'http://127.0.0.1:{port}/oshi_closet/{p}', wait_until='load')
                    page.wait_for_timeout(200)
                    page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
                    page.wait_for_timeout(400)
                    page.evaluate('() => window.scrollTo(0,0)')
                    page.wait_for_timeout(150)
                    rows = page.evaluate(JS)
                    if rows:
                        print(f'--- [{engine} {w}] {p}: {len(rows)} flagged')
                        for r in rows:
                            print(f"  {r['tag']}.{r['cls']} {r['fs']}px flags={r['flags']}")
                            print('     lines:', ' | '.join(r['lines']))
                ctx.close()
            b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
