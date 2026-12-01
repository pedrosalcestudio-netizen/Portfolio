import asyncio,sys,subprocess,time
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
B='http://localhost:8765'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(B+'/',wait_until='load'); await pg.wait_for_timeout(1000)
        nav=lambda: pg.evaluate("getComputedStyle(document.querySelector('[data-scroll-nav]')).opacity")
        r=[await nav()]
        await pg.mouse.wheel(0,800); await pg.wait_for_timeout(800); r.append(await nav())
        await pg.mouse.wheel(0,-300); await pg.wait_for_timeout(800); r.append(await nav())
        print('nav topo/desce/sobe:',r)
        await pg.mouse.move(500,400,steps=4); await pg.wait_for_timeout(500)
        print('cursor:',await pg.evaluate("(()=>{const c=document.querySelector('.site-cursor');return getComputedStyle(c).opacity+' '+c.style.transform})()"))
        # language
        await pg.select_option('[data-lang-picker] >> nth=0','YDaQfOusU'); await pg.wait_for_load_state('load'); print('idioma ->',pg.url)
        await pg.goto(B+'/en/projects/cabeceo/'); await pg.select_option('[data-lang-picker] >> nth=0','default'); await pg.wait_for_load_state('load'); print('idioma ->',pg.url)
        # links
        await pg.goto(B+'/'); hrefs=await pg.evaluate("[...new Set([...document.querySelectorAll('a')].map(a=>a.getAttribute('href')))]"); print('links home:',hrefs)
        # search
        await pg.goto(B+'/projects/'); await pg.wait_for_timeout(800)
        inp=pg.locator('input[type=text]').first; await inp.fill('tango')
        vis=await pg.evaluate("[...document.querySelectorAll('a[href*=\"/projects/\"]')].filter(a=>a.offsetParent&&/projects\\/[^/]+\\/$/.test(a.getAttribute('href'))).map(a=>a.getAttribute('href'))")
        print('busca tango:',vis); await inp.fill('')
        # videos
        await pg.goto(B+'/projects/vidya/'); await pg.wait_for_timeout(2500)
        print('videos vidya:',await pg.evaluate("[...document.querySelectorAll('video')].map(v=>[v.getAttribute('src'),v.paused,v.readyState,v.muted])"))
        await pg.goto(B+'/projects/japao/'); print('vimeo:',await pg.evaluate("[...document.querySelectorAll('iframe')].map(i=>i.src)"))
        # broken local refs across all pages
        bad=set()
        pg.on('response',lambda r: bad.add((r.status,r.url)) if r.status>=400 and 'localhost' in r.url else None)
        for path in ['/','/projects/','/contact/','/en/','/projects/cabeceo/','/projects/s%C3%B3-meu/','/projects/cambar%C3%A1/','/en/projects/japao/']:
            await pg.goto(B+path,wait_until='load')
        print('404 locais:',bad or 'nenhum'); print('erros JS:',errs or 'nenhum')
        await b.close()
asyncio.run(main()); srv.kill()
