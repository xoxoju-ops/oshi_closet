# -*- coding: utf-8 -*-
"""本番記事のスマホ390pxスクリーンショット（WebKit）"""
import os
from pathlib import Path

os.environ.setdefault("GIO_EXTRA_MODULES", "/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/gio/modules")
os.environ.setdefault("WK_EXTRA_LIBS", "/workspace/work/wk/libpath")
os.environ.setdefault("LIBGL_DRIVERS_PATH", "/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/dri")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE", "1")

from playwright.sync_api import sync_playwright  # noqa: E402

URL = "https://xoxoju-ops.github.io/oshi_closet/articles/nayeon-mina-ep03-favorites.html"
OUT = Path("/workspace/work/oshi-closet-shots/mobile-390-ep03-article.png")
BLOCK = ("youtube.com", "youtu.be", "ytimg.com")

with sync_playwright() as p:
    b = p.webkit.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.route("**/*", lambda r: r.abort()
             if any(s in r.request.url for s in BLOCK)
             and r.request.resource_type in ("document", "script", "xhr")
             else r.continue_())
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1800)
    try:
        pg.wait_for_function("() => [...document.querySelectorAll('.pick-cards img')].every(i => i.complete && i.naturalWidth > 0)", timeout=20000)
    except Exception:
        pass
    pg.wait_for_timeout(700)
    print("title:", pg.title())
    print("scrollW/innerW:", pg.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]"))
    pg.screenshot(path=str(OUT))
    b.close()
print("saved", OUT)
