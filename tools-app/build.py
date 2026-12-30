import json,re,sys,subprocess
sys.path.insert(0,'/home/claude/thai-tools'); from th_i18n import T,EN
s=open('/home/claude/kirundi-bible/index.html',encoding='utf8').read(); en=json.load(open('/home/claude/thai-tools/en.json'))
def r(a,b,n=1):
    global s; c=s.count(a); assert c==n if n else c>0,(c,a[:90]); s=s.replace(a,b)
q=lambda v: v[2:] if v.startswith('ƒ ') else json.dumps(v,ensure_ascii=False)
drop={'text.toFr','tts.listen.fr','tts.novoice.fr'}; keys=[k for k in en if k not in drop]
miss=[k for k in keys if k not in T]; assert not miss and not set(T)-set(keys),(miss,set(T)-set(keys))
tab='  var I18N = {\n'+',\n'.join(f"    '{k}': {{ th: {q(T[k])}, en: {q(EN.get(k,en[k]))} }}" for k in keys)+'\n  };'
a=s.index('  var I18N = {'); b=s.index('\n  };',a)+5; s=s[:a]+tab+s[b:]
# languages
r("var LANGS = ['rn', 'en', 'fr'];","var LANGS = ['th', 'en'];")
r("{ rn: 'Ikirundi', en: 'English', fr: 'Français' }","{ th: 'ภาษาไทย', en: 'English' }"); r("{ rn: '🇧🇮', en: '🇬🇧', fr: '🇫🇷' }","{ th: '🇹🇭', en: '🇬🇧' }"); r("{ rn: 'RN', en: 'EN', fr: 'FR' }","{ th: 'TH', en: 'EN' }")
r("{ rn: true, en: true, fr: true }","{ th: true, en: true }"); r("(s === 'rn' || s === 'en' || s === 'fr')","(s === 'th' || s === 'en')"); r("['auto', 'rn', 'en', 'fr']","['auto', 'th', 'en']"); r(" && pref !== 'rn' && pref !== 'en' && pref !== 'fr'"," && pref !== 'th' && pref !== 'en'")
r("    if (l.indexOf('fr') === 0) return 'fr';\n",""); r("{ fr: 'text.toFr', en: 'text.toEn' }","{ en: 'text.toEn' }"); r(": e.rn) : undefined",": e.th) : undefined"); r("v[tl] || v.rn","v[tl] || v.th")
s=re.sub(r"    fr: \{ GEN: 'Genèse'.*\n","",s); s=s.replace("'rn'","'th'")
r("<h1>Bibiliya</h1>",'<h1 data-i18n="app.short">พระคัมภีร์</h1>')
s=s.replace('    \'a.menu\':',"    'app.name': { th: \"พระคัมภีร์ไบเบิล\", en: \"Thai Holy Bible\" },\n    'app.short': { th: \"พระคัมภีร์\", en: \"Bible\" },\n    'a.menu':",1)
r('<title>Bibiliya Yera</title>','<title>พระคัมภีร์ไบเบิล</title>\n<link rel="icon" href="images/icon-192.png">\n<link rel="apple-touch-icon" href="images/icon-192.png">\n<link rel="manifest" href="manifest.webmanifest">')
r('<h2 class="home-title">Bibiliya Yera</h2>','<h2 class="home-title" data-i18n="app.name">พระคัมภีร์ไบเบิล</h2>'); r('<div class="drawer-head"><h2>Bibiliya Yera</h2></div>','<div class="drawer-head"><h2 data-i18n="app.name">พระคัมภีร์ไบเบิล</h2></div>')
r('<img src="images/bible-cover.jpg" alt="Bibiliya Yera"','<img src="images/bible-cover.webp" alt="พระคัมภีร์ไบเบิล"')
r("' (Bibiliya Yera)\\n'","' (' + tx('app.name') + ')\\n'"); r("ctx.fillText('BIBILIYA YERA'","ctx.fillText(tx('app.name')"); s=s.replace("title: 'Bibiliya Yera'","title: tx('app.name')"); r("name: 'Bibiliya Yera'","name: 'Thai Holy Bible'"); r("'/Bibiliya Yera'","'/Thai Holy Bible'"); r("artist: 'Bibiliya Yera'","artist: tx('app.name')"); r("encodeURIComponent('Bibiliya Yera')","encodeURIComponent('Thai Holy Bible')"); r("'Bibiliya Yera 25 – message from the app","'THAI BIBLE – message from the app")
# static words written in the page: Thai from the table
def fix(m):
    k=m.group(2); return m.group(1)+T[k]+m.group(3) if k in T and not T[k].startswith('ƒ') else m.group(0)
