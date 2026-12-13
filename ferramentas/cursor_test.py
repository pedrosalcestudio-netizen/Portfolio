import asyncio,sys,subprocess,time
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8765/contact/'); await pg.wait_for_timeout(800)
        st=lambda: pg.evaluate("(()=>{const c=document.querySelector('.site-cursor');const r=c.getBoundingClientRect();return {cls:c.className,centro:[Math.round(r.left+r.width/2),Math.round(r.top+r.height/2)],tam:Math.round(r.width),cursor_nativo:getComputedStyle(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)||document.body).cursor}})()")
        await pg.mouse.move(700,300); await pg.wait_for_timeout(400); print('área vazia (700,300):',await st())
        a=pg.locator('header.sn a.navlink').nth(1); bb=await a.bounding_box(); await pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2); await pg.wait_for_timeout(400); print('sobre link:',await st())
        i=pg.locator('input[name=Name]:visible').first; await i.scroll_into_view_if_needed(); bb=await i.bounding_box(); await pg.mouse.move(bb['x']+40,bb['y']+bb['height']/2); await pg.wait_for_timeout(400); print('sobre campo:',await st())
        for path in ['/projects/cabeceo/','/en/','/404.html']:
            await pg.goto('http://localhost:8765'+path); await pg.wait_for_timeout(500); await pg.mouse.move(600,400); await pg.wait_for_timeout(300)
            print(path,'bolinha ativa:',await pg.evaluate("!!document.querySelector('.site-cursor.is-on') && document.documentElement.classList.contains('has-dot')"))
        ctx=await b.new_context(viewport={'width':390,'height':800},is_mobile=True,has_touch=True); m=await ctx.new_page(); await m.goto('http://localhost:8765/'); await m.wait_for_timeout(500)
        print('celular sem bolinha:',await m.evaluate("!document.querySelector('.site-cursor') && !document.documentElement.classList.contains('has-dot')"))
        print('erros JS:',errs or 'nenhum'); await b.close()
asyncio.run(main()); srv.kill()
