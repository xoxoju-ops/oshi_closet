# -*- coding: utf-8 -*-
"""Render _src/og.html to assets/img/og.png (1200x630) with WebKit."""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / '_src' / 'og.html'
OUT = ROOT / 'assets' / 'img' / 'og.png'

with sync_playwright() as pw:
    b = pw.webkit.launch()
    ctx = b.new_context(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(SRC.as_uri(), wait_until='load')
    page.wait_for_timeout(1800)
    page.screenshot(path=str(OUT))
    print('wrote', OUT, OUT.stat().st_size)
    b.close()
