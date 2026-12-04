# -*- coding: utf-8 -*-
"""Screenshots for visual review (WebKit)."""
import functools
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_shots'
OUT.mkdir(exist_ok=True)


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
    jobs = [(390, 'index.html', 'm390-index'), (390, 'articles/nayeon-gelatopique-pajama.html', 'm390-article'),
            (320, 'index.html', 'm320-index'), (320, 'articles/nayeon-gelatopique-pajama.html', 'm320-article'),
            (1280, 'index.html', 'pc-index'), (1280, 'articles/nayeon-gelatopique-pajama.html', 'pc-article')]
    with sync_playwright() as pw:
        b = pw.webkit.launch()
        for w, page_path, name in jobs:
            ctx = b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=1)
            page = ctx.new_page()
            page.goto(f'http://127.0.0.1:{port}/oshi_closet/{page_path}', wait_until='load')
            page.wait_for_timeout(500)
            page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
            page.wait_for_timeout(700)
            page.evaluate('() => window.scrollTo(0,0)')
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / f'{name}-full.png'), full_page=True)
            print('shot', name, page.evaluate('() => [document.body.scrollWidth, document.body.scrollHeight]'))
            ctx.close()
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
