from playwright.sync_api import sync_playwright
import json,re,os,glob
F='/home/claude/final/audio/'; I=json.load(open('/home/claude/thai-bible/data/index.json'))['book_order']; H=I[:19]
exe=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') or [None])[0]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe,args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':390,'height':800},service_workers='block',has_touch=True); g=c.new_page(); e=[];asked=[]
    def au(r):
        m=re.search(r'thai-bible-audio-(\d)/audio/((\w{3})_\d+\.mp3)',r.request.url); asked.append(r.request.url)
        if not m or (m[3] in H)!=(m[1]=='1') or not os.path.exists(F+m[2]): return r.fulfill(status=404)
        d=open(F+m[2],'rb').read(); k=re.match(r'bytes=(\d+)-(\d*)',r.request.headers.get('range','') or '')
        if k: i=int(k[1]); j=int(k[2]) if k[2] else len(d)-1; return r.fulfill(status=206,body=d[i:j+1],headers={'Content-Type':'audio/mpeg','Accept-Ranges':'bytes','Content-Range':f'bytes {i}-{j}/{len(d)}','Access-Control-Allow-Origin':'*'})
        r.fulfill(status=200,body=d,headers={'Content-Type':'audio/mpeg','Accept-Ranges':'bytes','Access-Control-Allow-Origin':'*'})
    c.route('**/kevinweb30.github.io/**',au); g.on('pageerror',lambda x:e.append(str(x))); g.on('response',lambda r:e.append(r.url) if r.status>=400 else None)
    g.goto('http://127.0.0.1:8130/index.html'); g.wait_for_timeout(1500); g.locator('[data-lang="th"]:visible').first.click(); g.wait_for_timeout(1200); g.locator('#tabBible').click(); g.wait_for_timeout(800)
    for code,ch in (('GEN',1),('PSA',119),('PRO',10),('ISA',53),('MAL',3),('ACT',27),('REV',22)):
        g.evaluate("([c])=>{const s=document.getElementById('bookSelect');s.value=c;s.dispatchEvent(new Event('change',{bubbles:true}))}",[code]); g.wait_for_timeout(1200)
        g.evaluate("([h])=>{const s=document.getElementById('chapterSelect');s.value=h;s.dispatchEvent(new Event('change',{bubbles:true}))}",[str(ch)]); g.wait_for_timeout(1500)
        g.evaluate("document.getElementById('playBtn').click()"); g.wait_for_timeout(1500)
        for _ in range(6): g.evaluate("document.getElementById('skipFwdBtn').click()"); g.wait_for_timeout(120)
        g.wait_for_timeout(1300); T=[v['start'] for v in json.load(open(f'/home/claude/thai-bible/data/books/{code}.json'))['chapters'][str(ch)]['verses']]; ct=g.locator('#curTime').text_content(); s=int(ct.split(':')[0])*60+int(ct.split(':')[1]); act=g.evaluate("(document.querySelector('.verse.active .vnum')||{}).textContent")
        print(code,ch,'time',ct,'/',g.locator('#durTime').text_content(),'verse',act,'expected',max(i+1 for i,x in enumerate(T) if x<=s+.6)); g.evaluate("document.getElementById('playBtn').click()")
    print('errors',e[:6]); g.screenshot(path='/tmp/shots/t5.png')
