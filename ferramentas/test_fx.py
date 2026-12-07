"""Testa animações, parallax e hovers da cópia (servidor local, sem internet)."""
import asyncio, os, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '..', 'probe') if len(sys.argv) < 2 else sys.argv[1]
os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', os.path.join(ROOT, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
B = 'http://localhost:8765'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900})
        async def route(r):
            await (r.continue_() if r.request.url.startswith(B) else r.abort())
        await ctx.route('**/*', route)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '/', wait_until='load')
        await pg.wait_for_timeout(150)
        early = await pg.evaluate("[...document.querySelectorAll('[data-fx=up]')].map(e=>(+getComputedStyle(e).opacity).toFixed(2))")
        await pg.wait_for_timeout(2000)
        late = await pg.evaluate("[...document.querySelectorAll('[data-fx=up]')].filter(e=>e.offsetParent).map(e=>getComputedStyle(e).opacity)")
        print('entrada (150ms / 2s):', early, late)
        rv = "[...document.querySelectorAll('[data-fx=reveal]')].filter(e=>e.offsetParent).map(e=>getComputedStyle(e).opacity)"
        print('reveal antes de rolar:', await pg.evaluate(rv))
        for _ in range(12):
            await pg.mouse.wheel(0, 250); await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(1800)
        print('reveal depois de rolar:', await pg.evaluate(rv))
        await pg.evaluate('window.scrollTo(0,400)'); await pg.wait_for_timeout(600)
        print('parallax em scrollY=400:', await pg.evaluate("[...document.querySelectorAll('[data-speed]')].filter(e=>e.offsetParent).map(e=>e.dataset.speed+' -> '+e.style.translate)"))
        print('lenis ativo:', await pg.evaluate("document.documentElement.classList.contains('lenis')"))
        print('erros JS:', errs or 'nenhum')
        await ctx.close()
        # Hover do card em várias larguras
        for path in ['/projects/', '/']:
            for W in [768, 1024, 1440, 1920]:
                ctx = await b.new_context(viewport={'width': W, 'height': 1000}); await ctx.route('**/*', route)
                pg = await ctx.new_page(); await pg.goto(B + path, wait_until='load'); await pg.wait_for_timeout(1800)
                card = pg.locator('a.pcard').nth(2)
                await card.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
                bb = await card.bounding_box()
                await pg.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); await pg.wait_for_timeout(900)
                info = await card.evaluate("a=>{const t=a.querySelector('.pcard-title').getBoundingClientRect(),c=a.getBoundingClientRect();return {left:Math.round(t.left-c.left),bottom:Math.round(c.bottom-t.bottom),fs:getComputedStyle(a.querySelector('.pcard-title')).fontSize,card:Math.round(c.width)+'x'+Math.round(c.height),inside:t.left>=c.left&&t.right<=c.right&&t.bottom<=c.bottom}}")
                print(path, W, info)
                await card.screenshot(path=f"{OUT}/card_{path.strip('/') or 'home'}_{W}.png")
                await ctx.close()
        await b.close()
asyncio.run(main()); srv.kill()
