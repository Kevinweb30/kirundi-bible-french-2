# Does the sound say exactly what is written? Same-sounding spellings pass; added or missing words and wrong numbers do not.
import re,difflib
TONE='\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e'
SAME=str.maketrans({'ณ':'น','ศ':'ส','ษ':'ส','ซ':'ส','ฎ':'ด','ฏ':'ต','ฑ':'ท','ธ':'ท','ฒ':'ท','ภ':'พ','ผ':'พ','ฝ':'ฟ','ฆ':'ค','ข':'ค','ญ':'ย','ฬ':'ล','ฮ':'ห','ใ':'ไ'})
D=['ศูนย์','หนึ่ง','สอง','สาม','สี่','ห้า','หก','เจ็ด','แปด','เก้า']; U=['','สิบ','ร้อย','พัน','หมื่น','แสน']
def words(n):                     # 905 -> เก้าร้อยห้า
    if n==0: return D[0]
    if n>=10**6: return words(n//10**6)+'ล้าน'+(words(n%10**6) if n%10**6 else '')
    s=str(n);o=''
    for i,c in enumerate(s):
        k=len(s)-1-i;c=int(c)
        if not c: continue
        if k==1: o+=('' if c==1 else 'ยี่' if c==2 else D[c])+'สิบ'
        elif k==0: o+='เอ็ด' if c==1 and len(s)>1 else D[c]
        else: o+=D[c]+U[k]
    return o
NUM=re.compile(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?')
def value(m):
    a,_,b=m.group().replace(',','').partition('.'); return words(int(a))+('จุด'+''.join(D[int(x)] for x in b) if b else '')
def spoken(s): return NUM.sub(value,s)            # what the voice reads
def norm(s):
    s=re.sub(r"[A-Za-z][A-Za-z' .-]*",'?',spoken(s)); return re.sub(r'[^\u0e01-\u0e4c?]','',s).translate({ord(c):None for c in TONE}).translate(SAME)
def numbers_ok(text,heard):
    h=norm(heard); at=0; miss=[]
    for m in NUM.finditer(text):
        p=norm(value(m)); i=h.find(p,at)
        if i<0: miss.append(m.group())
        else: at=i+len(p)
    return miss
def compare(text,heard,seconds):
    a,b=norm(text),norm(heard); bad=[]; diff=0
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        x,y=a[i:j],b[k:l]; wild='?' in a[max(0,i-1):j+1]+b[max(0,k-1):l+1]
        if wild and len(x)<30 and len(y)<30: continue
        diff+=max(len(x),len(y))
        if len(y)-len(x)>=5: bad.append('added '+y)
        if len(x)-len(y)>=5: bad.append('missing '+x)
    s=spoken(text); n=max(1,len(a)); L=max(1,len(re.sub(r'\s','',s))); rate=seconds/L; slow=(seconds-.22*len(re.findall(r'\s',s.strip())))/L
    if n>25 and (rate<.05 or slow>.104): bad.append(f'length {rate:.3f}')
    if n<=25 and slow>.2: bad.append(f'length {rate:.3f}')
    if diff/n>.2 and n>12: bad.append(f'unclear {diff/n:.2f}')
    if (q:=numbers_ok(text,heard)): bad.append('number '+' '.join(q))
    return bad,diff/n