s=re.sub(r'(data-i18n="([\w.]+)">)[^<]*(<)',lambda m:fix(m),s)
s=re.sub(r'aria-label="[^"]*"( data-i18n-aria="([\w.]+)")',lambda m:f'aria-label="{T[m.group(2)]}"{m.group(1)}',s)
s=re.sub(r'(data-i18n="home.tagline">)[^<]*',lambda m:m[1]+'อ่านและฟังพระวจนะของพระเจ้าในภาษาของคุณเอง เขียนและแสดงเป็นภาษาไทย',s)
r('title="Kuraho"','title="เอาออก"'); r('<strong id="hsCount">0</strong><span id="hsLabel">imisi ikurikirana</span><small id="hsSub">Soma uno musi kugira utangure</small>','<strong id="hsCount">0</strong><span id="hsLabel">วันติดต่อกัน</span><small id="hsSub">เริ่มอ่านวันนี้</small>')
r('<h3 id="hpcTitle">Gahunda yo gusoma</h3>','<h3 id="hpcTitle">แผนการอ่าน</h3>'); r('<p id="hpcSub">Soma Bibiliya buke buke buri musi</p>','<p id="hpcSub">อ่านพระคัมภีร์วันละเล็กละน้อย</p>'); r('<span id="hvcPlayLabel">Umviriza</span>','<span id="hvcPlayLabel">ฟัง</span>'); r('(Ikirundi)','(ภาษาไทย)'); r('Nta majwi ahari kuri iki gice (audio not added yet)','บทนี้ยังไม่มีเสียงอ่าน')
# audio
a=s.index("  // French text plays a computer voice"); b=s.index("  // The language of the recording"); s=s[:a]+"""  // Where the Thai recording is kept. 'audio/' = next to this page.
  var TH_AUDIO_BASE = 'audio/';
  function timingUrl(tl, code){ return 'data/' + tl + '-timing/' + code + '.json'; }
  var AUDIO_BASES = { en: EN_AUDIO_BASE };
"""+s[b:]
r("var base = 'audio/';","var base = TH_AUDIO_BASE;"); r(" + (al === 'fr' ? FR_AUDIO_VERSION : '')","")
s=re.sub(r"\n[^\n]*reqs\.forEach\(function\(q\)\{ if \(/kirundi-bible-french-[^\n]*","",s)
# own storage, so it never mixes with the Kirundi app on the same address
r("localStorage.getItem(key)","localStorage.getItem('thb.' + key)"); r("localStorage.setItem(key, val)","localStorage.setItem('thb.' + key, val)"); r("localStorage.removeItem('plan')","localStorage.removeItem('thb.plan')"); r("'kirundi-bible-v1'","'thai-bible-v1'")
# testimonies wait for their own Thai list and moderator
r('<button id="tabTesti">','<button id="tabTesti" hidden>'); r("  function tsSync(){\n","  var TESTI_ON = false;      // off until the Thai app has its own testimonies and a Thai-speaking moderator\n  function tsSync(){\n    if (!TESTI_ON) return Promise.resolve();\n"); r("  function modCheck(){\n","  function modCheck(){\n    if (!TESTI_ON) return Promise.resolve();\n")
s=re.sub(r"var TS_URL = '[^']*', TS_KEY = '[^']*';","var TS_URL = '', TS_KEY = '';",s)
r("""        '<button class="ts-report" id="modOpen" style="display:block;margin-top:14px">Moderator sign in</button>' +\n""",""); s=re.sub(r"\n    if \(view === 'about'\) document\.getElementById\('modOpen'\)[^\n]*","",s)
# credits
a=s.index("'<h2>Bibiliya Yera</h2>'"); s=s[:a]+"'<h2>' + th('app.name') + '</h2>'"+s[a+len("'<h2>Bibiliya Yera</h2>'"):]
a=s.index("          'Bible text: <strong>Biblica® Open Kirundi"); b=s.index("        '</div>' +",a)
s=s[:a]+"""          '<strong>Biblica® Open Thai Common Version 2025</strong><br>' + BIBLICA_NOTICE +
          '<br><br>' +
          'English Bible text: <strong>Berean Standard Bible</strong> (BSB), public domain. <a href="https://berean.bible" target="_blank" rel="noopener">berean.bible</a><br>' +
          'English audio: Berean Standard Bible, read by Barry Hays.' +
          '<br><br>' +
          'Thai audio: read by a computer voice made with <a href="https://github.com/OpenBMB/VoxCPM" target="_blank" rel="noopener">VoxCPM2</a> (Apache 2.0). The recording is shared under CC BY-SA 4.0, like the text.' +
          '<br><br>' +
          'This app is independent. It is not published or endorsed by Biblica, Inc.' +
"""+s[b:]
r("var TH_AUDIO_BASE = 'audio/';","var TH_AUDIO_BASE = 'https://kevinweb30.github.io/thai-bible-audio-';"); r("  // Where the Thai recording is kept. 'audio/' = next to this page.","  // The Thai recording: also two sites, Genesis-Psalms and Proverbs-Revelation.")
r("var AUDIO_BASES = { en: EN_AUDIO_BASE };","var AUDIO_BASES = { en: EN_AUDIO_BASE };"); r("    var base = TH_AUDIO_BASE;\n",""); r("    if (al !== 'th') base = AUDIO_BASES[al] + (","    var base = (al === 'th' ? TH_AUDIO_BASE : AUDIO_BASES[al]) + (")
# fonts kept inside the app
a=s.index("      var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis"); b=s.index("      document.head.appendChild(l);\n",a)+len("      document.head.appendChild(l);\n"); s=s[:a]+s[b:]
ff=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url(fonts/{f}-{sub}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}\n" for n,f in(('Noto Serif Thai','noto-serif-thai'),('Noto Sans Thai','noto-sans-thai')) for w in(400,500,600,700) for sub,u in(('thai','U+0E01-0E5B,U+200C-200D,U+25CC'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF')))
r("<style>\n","<style>\n"+ff,1)
r("'Literata', Georgia, 'Times New Roman', serif","'Noto Serif Thai', 'Thonburi', Georgia, serif"); r("'Work Sans', system-ui, -apple-system, sans-serif","'Noto Sans Thai', 'Thonburi', system-ui, -apple-system, sans-serif")
s=s.replace("px Literata, Georgia, serif'","px \"Noto Serif Thai\", Thonburi, Georgia, serif'").replace('px "Work Sans", sans-serif\'','px "Noto Sans Thai", Thonburi, sans-serif\'')
s=s.replace("lineHeight = fontSize * 1.32;","lineHeight = fontSize * (THAI_RE.test(text) ? 1.6 : 1.32);")
r("""    var words = text.split(' ');
""","""    if (THAI_RE.test(text)) return wrapThai(ctx, text, maxWidth);
    var words = text.split(' ');
"""); r("  function wrapCanvasText(","""  // Thai is written without spaces between words, so the browser's own word finder says where a line may end.
  var THAI_RE = /[\\u0e01-\\u0e5b]/;
  function thaiPieces(text){
    try {
      var out = [];
      Array.from(new Intl.Segmenter('th', { granularity: 'word' }).segment(text.replace(/พระยาห์เวห์/g, '\\ue000'))).forEach(function(g){
        g = { segment: g.segment.replace(/\\ue000/g, 'พระยาห์เวห์') };
        if (out.length && /^[\\s”’!?,.ๆฯ)]+$/.test(g.segment)) out[out.length - 1] += g.segment;
        else if (out.length && /[“‘(]$/.test(out[out.length - 1])) out[out.length - 1] += g.segment;
        else out.push(g.segment);
      });
      return out;
    } catch(e){ return text.split(/( )/).filter(Boolean); }
  }
  function wrapThai(ctx, text, maxWidth){
    var lines = [], cur = '';
    thaiPieces(text).forEach(function(w){
      if (cur && ctx.measureText((cur + w).trim()).width > maxWidth){ lines.push(cur.trim()); cur = w; } else cur += w;
    });
    if (cur.trim()) lines.push(cur.trim());
    return lines;
  }
  function wrapCanvasText(""")
