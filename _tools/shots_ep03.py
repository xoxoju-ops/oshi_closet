# -*- coding: utf-8 -*-
"""EP.03記事のスクリーンショット（WebKit・ローカル）
セクションごとに新しいページを開いて撮る（WebKit の連続撮影クラッシュ回避）。
"""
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
OUT = ROOT / "_shots"
PAGE = "/articles/nayeon-mina-ep03-favorites.html"
SECTIONS = [(".article-head", "top"), (".pick-cards", "cards"), ("#mina", "mina"),
            ("#nayeon", "nayeon"), ("#others", "others"), ("#list", "list"), (".faq", "faq")]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 8846), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        for w, h in ((390, 844), (320, 720), (1280, 900)):
            for sel, name in SECTIONS:
                b = pw.webkit.launch()
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                pg.route("**/*", lambda r: r.abort()
                         if any(s in r.request.url for s in ("youtube.com", "youtu.be", "ytimg.com"))
                         and r.request.resource_type in ("document", "script", "xhr")
                         else r.continue_())
                pg.goto(f"http://127.0.0.1:8846{PAGE}", wait_until="load")
                pg.wait_for_timeout(1200)
                try:
                    pg.wait_for_function("() => [...document.querySelectorAll('.pick-cards img')].every(i => i.complete && i.naturalWidth > 0)", timeout=15000)
                except Exception:
                    pass
                pg.evaluate("""(s) => { const el=document.querySelector(s); window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 16); }""", sel)
                pg.wait_for_timeout(800)
                try:
                    pg.screenshot(path=str(OUT / f"ep03-{w}-{name}.png"))
                    print("shot", w, name)
                except Exception as e:
                    print("FAIL", w, name, type(e).__name__, str(e)[:80])
                b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
