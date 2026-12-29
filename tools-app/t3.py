from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for u in ('index.html','zz.html'):
        c=b.new_context(viewport={'width':390,'height':820}); g=c.new_page(); e=[]; g.on('pageerror',lambda x:e.append(str(x))); g.goto('http://127.0.0.1:8131/'+u); g.wait_for_timeout(2500); f=g if u[0]=='i' else g.frames[1]
        f.locator('[data-lang="th"]:visible').first.click(); g.wait_for_timeout(1200); f.locator('#tabBible').click(); g.wait_for_timeout(1000)
        f.evaluate("(()=>{const s=document.getElementById('bookSelect');s.value='JHN';s.dispatchEvent(new Event('change',{bubbles:true}))})()"); g.wait_for_timeout(1500); f.evaluate("document.getElementById('playBtn').click()"); g.wait_for_timeout(3500)
        print(u,f.locator('.chapter-num').first.text_content(),f.locator('.verse').first.text_content()[:40],f.locator('#curTime').text_content(),f.locator('#audioControls:visible').count(),e)
