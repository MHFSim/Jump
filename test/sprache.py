import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},has_touch=True);pg=await c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));await pg.add_init_script("window.NOLAN=1");await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(2200);r=[]
        for i in range(8):
            l=['de','en'][i%2];await pg.tap('#gear');await pg.wait_for_timeout(500);await pg.tap(f'[data-l={l}]');await pg.wait_for_timeout(2600);r.append(await pg.evaluate("LANG+':'+$('#go').textContent"))
        await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(300);print(r,'nach Neustart',await pg.evaluate('LANG'),er);await b.close()
asyncio.run(main())
