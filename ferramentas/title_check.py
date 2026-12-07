import asyncio,sys,subprocess,time
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS='''()=>[...document.querySelectorAll('a.pcard')].filter(a=>a.offsetParent).map(a=>{const c=a.getBoundingClientRect(),img=a.querySelector('img').getBoundingClientRect(),t=a.querySelector('.pcard-title').getBoundingClientRect();
const visL=Math.max(c.left,img.left),visR=Math.min(c.right,img.right),visB=Math.min(c.bottom,img.bottom);
return {L:Math.round(t.left-visL),B:Math.round(visB-t.bottom),ok:t.left>=visL-0.5&&t.right<=visR+0.5&&t.bottom<=visB+0.5}})'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); bad=0
        for path in ['/','/projects/','/en/','/en/projects/']:
            for W in [360,390,600,810,1024,1200,1440,1920,2560]:
                pg=await b.new_page(viewport={'width':W,'height':900}); await pg.goto('http://localhost:8765'+path); await pg.wait_for_timeout(500)
                r=await pg.evaluate(JS); bad+=sum(not x['ok'] for x in r)
                print(f'{path:14s}{W:5d}', sorted({(x['L'],x['B'],x['ok']) for x in r})); await pg.close()
        print('FORA DO LUGAR:',bad); await b.close()
asyncio.run(main()); srv.kill()
