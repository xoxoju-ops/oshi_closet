# -*- coding: utf-8 -*-
"""WebKit: EP.03記事の横はみ出し検査（320/360/390/1280）
 - scrollWidth == innerWidth
 - viewport から出る要素 0
 - 記事カードの内側から出る要素 0
 - テキストのはみ出し 0
"""
import functools
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PORT = 8841
PAGE = 'articles/nayeon-mina-ep03-favorites.html'

JS = """() => {
  const vw = window.innerWidth;
  const de = document.documentElement;
  const out = {vw, innerW: window.innerWidth, scrollW: de.scrollWidth, over: [], outside: [], textOver: []};
  const card = document.querySelector('.entry-card');
  const cr = card.getBoundingClientRect(); const cs = getComputedStyle(card);
  const L = cr.left + parseFloat(cs.paddingLeft), R = cr.right - parseFloat(cs.paddingRight);
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (r.right > vw + 0.5 || r.left < -0.5) out.over.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (card !== el && card.contains(el) && (r.right > R + 0.5 || r.left < L - 0.5)) out.outside.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1), w:+r.width.toFixed(1)});
    if (['P','LI','TD','TH','H1','H2','H3','SPAN','A','DIV'].includes(el.tagName) && el.childElementCount===0 && el.textContent.trim()) {
      if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0) out.textOver.push({t:el.tagName, c:(el.className||'').toString().slice(0,30), sw:el.scrollWidth, cw:el.clientWidth, txt:el.textContent.trim().slice(0,24)});
    }
  }
  const uniq = a => { const s=new Set(); return a.filter(o=>{const k=JSON.stringify(o); if(s.has(k))return false; s.add(k); return true;}); };
  out.over=uniq(out.over); out.outside=uniq(out.outside); out.textOver=uniq(out.textOver);
  return out;
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    bad = 0
    with sync_playwright() as pw:
        b = pw.webkit.launch()
        for w in (320, 360, 390, 1280):
            ctx = b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=2)
            pg = ctx.new_page()
            pg.goto(f'http://127.0.0.1:{PORT}/{PAGE}', wait_until='load')
            try:
                pg.evaluate('document.fonts.ready')
            except Exception:
                pass
            pg.wait_for_timeout(700)
            pg.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
            pg.wait_for_timeout(500)
            pg.evaluate('() => window.scrollTo(0, 0)')
            pg.wait_for_timeout(200)
            r = pg.evaluate(JS)
            ok = r['scrollW'] == r['innerW'] and not r['over'] and not r['outside'] and not r['textOver']
            if not ok:
                bad += 1
            print(('OK ' if ok else 'NG '), w, 'scrollW=', r['scrollW'], 'innerW=', r['innerW'],
                  'over=', len(r['over']), 'outside=', len(r['outside']), 'textOver=', len(r['textOver']))
            for k in ('over', 'outside', 'textOver'):
                for it in r[k][:10]:
                    print('     ', k, it)
            ctx.close()
        b.close()
    srv.shutdown()
    print('NG count:', bad)


if __name__ == '__main__':
    main()
