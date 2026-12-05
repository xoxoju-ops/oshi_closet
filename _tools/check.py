# -*- coding: utf-8 -*-
"""WebKit / Chromium layout checks: overflow per viewport, images, JSON-LD, short lines."""
import functools
import json
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['index.html', 'articles/tao-tsuchiya-in-the-bag.html', 'articles/nayeon-gelatopique-pajama.html', 'articles/nayeon-mina-ep03-favorites.html', 'about.html', 'privacy.html', '404.html']
VPS = [(390, 844), (360, 800), (320, 720), (1280, 900)]

MEASURE = """() => {
  const vw = document.documentElement.clientWidth;
  const bad = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.8 || r.left < -0.8) {
      bad.push({tag: el.tagName, cls: (el.className || '').toString().slice(0, 60),
                left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width),
                text: (el.textContent || '').trim().slice(0, 40)});
    }
  }
  const lines = [];
  const sels = 'h1,h2,h3,.hero__title,.feature__title,.archive-item__title,.verdict li,.faq__q,.faq__a,p,li,td,th,.btn__label,.spec__val,.color__name';
  for (const el of document.querySelectorAll(sels)) {
    if (!el.textContent.trim()) continue;
    if (el.querySelector('p,li,div,ul,ol,br')) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none') continue;
    const fs = parseFloat(cs.fontSize);
    const range = document.createRange();
    range.selectNodeContents(el);
    const rects = [...range.getClientRects()].filter(r => r.width > 0.5 && r.height > 0.5);
    if (rects.length < 2) continue;
    const widths = rects.map(r => Math.round(r.width));
    const min = Math.min(...widths);
    if (min < fs * 1.6) {
      lines.push({tag: el.tagName, cls: (el.className || '').toString().slice(0, 40),
                  fs: Math.round(fs), widths, text: el.textContent.trim().slice(0, 50)});
    }
  }
  const imgs = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
  const ldErrors = [];
  document.querySelectorAll('script[type="application/ld+json"]').forEach((s, i) => {
    try { JSON.parse(s.textContent); } catch (e) { ldErrors.push(i + ': ' + e.message); }
  });
  return {vw, scrollW: document.documentElement.scrollWidth, badCount: bad.length, bad: bad.slice(0, 10),
          linesCount: lines.length, lines: lines.slice(0, 8), brokenImages: imgs, ldErrors};
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def translate_path(self, path):
        if path.startswith('/oshi_closet/'):
            path = path[len('/oshi_closet'):]
        elif path == '/oshi_closet':
            path = '/'
        return super().translate_path(path)


def serve():
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    srv = serve()
    port = srv.server_address[1]
    with sync_playwright() as pw:
        for engine in ('webkit', 'chromium'):
            browser = getattr(pw, engine).launch()
            for w, h in VPS:
                ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2)
                page = ctx.new_page()
                for p in PAGES:
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    try:
                        page.goto(f'http://127.0.0.1:{port}/oshi_closet/{p}', wait_until='load')
                        page.wait_for_timeout(250)
                        page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
                        page.wait_for_timeout(400)
                        page.evaluate('() => window.scrollTo(0,0)')
                        page.wait_for_timeout(150)
                        d = page.evaluate(MEASURE)
                    except Exception as exc:
                        print(f"[{engine} {w}] {p} ERROR {type(exc).__name__}: {str(exc)[:120]}")
                        continue
                    flag = 'OK' if d['scrollW'] <= d['vw'] + 1 and d['badCount'] == 0 else 'NG'
                    print(f"[{engine} {w}] {p} scrollW={d['scrollW']} vw={d['vw']} {flag} "
                          f"bad={d['badCount']} shortLines={d['linesCount']} broken={d['brokenImages']} "
                          f"ldErr={d['ldErrors']} jsErr={errors[:2]}")
                    for b in d['bad']:
                        print('    BAD', b)
                    for l in d['lines']:
                        print('    SHORT', l)
                ctx.close()
            browser.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
