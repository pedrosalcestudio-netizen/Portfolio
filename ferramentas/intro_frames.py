import asyncio,sys,subprocess,time
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for W,H,touch in [(1440,900,False),(390,800,True)]:
            ctx=await b.new_context(viewport={'width':W,'height':H},is_mobile=touch,has_touch=touch); pg=await ctx.new_page()
            await pg.goto('http://localhost:8765/'); await pg.wait_for_timeout(1500)
            await pg.add_style_tag(content='.site-cursor{display:none!important}')
            D=await pg.evaluate("document.querySelector('.intro-pin').offsetHeight-innerHeight")
            tiles=[]
            for f in [0,0.25,0.5,0.75,1.0,1.35]:
                y=int(D*f); await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(700)
                info=await pg.evaluate("(()=>{const h=document.querySelector('.framer-1iylh33').getBoundingClientRect();const l=document.querySelector('.intro-logo');const g=document.querySelector('.intro-gif');return [Math.round(h.top),getComputedStyle(l).opacity,g.style.filter]})()")
                print(W,f'progresso {f:.2f} scrollY {y}: topo do hero na tela {info[0]}px, logo opacidade {float(info[1]):.2f}, gif {info[2]}')
                im=Image.open(__import__('io').BytesIO(await pg.screenshot())).convert('RGB'); tw=360 if W>500 else 180
                im=im.resize((tw,round(im.height*tw/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,64,16),fill='black'); d.text((3,3),f'{int(f*100)}%',fill='white'); tiles.append(im)
            sheet=Image.new('RGB',(sum(t.width+6 for t in tiles),tiles[0].height),'red'); x=0
            for t in tiles: sheet.paste(t,(x,0)); x+=t.width+6
            sheet.save(f'/home/claude/probe/intro_{W}.png'); await ctx.close()
        await b.close()
asyncio.run(main()); srv.kill()
