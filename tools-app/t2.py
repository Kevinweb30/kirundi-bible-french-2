from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,l,dark,vw in (('th_dark','th','dark',390),('en','en','light',390),('small','th','light',320)):
        c=b.new_context(viewport={'width':vw,'height':800},device_scale_factor=2,service_workers='block',color_scheme=dark); g=c.new_page(); e=[]; g.on('pageerror',lambda x:e.append(str(x)))
        g.goto('http://127.0.0.1:8130/index.html'); g.wait_for_timeout(1200); g.locator(f'[data-lang="{l}"]:visible').first.click(); g.wait_for_timeout(1500); g.screenshot(path=f'/tmp/shots/z_{n}1.png')
        g.evaluate("(()=>{const m=document.getElementById('homeScreen');m.scrollTop=9999;window.scrollTo(0,9999);document.scrollingElement.scrollTop=9999})()"); g.wait_for_timeout(400); g.screenshot(path=f'/tmp/shots/z_{n}2.png'); g.evaluate("location.hash='#PSA.23.1'"); g.reload(); g.wait_for_timeout(1800); g.screenshot(path=f'/tmp/shots/z_{n}3.png'); g.evaluate("document.getElementById('menuBtn').click()"); g.wait_for_timeout(600); g.screenshot(path=f'/tmp/shots/z_{n}4.png'); print(n,e,g.evaluate("document.documentElement.scrollWidth"))
