"""Teste geral: todas as páginas em 3 larguras, links internos, imagens, erros JS e estouro horizontal."""
import asyncio, os, subprocess, sys, time, glob, urllib.parse
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
B = 'http://localhost:8765'
pages = sorted('/' + os.path.relpath(os.path.dirname(f), SITE).replace('.', '') + '/' for f in glob.glob(SITE + '/**/index.html', recursive=True))
pages = [p.replace('//', '/') for p in pages]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        problems = []; links = set()
        for W, touch in [(390, True), (810, True), (1440, False)]:
            ctx = await b.new_context(viewport={'width': W, 'height': 850}, is_mobile=touch, has_touch=touch)
            async def route(r):
                await (r.continue_() if r.request.url.startswith(B) else r.abort())
            await ctx.route('**/*', route)
            for path in pages:
                pg = await ctx.new_page(); errs = []; bad = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.on('response', lambda r: bad.append(r.url) if r.status >= 400 and r.url.startswith(B) else None)
                await pg.goto(B + urllib.parse.quote(path), wait_until='load')
                h = await pg.evaluate('document.body.scrollHeight')
                for y in range(0, h, 700):
                    await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(25)
                await pg.wait_for_timeout(400)
                r = await pg.evaluate("""(()=>({over: document.documentElement.scrollWidth - innerWidth,
                    broken: [...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.offsetParent).map(i=>i.src),
                    links: [...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>h.startsWith('/')),
                    nav: !!document.querySelector('header.sn'), foot: !!document.querySelector('footer.sf')}))()""")
                links.update(r['links'])
                issues = []
                if errs: issues.append(f'erros JS {errs[:2]}')
                if bad: issues.append(f'arquivos 404 {bad[:3]}')
                if r['broken']: issues.append(f'imagens quebradas {r["broken"][:2]}')
                if r['over'] > 1: issues.append(f'estouro horizontal {r["over"]}px')
                if not r['nav'] or not r['foot']: issues.append(f'menu={r["nav"]} rodapé={r["foot"]}')
                if issues: problems.append((W, path, issues))
                await pg.close()
            await ctx.close()
        # links internos
        pg = await b.new_page(); dead = []
        for l in sorted(links):
            u = l.split('#')[0] or '/'
            resp = await pg.request.get(B + u)
            if resp.status >= 400 and not u.endswith('404'): dead.append((l, resp.status))
        print(f'{len(pages)} páginas x 3 larguras')
        print('problemas:', problems or 'nenhum')
        print(f'links internos testados: {len(links)} | quebrados:', dead or 'nenhum')
        await b.close()
asyncio.run(main()); srv.kill()
