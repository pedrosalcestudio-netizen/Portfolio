import asyncio, json, sys, subprocess, time, urllib.parse
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
VPS=[('mobile',390,844)] if 'mobile' in sys.argv else [('desktop',1440,900),('mobile',390,844)]
names=[l.strip() for l in open('raw/names.txt')]
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
def path(n):
    return '/' if n=='index' else '/'+urllib.parse.quote('/'.join(n.split('__')))+'/'
async def scroll(pg):
    h=await pg.evaluate('document.body.scrollHeight'); y=0
    while y<h:
        y+=500; await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(120); h=await pg.evaluate('document.body.scrollHeight')
    await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(800)
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for vp,w,h in VPS:
            ctx=await b.new_context(viewport={'width':w,'height':h},is_mobile=vp=='mobile',has_touch=vp=='mobile')
            ext=[]
            async def route(r):
                if r.request.url.startswith('http://localhost:8765'): await r.continue_()
                else: ext.append(r.request.url); await r.abort()
            await ctx.route('**/*',route)
            for n in names:
                pg=await ctx.new_page(); errs=[]
                pg.on('response',lambda r,errs=errs: errs.append((r.status,r.url)) if r.status>=400 else None)
                await pg.goto('http://localhost:8765'+path(n),wait_until='load',timeout=90000); await pg.wait_for_timeout(1500); await scroll(pg)
                f=f'raw/copy_shots/{n}.{vp}.png'; await pg.screenshot(path=f,full_page=True); await pg.close()
                a=Image.open(f'raw/shots/{n}.{vp}.png').convert('RGB'); c=Image.open(f).convert('RGB')
                hh=min(a.height,c.height); d=ImageChops.difference(a.crop((0,0,a.width,hh)),c.crop((0,0,c.width,hh))).convert('L')
                diff=sum(1 for px in d.get_flattened_data() if px>40)/(a.width*hh)
                res[(n,vp)]=(a.height,c.height,round(diff*100,2),errs[:3])
                print(vp,n,'altura orig/copia',a.height,c.height,'pixels diferentes %',round(diff*100,2),errs[:2],flush=True)
            print('externos bloqueados:',sorted(set(u.split('/')[2] for u in ext)))
            await ctx.close()
        await b.close()
asyncio.run(main()); srv.kill()
