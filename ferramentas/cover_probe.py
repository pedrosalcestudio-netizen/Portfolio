import asyncio,sys,subprocess,time,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS='''()=>[...document.querySelectorAll('a.pcard')].filter(a=>a.offsetParent).map(a=>{
 const c=a.getBoundingClientRect(); const img=a.querySelector('img'); const r=img.getBoundingClientRect();
 // cadeia do img até o card: elementos com largura diferente da do card
 const chain=[];let e=img.parentElement;while(e&&e!==a){const b=e.getBoundingClientRect();const s=getComputedStyle(e);chain.push([[...e.classList].filter(x=>/^framer-[a-z0-9]{5,8}$/.test(x)).join('.'),Math.round(b.width),Math.round(b.height),s.width,s.overflow,s.backgroundColor]);e=e.parentElement}
 return {slug:decodeURIComponent(a.getAttribute('href')).split('/').slice(-2,-1)[0],card:[Math.round(c.width),Math.round(c.height)],img:[Math.round(r.left-c.left),Math.round(r.width),Math.round(r.height)],nat:[img.naturalWidth,img.naturalHeight],fit:getComputedStyle(img).objectFit,
  white:Math.max(0,Math.round(r.left-c.left))+Math.max(0,Math.round(c.right-r.right)),chain}})'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for path in ['/','/projects/']:
            for W in [390,810,1280,1440,1680,1920,2560]:
                pg=await b.new_page(viewport={'width':W,'height':900}); await pg.goto('http://localhost:8765'+path); await pg.wait_for_timeout(700)
                r=await pg.evaluate(JS)
                print(f'{path:11s}{W:5d}',[(x['slug'],x['card'],'img',x['img'][1:],'branco',x['white']) for x in r])
                if W==1920 and path=='/': print(json.dumps(r[0]['chain'],ensure_ascii=False)); print([ (x['slug'],x['nat'],x['fit']) for x in r])
                await pg.close()
        await b.close()
asyncio.run(main()); srv.kill()
