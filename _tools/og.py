# -*- coding: utf-8 -*-
"""Render _src/og.html to assets/img/og.png (1200x630) with Chromium."""
import functools
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / '_src'
OUT = ROOT / 'assets' / 'img' / 'og.png'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(SRC_DIR)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(f'http://127.0.0.1:{port}/og.html', wait_until='load')
    page.wait_for_timeout(2500)
    page.screenshot(path=str(OUT))
    print('wrote', OUT, OUT.stat().st_size)
    b.close()
srv.shutdown()
