import asyncio,sys,subprocess,time
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','/home/claude/portfolio/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for path in ['/','/en/']:
            for W,touch in [(390,True),(810,True),(1024,False),(1288,False),(1440,False),(1920,False),(2560,False)]:
                ctx=await b.new_context(viewport={'width':W,'height':800},is_mobile=touch,has_touch=touch); pg=await ctx.new_page()
                await pg.goto('http://localhost:8765'+path); await pg.wait_for_timeout(500)
                r=await pg.evaluate("""(()=>{const a=[...document.querySelectorAll('a.pcard')].filter(x=>x.offsetParent);const last=a[a.length-1].getBoundingClientRect();
                // próximo bloco visível abaixo do último card: a seção do contato
                const c=[...document.querySelectorAll('[data-framer-name]')].map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.top>=last.bottom-2&&r.height>50&&r.width>W*0.5).sort((x,y)=>x[1].top-y[1].top)[0];
                const vw=document.documentElement.clientWidth;
                const side=a.map(x=>{const r=x.getBoundingClientRect();return Math.round(r.left)+Math.round(vw-r.right)});
                return {lastBottom:Math.round(last.bottom+scrollY),next:c?[c[0].dataset.framerName,Math.round(c[1].top+scrollY)]:null,tarja:Math.max(...side),page:document.body.scrollHeight}})()""".replace('W*0.5',str(W*0.5)))
                gap=r['next'][1]-r['lastBottom'] if r['next'] else None
                print(f'{path:5s}{W:5d} fim último card {r["lastBottom"]} → próximo bloco {r["next"]} | vão {gap} | tarja lateral {r["tarja"]} | página {r["page"]}')
                await ctx.close()
        await b.close()
asyncio.run(main()); srv.kill()
