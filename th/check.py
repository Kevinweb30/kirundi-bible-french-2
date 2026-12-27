# Does the sound say exactly what is written? Same-sounding spellings pass; added or missing words do not.
import re,difflib
TONE='\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e'
SAME=str.maketrans({'ณ':'น','ศ':'ส','ษ':'ส','ซ':'ส','ฎ':'ด','ฏ':'ต','ฑ':'ท','ธ':'ท','ฒ':'ท','ภ':'พ','ผ':'พ','ฝ':'ฟ','ฆ':'ค','ข':'ค','ญ':'ย','ฬ':'ล','ฮ':'ห','ใ':'ไ'})
def norm(s):
    s=re.sub(r"[A-Za-z][A-Za-z' .-]*|\d[\d,.]*",'?',s); return re.sub(r'[^\u0e01-\u0e4c?]','',s).translate({ord(c):None for c in TONE}).translate(SAME)
def compare(text,heard,seconds):
    a,b=norm(text),norm(heard); bad=[]; diff=0
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        x,y=a[i:j],b[k:l]; wild='?' in a[max(0,i-1):j+1]+b[max(0,k-1):l+1]
        if wild and len(x)<30 and len(y)<30: continue
        diff+=max(len(x),len(y))
        if len(y)-len(x)>=5: bad.append('added '+y)
        if len(x)-len(y)>=5: bad.append('missing '+x)
    n=max(1,len(a)); rate=seconds/max(1,len(re.sub(r'\s','',text)))
    if n>25 and not .05<rate<.104: bad.append(f'length {rate:.3f}')
    if n<=25 and rate>.2: bad.append(f'length {rate:.3f}')
    if diff/n>.2 and n>12: bad.append(f'unclear {diff/n:.2f}')
    return bad,diff/n
