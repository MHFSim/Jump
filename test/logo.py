import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);B=[]
        for i,(w,h,l) in enumerate([(360,640,'en'),(412,915,'de'),(320,568,'de')]):
            c=await b.new_context(viewport={'width':w,'height':h},has_touch=True,device_scale_factor=1.5);pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));await pg.add_init_script("window.NOLAN=1;try{localStorage.setItem('lang','%s')}catch(e){}"%l);await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(350);await pg.screenshot(path=f'/tmp/s{i}.png');await pg.wait_for_timeout(2600);await pg.screenshot(path=f'/tmp/m{i}.png');print(w,er,await pg.title(),await pg.evaluate("[$('#brand').scrollWidth,$('#brand').clientWidth,$('#verN').textContent]"));B+=[f'/tmp/s{i}.png',f'/tmp/m{i}.png'];await c.close()
        await b.close();z=Image.new('RGB',(6*340,740),'white')
        for i,f in enumerate(B):q=Image.open(f).convert('RGB');q.thumbnail((332,736));z.paste(q,(i*340,2))
        z.save('test/logo.png')
asyncio.run(main())
