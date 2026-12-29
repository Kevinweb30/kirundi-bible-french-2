import json,glob,re,os,base64,shutil
S='/home/claude/thai-bible/'; O='/home/claude/thai-preview/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'images/daily'); os.makedirs(O+'audio'); os.makedirs(O+'packs')
rd=lambda f:json.load(open(f,encoding='utf8'))
P={'th':{},'en':{}}
for f in glob.glob(S+'data/**/*.json',recursive=True):
    k=f[len(S):]
    if 'search-index' in k: shutil.copy(f,O+('packs/search-en.json' if '/en/' in k else 'packs/search-th.json')); continue
    P['en' if k.startswith(('data/en/','data/en-timing')) else 'th'][k]=rd(f)
for k in P: json.dump(P[k],open(f'{O}packs/{k}.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
s=open(S+'index.html',encoding='utf8').read()
s=re.sub(r'url\((fonts/[^)]+)\)',lambda m:'url(data:font/woff2;base64,'+base64.b64encode(open(S+m[1],'rb').read()).decode()+')',s)
s=s.replace('<link rel="manifest" href="manifest.webmanifest">\n','')
shim="""<script>
// Preview only: the Bible files are packed into a few bigger files.
(function(){
  var real = window.fetch.bind(window), packs = {};
  function pack(n){ return packs[n] || (packs[n] = real('packs/' + n + '.json').then(function(r){ if (!r.ok) throw new Error('pack'); return r.json(); }).catch(function(e){ packs[n] = null; throw e; })); }
  window.fetch = function(u, o){
    var k = String(u && u.url || u).split('?')[0].replace(/^.*?(data\\/)/, '$1');
    if (k.indexOf('data/') !== 0) return real(u, o);
    if (/search-index\\.json$/.test(k)) return real('packs/search-' + (/^data\\/en\\//.test(k) ? 'en' : 'th') + '.json');
    return pack(/^data\\/en[\\/-]/.test(k) ? 'en' : 'th').then(function(p){
      return p[k] ? new Response(JSON.stringify(p[k]), { status: 200, headers: { 'Content-Type': 'application/json' } }) : new Response('', { status: 404 });
    });
  };
})();
</script>
"""
i=s.rindex('<script>'); s=s[:i]+shim+s[i:]; open(O+'index.html','w',encoding='utf8').write(s)
for f in glob.glob(S+'images/*.*')+glob.glob(S+'images/daily/*'): shutil.copy(f,O+f[len(S):])
for n in [f'JHN_{c:03d}' for c in range(1,22)]+[f'PSA_{c:03d}' for c in (1,23,91,121,139)]: shutil.copy(f'{S}audio/{n}.mp3',O+'audio/')
