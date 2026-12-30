import soundfile as sf,json,sys,re; sys.path.insert(0,'th')
from check import compare
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cpu',compute_type='int8'); L=json.load(open('th/listen/list.json')); i=int(sys.argv[1]); out=[]
dig=[t for t in range(50257) if re.search(r'[0-9A-Za-z%]',m.hf_tokenizer.decode([t]))]
for k,d,t in L[i::4]:
    r=[]
    for sup in ([-1]+dig,[-1]):
        h=''.join(s.text for s in m.transcribe(sf.read(f'th/listen/{k}.flac',dtype='float32')[0],language='th',beam_size=5,condition_on_previous_text=False,suppress_tokens=sup)[0]); bad,e=compare(t,h,d-.35); r.append([[b for b in bad if not b.startswith('length')],round(e,3),h])
    out.append([k,t,r]); print(k,r[0][:2],r[1][:2],flush=True)
json.dump(out,open(f'listen{i}.json','w'),ensure_ascii=False,indent=1)
