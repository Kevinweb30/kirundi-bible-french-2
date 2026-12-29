from playwright.sync_api import sync_playwright
import json
UA='Mozilla/5.0 (Linux; Android 14; SM-A155F) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context(user_agent=UA,viewport={'width':390,'height':800},device_scale_factor=2,service_workers='block',locale='th-TH'); g=c.new_page(); e=[];bad=[]
    g.on('pageerror',lambda x:e.append(str(x))); g.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 else None); g.on('request',lambda r:bad.append(('ext',r.url)) if '127.0.0.1' not in r.url and not r.url.startswith(('data:','blob:')) else None)
    S=lambda n:g.screenshot(path=f'/tmp/shots/s_{n}.png')
    g.goto('http://127.0.0.1:8130/index.html'); g.wait_for_timeout(1500); S('0lang'); g.locator('[data-lang="th"]:visible').first.click(); g.wait_for_timeout(1800); S('1home'); g.screenshot(path='/tmp/shots/s_1full.png',full_page=True)
    def go(code,ch):
        g.evaluate("([c])=>{const s=document.getElementById('bookSelect');s.value=c;s.dispatchEvent(new Event('change',{bubbles:true}))}",[code]); g.wait_for_timeout(900); g.evaluate("([h])=>{const s=document.getElementById('chapterSelect');s.value=h;s.dispatchEvent(new Event('change',{bubbles:true}))}",[str(ch)]); g.wait_for_timeout(1300)
    g.locator('#tabBible').click(); g.wait_for_timeout(1000); S('2books'); g.keyboard.press('Escape'); g.goto('http://127.0.0.1:8130/index.html#JHN.3.16'); g.reload(); g.wait_for_timeout(2000); go('JHN',3); S('3read')
    print('audio bar',g.locator('#audioControls:visible').count(),g.locator('#durTime').text_content()); g.locator('#playBtn').click(); g.wait_for_timeout(3000)
    for _ in range(4): g.locator('#skipFwdBtn').click(); g.wait_for_timeout(200)
    g.wait_for_timeout(1500); T=[v['start'] for v in json.load(open('/home/claude/thai-bible/data/books/JHN.json'))['chapters']['3']['verses']]; ct=g.locator('#curTime').text_content(); sec=int(ct.split(':')[0])*60+int(ct.split(':')[1]); print('time',ct,'highlighted',g.evaluate("(document.querySelector('.verse.active .vnum')||{}).textContent"),'expected',max(i+1 for i,x in enumerate(T) if x<=sec+.6)); S('4play'); g.locator('#playBtn').click()
    go('PSA',23); S('5psa'); go('GEN',1); S('6gen'); print('GEN note:',g.locator('#noAudioText').text_content()); go('ACT',8); print(g.evaluate("document.querySelector('.verse.fn').textContent"))
    g.locator('.verse').nth(3).click(); g.wait_for_timeout(400); S('7verse'); g.locator('#vaPicture').click(); g.wait_for_timeout(2500); S('8pic'); g.keyboard.press('Escape'); g.wait_for_timeout(300)
    def sheet(row,n):
        g.evaluate("(()=>{const s=document.getElementById('sheetBackdrop'); if(!s.hidden){const d=document.getElementById('sheetDone')||document.querySelector('.sheet .done'); d&&d.click()} })()"); g.wait_for_timeout(300); g.evaluate("(r)=>document.getElementById(r).click()",row); g.wait_for_timeout(1800); S(n)
    for r,n in (('dRowPlan','a_plan'),('dRowDownloads','b_down'),('dRowAppearance','c_look'),('dRowAbout','d_about'),('dRowSupport','e_contact'),('dRowDaily','f_daily'),('dRowMarks','g_marks')): sheet(r,n)
    g.evaluate("document.getElementById('sheetBackdrop').click()"); g.reload(); g.wait_for_timeout(1500); g.evaluate("document.getElementById('searchBtn').click()"); g.wait_for_timeout(500); g.keyboard.type('พระเจ้ารักโลก'); g.wait_for_timeout(3500); print('search:',[x[:60] for x in g.locator('.search-result').all_text_contents()][:4]); S('h_search')
    print('errors',e,'bad',bad[:12]); 
    txt=g.evaluate("(()=>{const w=document.createTreeWalker(document.body,4);const o=[];let n;while(n=w.nextNode()){const t=n.textContent.trim();if(t&&/[A-Za-z]{3}/.test(t)&&!['SCRIPT','STYLE'].includes(n.parentElement.tagName))o.push(t.slice(0,60))}return [...new Set(o)]})()"); print('latin words left:',txt)
