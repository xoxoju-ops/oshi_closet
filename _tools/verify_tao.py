# -*- coding: utf-8 -*-
"""Chromium layout check for the new article (1280/1024/768/390)."""
import functools
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path('/workspace/work/oshi-closet-repo')
PAGES = ['index.html', 'articles/tao-tsuchiya-in-the-bag.html']
VPS = [(1280, 900), (1024, 800), (768, 900), (390, 844)]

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
  const imgs = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
  const ldErrors = [];
  document.querySelectorAll('script[type="application/ld+json"]').forEach((s, i) => {
    try { JSON.parse(s.textContent); } catch (e) { ldErrors.push(i + ': ' + e.message); }
  });
  return {vw, scrollW: document.documentElement.scrollWidth, badCount: bad.length, bad: bad.slice(0, 8), brokenImages: imgs, ldErrors};
}
"""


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
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w, h in VPS:
            ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
            page = ctx.new_page()
            for p in PAGES:
                page.goto(f'http://127.0.0.1:{port}/oshi_closet/{p}', wait_until='load')
                page.wait_for_timeout(400)
                page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
                page.wait_for_timeout(500)
                page.evaluate('() => window.scrollTo(0,0)')
                page.wait_for_timeout(200)
                d = page.evaluate(MEASURE)
                flag = 'OK' if d['scrollW'] <= d['vw'] + 1 and d['badCount'] == 0 else 'NG'
                print(f"[chromium {w}] {p} scrollW={d['scrollW']} vw={d['vw']} {flag} bad={d['badCount']} broken={d['brokenImages']} ldErr={d['ldErrors']}")
                for b in d['bad']:
                    print('    BAD', b)
            ctx.close()
        browser.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
