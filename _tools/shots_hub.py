# -*- coding: utf-8 -*-
"""まとめハブのスクリーンショット。
Chromium で 390/360/320/1280 のフルページと要素ショット、
WebKit でも主要セクションを1枚ずつ（ブラウザ起動し直し）撮る。"""
import functools
import os
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

os.environ.setdefault("GIO_EXTRA_MODULES", "/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/gio/modules")
os.environ.setdefault("WK_EXTRA_LIBS", "/workspace/work/wk/libpath")
os.environ.setdefault("LIBGL_DRIVERS_PATH", "/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/dri")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE", "1")

from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = Path("/workspace/work/oshi-closet-repo")
OUT = Path("/workspace/downloads")
BLOCK = ("youtube.com", "youtu.be", "ytimg.com", "instagram.com", "twitter.com", "cdn.syndication.twimg.com")


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def capture(page, path, name, selector=None, full=True):
    page.goto(f"http://127.0.0.1:8850/{path}", wait_until="load")
    page.wait_for_timeout(400)
    page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(250)
    page.evaluate("() => window.scrollTo(0, 0)")
    dst = OUT / name
    if selector:
        page.locator(selector).first.screenshot(path=str(dst))
    else:
        page.screenshot(path=str(dst), full_page=full)
    print("shot", dst)


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 8850), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    jobs = [
        (390, "favorites-index.html", "oshi-closet-hub-390-full.png", None),
        (360, "favorites-index.html", "oshi-closet-hub-360-full.png", None),
        (320, "favorites-index.html", "oshi-closet-hub-320-full.png", None),
        (1280, "favorites-index.html", "oshi-closet-hub-1280-full.png", None),
        (390, "favorites-index.html", "oshi-closet-hub-390-top.png", ".entry-card header"),
        (390, "favorites-index.html", "oshi-closet-hub-390-verdict.png", ".verdict"),
        (390, "favorites-index.html", "oshi-closet-hub-390-cards.png", "#twice"),
        (390, "favorites-index.html", "oshi-closet-hub-390-theme.png", "#theme"),
        (390, "favorites-index.html", "oshi-closet-hub-390-faq.png", ".faq"),
        (390, "articles/jihyo-bag-contents.html", "oshi-closet-article-related-390.png", ".related"),
        (390, "index.html", "oshi-closet-index-nav-390.png", ".site-header"),
    ]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for w, path, name, sel in jobs:
            ctx = b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2,
                                is_mobile=w < 720, has_touch=w < 720)
            pg = ctx.new_page()
            pg.route("**/*", lambda r: r.abort() if any(s in r.request.url for s in BLOCK) else r.continue_())
            try:
                capture(pg, path, name, sel)
            except Exception as e:
                print("chromium NG", name, str(e)[:100])
            ctx.close()
        b.close()

    # WebKit で主要セクションだけ（1枚ごとにブラウザを起動し直す）
    for w, path, name, sel in [(390, "favorites-index.html", "oshi-closet-hub-390-webkit-top.png", ".entry-card header"),
                               (390, "favorites-index.html", "oshi-closet-hub-390-webkit-cards.png", "#twice"),
                               (390, "favorites-index.html", "oshi-closet-hub-390-webkit-faq.png", ".faq")]:
        with sync_playwright() as pw:
            b = pw.webkit.launch()
            ctx = b.new_context(viewport={"width": w, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.route("**/*", lambda r: r.abort() if any(s in r.request.url for s in BLOCK) else r.continue_())
            try:
                capture(pg, path, name, sel)
            except Exception as e:
                print("webkit NG", name, str(e)[:100])
            b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
