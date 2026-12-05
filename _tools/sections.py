# -*- coding: utf-8 -*-
"""Section screenshots for design review."""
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
    width = int(sys.argv[1]) if len(sys.argv) > 1 else 1280
    tag = sys.argv[2] if len(sys.argv) > 2 else 'pc'
    engine = sys.argv[3] if len(sys.argv) > 3 else 'webkit'
    srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    with sync_playwright() as pw:
        b = getattr(pw, engine).launch()
        ctx = b.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1)
        page = ctx.new_page()
        def block(route):
            u = route.request.url
            if any(h in u for h in ('instagram.com', 'twitter.com', 'platform.twitter', 'youtube.com', 'ytimg')):
                route.abort()
            else:
                route.continue_()
        page.route('**/*', block)
        page.goto(f'http://127.0.0.1:{port}/oshi_closet/articles/nayeon-gelatopique-pajama.html', wait_until='load')
        page.wait_for_timeout(2500)
        for y in (0, 400, 800, 1200, 1600):
            page.evaluate(f'window.scrollTo(0,{y})')
            page.wait_for_timeout(250)
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(1200)
        sels = {
            'top': '.article-head',
            'verdict': '.verdict',
            'cta': '.cta',
            'check': '.box--check',
            'video': '.embed',
            'toc': '.toc',
            'x': '.embed--x',
            'ig': '.embed--ig',
            'spec': '.spec',
            'shops': '.shops',
            'faq': '.faq__item',
            'sources': '.sources',
        }
        for name, sel in sels.items():
            try:
                loc = page.locator(sel).first
                loc.scroll_into_view_if_needed()
                page.wait_for_timeout(400)
                loc.screenshot(path=str(OUT / f'{tag}-sec-{name}.png'))
                print('shot', name)
            except Exception as exc:
                print('skip', name, type(exc).__name__, str(exc)[:80])
        ctx.close()
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
