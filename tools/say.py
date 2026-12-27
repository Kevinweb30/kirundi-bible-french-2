import re,json,os
TEXT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'text')
from functools import lru_cache
from kokoro_onnx.tokenizer import Tokenizer
t=Tokenizer(); P=lambda w:t.phonemize(w,'fr-fr')
# hand-made respellings for the voice only; the text on screen never changes
W={'fils':'fiss','beau-fils':'beau-fiss','petit-fils':'petit-fiss','petits-fils':'petits-fiss','Job':'Jobe','Phinées':'Phinéesse','Lot':'Lotte','Aser':'Azère','Élihu':'Éli hu','Ésaïe':'Éza-ille','Achab':'Akab','Achaz':'Akaz','Ézéchias':'Ézékiasse','Ézéchiel':'Ézékielle','Melchisédec':'Melkisédek','Zacharie':'Zakarie','Éphratien':'Éphratyin','Éphratiens':'Éphratyin','sourcils':'sourci','vécut':'vécu','dos':'dau','Esther':'Estère','Ruth':'Rute','Seth':'Sète','Goliath':'Goliate','Nathan':'Natan','Josias':'Josiasse','Barthélemy':'Bartélemi'}
import glob,collections
_L=set();_ALL=collections.Counter()
for _f in glob.glob(''+TEXT+'/*.json'):
    for _c in json.load(open(_f))['chapters'].values():
        for _x in _c['v']: _ALL.update(re.findall(r"[A-Za-zÀ-ÿœŒæ]+(?:-[A-Za-zÀ-ÿœŒ]+)*",_x or ''))
_L={w for w in _ALL if w[0].islower()}
W.update({'Ésaïe':'Ésahi','Isaïe':'Isahi','Ézéchias':'Ézékiasse','Zachée':'Zakée','Énoch':'Énok','Achazia':'Akazia','Achaïe':'Akahi','Achaïque':'Akahique','Jéchonias':'Jékoniasse','Stachys':'Stakisse','Archélaüs':'Arkélahusse','Barachie':'Barakie','Nachor':'Nakor','Rachab':'Raabe','Lamech':'Lamek','Malchus':'Malkusse','Moloch':'Molok','Issachar':'Issakar','Trachonite':'Trakonite','Seruch':'Séruk','Melchi':'Melki','Cenchrée':'Cenkrée','Jéricho':'Jériko','Achim':'Akime','Damas':'Damasse','Beth':'Bette','Thimna':'Timmna','luths':'lutes','baths':'bates'})
_KEEP={'Denys','Nicolas','Jésus','Jésus-Christ','Judas','Thomas','Galates','Paris'}
@lru_cache(None)
def fw(w):
    if w in W: return W[w]
    if w and w[0].isupper() and w.lower() in W and w.lower()!=w: return W[w.lower()].capitalize()
    if '-' not in w and w[0].isupper() and w.lower() not in _L and w not in _KEEP and re.search('(as|ès|os|is|us|üs)$',w) and not re.search('(ois|ais|ous)$',w):
        x=fw(w[:-1]+'z')[:-1].rstrip('z') if False else w
        x=re.sub('Th','T',re.sub('th','t',x)).replace('kh','k').replace('sh','ch').replace('Sh','Ch').replace('ès','esse') if w.endswith('ès') else re.sub('Th','T',re.sub('th','t',x)).replace('kh','k').replace('sh','ch').replace('Sh','Ch')+'se'
        if '(' not in P(x): return x
    if '-' not in w and re.search('th$',w): 
        x=re.sub('[eéè]th$','ette',w); x=re.sub('th$','te',x); x=x.replace('Th','T').replace('th','t').replace('Kh','K').replace('kh','k').replace('Sh','Ch').replace('sh','ch')
        if '(' not in P(x): return x
    if '-' not in w and re.search('sh$',w):
        x=re.sub('sh$','che',w).replace('Th','T').replace('th','t').replace('Kh','K').replace('kh','k').replace('Sh','Ch').replace('sh','ch')
        if '(' not in P(x): return x
    if '-' in w and any(p in ('Beth','Bath','Kiriath','Gath','Ish','Shémesh') or '(' in P(p) for p in w.split('-')): return '-'.join(fw(p) for p in w.split('-'))
    if '(' not in P(w): return w
    parts=w.split('-')
    if len(parts)>1: return '-'.join(fw(p) for p in parts)
    s=w
    for a,b in (('Th','T'),('th','t'),('Ph','F'),('ph','f'),('Sh','Ch'),('sh','ch'),('Kh','K'),('kh','k'),('Heth','Hète')): s=s.replace(a,b)
    c=[s]
    if re.search('[bcdfgklmnprstvz]$',s): c+=[s+'e',s[:-1]+s[-1]*2+'e']
    c+=[re.sub('oa','oha',s),re.sub('oa','oha',s)+'e',s.replace('e','é'),s.replace('e','é')+'e',re.sub('oa','oa ',s),re.sub('([aeiouéï])([aeiouéï])',r'\1h\2',s),re.sub('([aeiouéï])([aeiouéï])',r'\1h\2',s)+'e',s.lower(),s.lower()+'e']
    for x in c:
        if '(' not in P(x): return x
    return s
R=re.compile(r"[A-Za-zÀ-ÿœŒæ]+(?:-[A-Za-zÀ-ÿœŒ]+)*")
def clean(x):
    x=re.sub('(?<=\\d)[\u202f\u00a0 ](?=\\d{3}(?!\\d))','',x)
    return re.sub(r'\s+',' ',re.sub(r'[\[\]]','',x).replace('\u202f',' ').replace('\u00a0',' ')).strip()
def say(x): return R.sub(lambda m:fw(m.group()),clean(x))
