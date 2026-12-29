import xml.etree.ElementTree as ET,json,glob,os,re,collections
R='/home/claude/thai/'; S=os.path.dirname(glob.glob(R+'src/**/USX_1/JHN.usx',recursive=True)[0]); K='/home/claude/kirundi-bible/data/'; I=json.load(open(K+'index.json')); D='data/'
os.makedirs(D+'books',exist_ok=True); os.makedirs(D+'en/books',exist_ok=True); os.makedirs(D+'en-timing',exist_ok=True)
cl=lambda t:re.sub(r'\s+',' ',t.replace('\u200b','')).strip()
search=[];sty=collections.Counter();notes={};idx={'book_order':I['book_order'],'books':[]};diff=[];timed=0
for b in I['books']:
    code=b['code']; P=json.load(open(f'{R}data/books/{code}.json')); r=ET.parse(f'{S}/{code}.usx').getroot()
    c=None; heads=collections.defaultdict(list); pend=[]; nt={}; cur=None
    for e in r.iter():
        if e.tag=='chapter' and e.get('number'): c=e.get('number'); cur=None
        elif e.tag=='verse' and e.get('number'):
            cur=e.get('number')
            for t,s in pend: heads[c].append({'before_verse':int(cur),'text':t,**({'sub':True} if s in('d','sp','s2') else {})})
            pend=[]
        elif e.tag=='para' and e.get('style') in('s1','s2','ms','ms1','d','sp','s'):
            t=''.join((e.text or '') if x is e else ((''.join(x.itertext()) if x.tag!='note' else '')+(x.tail or '')) for x in [e]+list(e)); t=cl(t); sty[e.get('style')]+=1
            if e.get('style')=='sp': pend=[p for p in pend if p[1]!='sp']
            if t and not e.findall('.//verse'): pend.append((t,e.get('style')))
        elif e.tag=='note' and cur and (c,cur) not in nt: nt[c,cur]=cl(''.join(x for q in e if q.get('style') not in ('fr','fv') for x in q.itertext()))
    B={'title':P['title'],'chapters':{}}
    for c,x in P['chapters'].items():
        T=None
        for d in ('/home/claude/thai-test/th/timing/','/home/claude/thai/mac-timing/'):
            f=f'{d}{code}_{int(c):03d}.json'
            if os.path.exists(f): T=json.load(open(f))
        if T: assert len(T)==len(x['verses']); timed+=1
        vs=[]
        for i,v in enumerate(x['verses']):
            o={'n':i+1,'text':v}
            if not v: o['text']='['+nt[c,str(i+1)]+']'; notes[f'{code} {c}:{i+1}']=o['text']; o['fn']=1
            if T: o['start']=T[i]; o['end']=T[i+1] if i+1<len(T) else None
            vs.append(o)
            if v: search.append({'c':code,'t':P['title'],'n':int(c),'v':i+1,'x':v})
        B['chapters'][c]={'verses':vs,'headings':heads[c]}
        old=[h['text'] for h in x['headings']]; new=' '.join(h['text'] for h in heads[c])
        if any(o not in new for o in old): diff.append((code,c,old,new[:80]))
    json.dump(B,open(f'{D}books/{code}.json','w'),ensure_ascii=False,separators=(',',':'))
    idx['books'].append({**{k:b[k] for k in('code','testament','chapters')},'title':P['title'],'verse_counts':{c:len(x['verses']) for c,x in P['chapters'].items()}})
json.dump(idx,open(D+'index.json','w'),ensure_ascii=False); json.dump(search,open(D+'search-index.json','w'),ensure_ascii=False,separators=(',',':'))
V=lambda c,h,v:P2[c]['chapters'][str(h)]['verses'][v-1]['text']; P2={c:json.load(open(f'{D}books/{c}.json')) for c in I['book_order']}
dv=json.load(open(K+'daily-verses.json')); json.dump([{'code':x['code'],'ch':x['ch'],'vn':x['vn'],'title':P2[x['code']]['title'],'text':V(x['code'],x['ch'],x['vn'])} for x in dv],open(D+'daily-verses.json','w'),ensure_ascii=False)
en=json.load(open(K+'encourage.json')); json.dump([{'code':x['code'],'ch':x['ch'],'vn':x['vn'],'ve':x['ve'],'th':' '.join(V(x['code'],x['ch'],i) for i in range(x['vn'],x['ve']+1)),'en':x['en']} for x in en],open(D+'encourage.json','w'),ensure_ascii=False)
print(sty,'timed',timed,'heading diffs',len(diff),diff[:3]); print(len(notes),notes); print(P2['PSA']['chapters']['3']['headings'],P2['SNG']['chapters']['1']['headings'][:3])