s=s.replace("</style>","""
/* ---------- Thai ---------- */
/* Thai has marks above and below the letters: more room between lines, no spread letters, no slanted type. */
:lang(th) *{letter-spacing:0 !important;font-style:normal !important;text-transform:none !important}
:lang(th) .verses{line-height:2.05}
:lang(th) .hvc-text{line-height:1.85}
:lang(th) .db-verse,:lang(th) .sr-text,:lang(th) .mark-text,:lang(th) .appr-preview .verses{line-height:1.85}
:lang(th) .home-title{line-height:1.45}
.home-tagline{text-wrap:balance}
.verse.fn{color:var(--ink-dim);font-size:.86em}
.tabbar button[hidden]{display:none}
body.screen-home .tabbar{grid-template-columns:repeat(3,1fr)}
.home-verse-card::before{content:"";position:absolute;inset:0;border-radius:inherit;background:linear-gradient(rgba(8,10,16,.5),rgba(8,10,16,.32) 45%,rgba(8,10,16,.55));pointer-events:none}
.hvc-content{position:relative;z-index:1}
.hvc-label,.hvc-ref,.hvc-text{text-shadow:0 1px 3px rgba(0,0,0,.65)}
.sheet .secondary[href^="mailto:"]{color:var(--accent)}
</style>""",1)
r("        if (mark && mark.highlight) cls += ' hl-' + mark.highlight;","        if (v.fn) cls += ' fn';\n        if (mark && mark.highlight) cls += ' hl-' + mark.highlight;")
s=s.replace("  var SUPPORT_EMAIL = ","  // Biblica's notice, as asked for by the licence of the text.\n  var BIBLICA_NOTICE = __NOTICE__;\n  var SUPPORT_EMAIL = ",1)
s=re.sub(r"\s*\+?\s*Kirundi verse times"," Thai verse times",s)
for x,y in (("Kirundi / English / French","Thai / English"),("Burundi, United Kingdom, France","Thailand, United Kingdom"),("Kirundi","Thai"),("RN / EN / FR","TH / EN")): s=s.replace(x,y)
s=s.replace("b.rn","b.base").replace("mergeBookText(rn, tr)","mergeBookText(base, tr)").replace("for (k in rn) if (k !== 'chapters') out[k] = rn[k]","for (k in base) if (k !== 'chapters') out[k] = base[k]").replace("Object.keys(rn.chapters)","Object.keys(base.chapters)").replace("var rc = rn.chapters[c]","var rc = base.chapters[c]").replace("bookName(code, rn){","bookName(code, own){").replace("(m && m[code]) || rn;","(m && m[code]) || own;")
open('/home/claude/thai-bible/index.html','w',encoding='utf8').write(s)
left=[(i+1,l.strip()[:150]) for i,l in enumerate(s.split('\n')) if re.search(r"[Bb]ibiliya|[Bb]urundi|kirundi|\brn\b|\bfr\b|Imana|ijambo",l)]
print(len(left)); [print(x) for x in left]
s=open('/home/claude/thai-bible/index.html',encoding='utf8').read()
N=("'<br>พระคริสตธรรมคัมภีร์ ฉบับไทยสามัญแบบเปิด™<br>สงวนลิขสิทธิ์ © 2025 โดย Biblica, Inc. · Copyright © 2025 by Biblica, Inc.<br>' +\n"
"    '“Biblica” is a trademark registered in the United States Patent and Trademark Office by Biblica, Inc. Used with permission.<br>' +\n"
"    'Licensed under <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\" target=\"_blank\" rel=\"noopener\">CC BY-SA 4.0</a>. The original work by Biblica, Inc. is available for free at <a href=\"https://www.biblica.com\" target=\"_blank\" rel=\"noopener\">biblica.com</a> and <a href=\"https://open.bible\" target=\"_blank\" rel=\"noopener\">open.bible</a>. The words of the Bible text are unchanged.'")
s=s.replace('__NOTICE__',N); s=s.replace("an album called \"Bibiliya Yera\"","an album").replace('ijambo-ryuno-musi','thai-bible-verse').replace('ijambo-ryuyu-musi','thai-bible-verse').replace("'th', 'en' or 'fr'","'th' or 'en'")
a=s.index("            '<p class=\"book-title\">YOHANA</p>' +"); b=s.index("          '</div>' +",a)
s=s[:a]+"""            '<p class="book-title">' + esc(bookName('JHN', 'ยอห์น')) + '</p>' +
            '<p class="chapter-num">3</p>' +
            '<p class="verses"><span class="vnum">16</span>' + (textLang() === 'en' ? PREVIEW_EN : PREVIEW_TH) + '</p>' +
"""+s[b:]
import json
J='/home/claude/thai-bible/data/'
s=s.replace("  function buildSheetHtml(","  var PREVIEW_TH = "+json.dumps(json.load(open(J+'books/JHN.json'))['chapters']['3']['verses'][15]['text'],ensure_ascii=False)+",\n      PREVIEW_EN = "+json.dumps(json.load(open(J+'en/books/JHN.json'))['chapters']['3']['v'][15],ensure_ascii=False)+";\n  function buildSheetHtml(",1)
s=s.replace("cacheOfflineAsset('images/bible-cover.jpg')","cacheOfflineAsset('images/bible-cover.webp')").replace("border-radius:16px;\n  object-fit:contain;display:block;\n  box-shadow:0 10px 22px rgba(0,0,0,.28);","\n  object-fit:contain;display:block;margin:0 auto;")
open('/home/claude/thai-bible/index.html','w',encoding='utf8').write(s)
p='/home/claude/thai-bible/index.html'; s=open(p,encoding='utf8').read()
assert s.count("esc(v.text) + ' ';")==1
s=s.replace("esc(v.text) + ' ';","esc(v.text).replace(/พระยาห์เวห์/g, '<span class=\"nb\">พระยาห์เวห์</span>') + ' ';").replace(".home-tagline{text-wrap",".nb{white-space:nowrap}\n.home-tagline{text-wrap",1)
BG=['images/thai/1-rice-terraces.webp', 'images/thai/2-andaman-islands.webp', 'images/thai/3-sea-of-mist.webp', 'images/thai/4-golden-shower.webp', 'images/thai/5-waterfall.webp', 'images/thai/6-mekong-sunset.webp', 'images/thai/7-pink-blossoms.webp', 'images/thai/8-palm-beach.webp', 'images/thai/9-cross-hill.webp']
s=re.sub(r"var DAILY_BG = \[[\s\S]*?\];",lambda m:'var DAILY_BG = [\n    '+',\n    '.join("'"+x+"'" for x in BG)+'\n  ];',s,count=1)
if not s.lstrip().lower().startswith('<!doctype'): s='<!DOCTYPE html>\n<html lang="th">\n'+s
s=s.replace('<title>พระคัมภีร์ไบเบิล</title>','<title>พระคัมภีร์ไบเบิล</title>\n<meta name="claude:search" content="A Thai Bible reading app, พระคัมภีร์ไบเบิล, laid out for a phone. A person reads the whole Bible in Thai or English, listens to chapters while each verse lights up, searches, saves verses, follows a reading plan and makes verse pictures. Calm cream or dark pages, a black Bible with an olive branch on top.">',1)
s=s.replace("body.screen-home .tabbar{grid-template-columns:repeat(3,1fr)}","body.screen-home .tabbar{grid-template-columns:repeat(3,minmax(0,1fr))}")
open(p,'w',encoding='utf8').write(s)
