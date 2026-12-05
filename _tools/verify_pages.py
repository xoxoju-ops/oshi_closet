# -*- coding: utf-8 -*-
"""WebKit: 1ページずつ新しいブラウザで検査（埋め込みスクリプトは遮断）
対象: index / パジャマ記事 / EP.03記事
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
PAGES = ["index.html", "articles/nayeon-gelatopique-pajama.html", "articles/nayeon-mina-ep03-favorites.html"]
WIDTHS = [320, 360, 390, 1280]
BLOCK = ("youtube.com", "youtu.be", "ytimg.com", "instagram.com", "twitter.com", "cdn.syndication.twimg.com")

JS = """() => {
  const vw = window.innerWidth;
  const de = document.documentElement;
  const out = {vw, scrollW: de.scrollWidth, over: [], outside: [], textOver: []};
  const card = document.querySelector('.entry-card') || document.querySelector('main .wrap');
  const cr = card.getBoundingClientRect(); const cs = getComputedStyle(card);
  const L = cr.left + parseFloat(cs.paddingLeft), R = cr.right - parseFloat(cs.paddingRight);
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (r.right > vw + 0.5 || r.left < -0.5) out.over.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (card !== el && card.contains(el) && (r.right > R + 0.5 || r.left < L - 0.5)) out.outside.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (['P','LI','TD','TH','H1','H2','H3','SPAN','A','DIV'].includes(el.tagName) && el.childElementCount===0 && el.textContent.trim()) {
      if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0) out.textOver.push({t:el.tagName, c:(el.className||'').toString().slice(0,30), sw:el.scrollWidth, cw:el.clientWidth, txt:el.textContent.trim().slice(0,20)});
    }
  }
  const uniq = a => { const s=new Set(); return a.filter(o=>{const k=JSON.stringify(o); if(s.has(k))return false; s.add(k); return true;}); };
  out.over=uniq(out.over).slice(0,8); out.outside=uniq(out.outside).slice(0,8); out.textOver=uniq(out.textOver).slice(0,8);
  return out;
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 8848), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    bad = 0
    for page_path in PAGES:
        for w in WIDTHS:
            with sync_playwright() as pw:
                b = pw.webkit.launch()
                pg = b.new_page(viewport={"width": w, "height": 900}, device_scale_factor=2)
                pg.route("**/*", lambda r: r.abort()
                         if any(s in r.request.url for s in BLOCK)
                         else r.continue_())
                pg.goto(f"http://127.0.0.1:8848/{page_path}", wait_until="load")
                pg.wait_for_timeout(800)
                r = pg.evaluate(JS)
                ok = r["scrollW"] == r["vw"] and not r["over"] and not r["outside"] and not r["textOver"]
                if not ok:
                    bad += 1
                print(("OK " if ok else "NG "), f"{page_path:46s}", w, "scrollW=", r["scrollW"], "vw=", r["vw"],
                      "over=", len(r["over"]), "outside=", len(r["outside"]), "textOver=", len(r["textOver"]))
                for k in ("over", "outside", "textOver"):
                    for it in r[k]:
                        print("     ", k, it)
                b.close()
    srv.shutdown()
    print("NG count:", bad)


if __name__ == "__main__":
    main()
