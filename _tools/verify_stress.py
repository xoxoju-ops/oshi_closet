# -*- coding: utf-8 -*-
"""WebKit: 埋め込み・長い英数字塊を最悪ケースで差し込んでも箱から出ないか"""
import asyncio, json, threading, functools, http.server, socketserver
from playwright.async_api import async_playwright
ROOT="/workspace/work/oshi-closet-repo"; PORT=8830
def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address=True
    socketserver.TCPServer(("127.0.0.1",PORT),h).serve_forever()
threading.Thread(target=serve,daemon=True).start()

INJECT = """
() => {
  // X/Instagram ウィジェットが既定幅(550/540)の iframe を挿した場合を再現
  const mk = (w,h) => { const f=document.createElement('iframe'); f.style.width=w+'px'; f.style.height=h+'px'; f.style.border='0'; f.setAttribute('width',w); f.setAttribute('height',h); return f; };
  document.querySelectorAll('.embed--x,.embed--ig').forEach(b=>{ b.querySelectorAll('blockquote').forEach(q=>q.style.display='none'); b.appendChild(mk(550,400)); });
  // 長い英数字（改行不能）を結論ボックスとFAQに差し込む
  const long = 'https://example.com/very/long/path/without/any/spaces/PIQ0126F0147/abcdefghijklmnopqrstuvwxyz';
  const vli = document.querySelector('.verdict li');
  vli.insertAdjacentHTML('beforeend',' '+long);
  const fa = document.querySelector('.faq__a');
  fa.insertAdjacentHTML('beforeend',' '+long);
  return true;
}
"""
JS = """
() => {
  const vw = document.documentElement.clientWidth;
  const card = document.querySelector('.entry-card');
  const cr=card.getBoundingClientRect(), cs=getComputedStyle(card);
  const L=cr.left+parseFloat(cs.paddingLeft), R=cr.right-parseFloat(cs.paddingRight);
  const bad=[]; const emb=[];
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT','STYLE','BR'].includes(el.tagName)) continue;
    const r=el.getBoundingClientRect(); if(!r.width&&!r.height) continue;
    if (r.right > vw+0.5 || r.left < -0.5) bad.push({t:el.tagName,c:(el.className||'').toString().slice(0,40),rt:+r.right.toFixed(1)});
    if (el.tagName==='IFRAME') emb.push({w:+r.width.toFixed(1), rt:+r.right.toFixed(1)});
  }
  return {vw, scrollW:document.documentElement.scrollWidth, over:bad.slice(0,8), embeds:emb, cardR:+cr.right.toFixed(1)};
}
"""
async def main():
    async with async_playwright() as p:
        b=await p.webkit.launch()
        for w in (320,360,390,1280):
            pg=await b.new_page(viewport={"width":w,"height":900}, device_scale_factor=2)
            await pg.goto(f"http://127.0.0.1:{PORT}/articles/nayeon-gelatopique-pajama.html", wait_until="load")
            await pg.evaluate(INJECT)
            await pg.wait_for_timeout(300)
            r=await pg.evaluate(JS)
            ok = r['scrollW']<=r['vw'] and not r['over']
            print(("OK " if ok else "NG "), w, "scrollW=",r['scrollW'], "iframes=",r['embeds'], ("" if ok else r['over']))
            await pg.close()
        await b.close()
asyncio.run(main())
