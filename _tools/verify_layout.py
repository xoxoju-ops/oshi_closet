# -*- coding: utf-8 -*-
"""WebKit(MiniBrowser) で全ページ・複数幅のレイアウト検査。
 - documentElement.scrollWidth <= innerWidth
 - すべての要素が .entry-card(記事カード) の内側に収まる
 - テキストが親の箱からはみ出していない（li/p の scrollWidth <= clientWidth）
"""
import asyncio, json, sys, threading, functools, http.server, socketserver
from playwright.async_api import async_playwright
ROOT="/workspace/work/oshi-closet-repo"; PORT=int(sys.argv[1]) if len(sys.argv)>1 else 8813
PAGES=["index.html","about.html","privacy.html","404.html","articles/nayeon-gelatopique-pajama.html","articles/nayeon-mina-ep03-favorites.html"]
WIDTHS=[320,360,390,414,1280]

def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address=True
    socketserver.TCPServer(("127.0.0.1",PORT),h).serve_forever()
threading.Thread(target=serve,daemon=True).start()

JS = """
() => {
  const vw = window.innerWidth;
  const de = document.documentElement;
  const out = {vw, scrollW: de.scrollWidth, bodyW: document.body.getBoundingClientRect().width, over: [], outside: [], textOver: []};
  const card = document.querySelector('.entry-card') || document.querySelector('.notfound') || document.querySelector('.page-body') || document.querySelector('main .wrap');
  let L=null,R=null;
  if (card){ const cr=card.getBoundingClientRect(); const cs=getComputedStyle(card);
    L=cr.left+parseFloat(cs.paddingLeft); R=cr.right-parseFloat(cs.paddingRight);
    out.cardRight=+cr.right.toFixed(1); }
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (r.right > vw + 0.5 || r.left < -0.5)
      out.over.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (card && card !== el && card.contains(el) && (r.right > R + 0.5 || r.left < L - 0.5))
      out.outside.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1), w:+r.width.toFixed(1)});
    if (['P','LI','TD','TH','H1','H2','H3','SPAN','A','DIV'].includes(el.tagName) && el.childElementCount===0 && el.textContent.trim()) {
      if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0)
        out.textOver.push({t:el.tagName, c:(el.className||'').toString().slice(0,30), sw:el.scrollWidth, cw:el.clientWidth, txt:el.textContent.trim().slice(0,20)});
    }
  }
  // 重複除去
  const uniq = a => { const s=new Set(); return a.filter(o=>{const k=JSON.stringify(o); if(s.has(k))return false; s.add(k); return true;}); };
  out.over=uniq(out.over).slice(0,15); out.outside=uniq(out.outside).slice(0,15); out.textOver=uniq(out.textOver).slice(0,10);
  return out;
}
"""
async def main():
    bad = 0
    async with async_playwright() as p:
        b = await p.webkit.launch()
        for page_path in PAGES:
            for w in WIDTHS:
                pg = await b.new_page(viewport={"width":w,"height":844}, device_scale_factor=2)
                await pg.goto(f"http://127.0.0.1:{PORT}/{page_path}", wait_until="load")
                try: await pg.evaluate("document.fonts.ready")
                except Exception: pass
                await pg.wait_for_timeout(600)
                r = await pg.evaluate(JS)
                ok = r['scrollW'] <= r['vw'] and not r['over'] and not r['outside'] and not r['textOver']
                status = "OK " if ok else "NG "
                if not ok: bad += 1
                print(f"{status}{page_path:48s} {w:5d}  scrollW={r['scrollW']:5d} vw={r['vw']:5d}")
                if not ok:
                    for k in ('over','outside','textOver'):
                        for it in r[k]:
                            print("      ", k, it)
                await pg.close()
        await b.close()
    print("NG count:", bad)
asyncio.run(main())
