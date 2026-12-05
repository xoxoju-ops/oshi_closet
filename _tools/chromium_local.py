# -*- coding: utf-8 -*-
import asyncio, json, sys, threading, functools, http.server, socketserver
from playwright.async_api import async_playwright
ROOT="/workspace/work/oshi-closet-repo"; PORT=8820
PAGES=["index.html","about.html","privacy.html","404.html","articles/nayeon-gelatopique-pajama.html"]
WIDTHS=[320,360,390,414,1280]
def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address=True
    socketserver.TCPServer(("127.0.0.1",PORT),h).serve_forever()
threading.Thread(target=serve,daemon=True).start()

JS = """
() => {
  const vw = document.documentElement.clientWidth;
  const out = {vw, scrollW: document.documentElement.scrollWidth, over:[], outside:[], textOver:[], embeds:[]};
  const card = document.querySelector('.entry-card') || document.querySelector('.notfound') || document.querySelector('.page-body') || document.querySelector('main .wrap');
  let L=null,R=null;
  if (card){ const cr=card.getBoundingClientRect(); const cs=getComputedStyle(card);
    L=cr.left+parseFloat(cs.paddingLeft); R=cr.right-parseFloat(cs.paddingRight); }
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (r.right > vw + 0.5 || r.left < -0.5)
      out.over.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (card && card !== el && card.contains(el) && (r.right > R + 0.5 || r.left < L - 0.5))
      out.outside.push({t:el.tagName, c:(el.className||'').toString().slice(0,40), l:+r.left.toFixed(1), rt:+r.right.toFixed(1)});
    if (el.tagName==='IFRAME') out.embeds.push({src:(el.src||'').slice(0,40), w:+r.width.toFixed(1), rt:+r.right.toFixed(1)});
  }
  const uniq = a => { const s=new Set(); return a.filter(o=>{const k=JSON.stringify(o); if(s.has(k))return false; s.add(k); return true;}); };
  out.over=uniq(out.over).slice(0,10); out.outside=uniq(out.outside).slice(0,10); out.embeds=uniq(out.embeds);
  return out;
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for page_path in PAGES:
            for w in WIDTHS:
                ctx = await b.new_context(viewport={"width":w,"height":844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                    user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1")
                pg = await ctx.new_page()
                await pg.goto(f"http://127.0.0.1:{PORT}/{page_path}", wait_until="load")
                await pg.wait_for_timeout(5000)
                r = await pg.evaluate(JS)
                ok = r['scrollW'] <= r['vw'] and not r['over'] and not r['outside']
                print(("OK " if ok else "NG ") + f"{page_path:48s} {w:5d} scrollW={r['scrollW']}")
                if not ok:
                    print("   over:", r['over']); print("   outside:", r['outside'])
                if 'nayeon' in page_path and w==390:
                    print("   embeds:", r['embeds'])
                await ctx.close()
        await b.close()
asyncio.run(main())
