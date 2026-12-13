import asyncio,sys,subprocess,time,io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
SHOTS=sys.argv[1].split(',')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs=[]
        for spec in SHOTS:
            path,W,where,tag=spec.split('|'); W=int(W); touch=W<700
            ctx=await b.new_context(viewport={'width':W,'height':900 if W>700 else 800},is_mobile=touch,has_touch=touch); pg=await ctx.new_page()
            pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto('http://localhost:8765'+path); await pg.wait_for_timeout(900)
            H=await pg.evaluate('document.body.scrollHeight')
            for y in range(0,H,500): await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(30)
            await pg.add_style_tag(content='.site-cursor{display:none!important}')
            if where=='top': y=0
            elif where=='afterintro': y=await pg.evaluate("document.querySelector('.intro-pin')?(document.querySelector('.intro-pin').offsetHeight-innerHeight):0")
            elif where=='end': y=H
            else: y=int(where)
            await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(300)
            await pg.mouse.wheel(0,-5); await pg.wait_for_timeout(900)  # mostra o menu
            await pg.screenshot(path=f'/home/claude/probe/ui_{tag}.png'); await ctx.close()
        print('erros JS:',errs or 'nenhum'); await b.close()
asyncio.run(main()); srv.kill()
