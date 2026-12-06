# -*- coding: utf-8 -*-
"""まとめハブ追加後のレイアウト検査。
WebKit 390/360/320、Chromium 1280 で
 - 横スクロール（scrollWidth > clientWidth）
 - ビューポート外に出る要素
 - 文字切れ（葉ノードの scrollWidth > clientWidth）
 - 画像切れ、JSON-LD の構文エラー
をページごとに確認する。埋め込み（YouTube等）は遮断。
"""
import functools
import json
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
PAGES = ["favorites-index.html", "index.html"] + sorted(
    "articles/" + p.name for p in (ROOT / "articles").glob("*.html")
) + ["about.html", "privacy.html", "404.html"]
BLOCK = ("youtube.com", "youtu.be", "ytimg.com", "instagram.com", "twitter.com", "cdn.syndication.twimg.com")

MEASURE = """() => {
  const vw = document.documentElement.clientWidth;
  const out = {vw, scrollW: document.documentElement.scrollWidth, over: [], textOver: [], imgs: [], ld: []};
  const skip = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') return true;
    // 横スクロール枠の中は対象外（楽天カード等、既存仕様）
    let p = el.parentElement;
    while (p) { const s = getComputedStyle(p); if (s.overflowX === 'auto' || s.overflowX === 'scroll') return true; p = p.parentElement; }
    return false;
  };
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName) || skip(el)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (r.right > vw + 0.8 || r.left < -0.8)
      out.over.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1), tx:(el.textContent||'').trim().slice(0,24)});
    if (['P','LI','TD','TH','H1','H2','H3','SPAN','A','DIV','B'].includes(el.tagName) && el.childElementCount === 0 && el.textContent.trim()) {
      if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0)
        out.textOver.push({t:el.tagName, c:(el.className||'').toString().slice(0,30), sw:el.scrollWidth, cw:el.clientWidth, tx:el.textContent.trim().slice(0,20)});
    }
  }
  for (const i of document.images) if (!i.complete || i.naturalWidth === 0) out.imgs.push(i.getAttribute('src'));
  for (const s of document.querySelectorAll('script[type="application/ld+json"]')) {
    try { JSON.parse(s.textContent); } catch (e) { out.ld.push(String(e)); }
  }
  const uniq = a => { const st = new Set(); return a.filter(o => { const k = JSON.stringify(o); if (st.has(k)) return false; st.add(k); return true; }); };
  out.over = uniq(out.over).slice(0, 10); out.textOver = uniq(out.textOver).slice(0, 10);
  return out;
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def run(browser, page_path, width, mobile):
    ctx = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=2, is_mobile=mobile, has_touch=mobile)
    pg = ctx.new_page()
    pg.route("**/*", lambda r: r.abort() if any(s in r.request.url for s in BLOCK) else r.continue_())
    pg.goto(f"http://127.0.0.1:8849/{page_path}", wait_until="load")
    pg.wait_for_timeout(600)
    r = pg.evaluate(MEASURE)
    ctx.close()
    ok = r["scrollW"] <= r["vw"] and not r["over"] and not r["textOver"] and not r["imgs"] and not r["ld"]
    print(("OK " if ok else "NG "), f"{page_path:46s} {width:5d}", f"scrollW={r['scrollW']} vw={r['vw']}",
          f"over={len(r['over'])} text={len(r['textOver'])} img={len(r['imgs'])} ld={len(r['ld'])}")
    if not ok:
        for k in ("over", "textOver", "imgs", "ld"):
            for it in r[k][:6]:
                print("     ", k, it)
    return ok


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 8849), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    ng = 0
    total = 0
    for page_path in PAGES:
        # WebKit: ページごとにブラウザを起動（連続ページのクラッシュ回避）
        with sync_playwright() as pw:
            b = pw.webkit.launch()
            for w in (390, 360, 320):
                total += 1
                try:
                    if not run(b, page_path, w, True):
                        ng += 1
                except Exception as e:
                    ng += 1
                    print("NG  webkit crash", page_path, w, str(e)[:120])
            b.close()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for page_path in PAGES:
            total += 1
            if not run(b, page_path, 1280, False):
                ng += 1
        b.close()
    srv.shutdown()
    print(f"checked {total} combinations / NG {ng}")


if __name__ == "__main__":
    main()
