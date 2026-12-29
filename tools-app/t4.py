from playwright.sync_api import sync_playwright
from PIL import Image
import datetime
W=Image.new('RGB',(9*220,900),'#888')
with sync_playwright() as p:
    b=p.chromium.launch()
    for d in range(9):
        c=b.new_context(viewport={'width':390,'height':800},service_workers='block'); g=c.new_page(); g.add_init_script("try{localStorage.setItem('thb.lang','th')}catch(e){}"); g.clock.set_fixed_time(datetime.datetime(2027,1,3+d,9)); g.goto('http://127.0.0.1:8130/index.html'); g.wait_for_timeout(1500); f=f'/tmp/shots/q{d}.png'; g.screenshot(path=f)
        W.paste(Image.open(f).convert('RGB').crop((0,340,390,680)).resize((214,187)),(d*220+3,5))
        g.evaluate("document.getElementById('dRowDaily').click()"); g.wait_for_timeout(2500); u=g.locator('#dailyImgWrap img'); u.screenshot(path=f); i=Image.open(f).convert('RGB'); W.paste(i.resize((214,int(214*i.height/i.width))),(d*220+3,205)); c.close()
W.crop((0,0,1980,600)).save('/tmp/shots/q.png')
