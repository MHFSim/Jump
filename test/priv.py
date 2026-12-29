import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':360,'height':640},has_touch=True,device_scale_factor=2);pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));await pg.add_init_script("window.NOLAN=1;try{localStorage.setItem('lang','de')}catch(e){}");await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(2500);await pg.tap('#gear');await pg.wait_for_timeout(500);await pg.tap('#privB');await pg.wait_for_timeout(400);await pg.screenshot(path='test/priv.png');await pg.tap('#pvX');print(await pg.evaluate("$('#priv').classList.contains('open')"),er);await b.close()
asyncio.run(main())
