import sys,os,json,re,numpy as np,soundfile as sf,torch,torchaudio
sys.path.insert(0,'th'); from check import compare,spoken
torch.set_num_threads(4)
import voxcpm.model.voxcpm2 as vm; vm.pick_runtime_dtype=lambda device,d:'bfloat16'
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
L=json.load(open('th/fix.json')); i=int(sys.argv[1]); os.makedirs('fx',exist_ok=True)
REF=json.load(open('text.json'))['JHN3'][1]; m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; w=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
dig=[t for t in range(50257) if re.search(r'[0-9A-Za-z%]',w.hf_tokenizer.decode([t]))]
for k,t in L[i::4]:
    best=None
    for n in range(4):
        torch.manual_seed(700001+n*131+i); a=np.asarray(m.generate(text=spoken(t),reference_wav_path='john3/ref.wav',prompt_wav_path='john3/ref.wav',prompt_text=REF,cfg_value=2.0,inference_timesteps=10,max_len=max(60,4*len(t)),retry_badcase=False),dtype=np.float32); l=np.where(abs(a)>.01)[0]
        if not len(l): continue
        a=a[max(0,l[0]-sr//20):l[-1]+sr//8]; h=''.join(q.text for q in w.transcribe(torchaudio.functional.resample(torch.tensor(a),sr,16000).numpy(),language='th',beam_size=5,condition_on_previous_text=False,suppress_tokens=[-1]+dig)[0]); bad,e=compare(t,h,len(a)/sr); s=(len(bad),e); print(k,n,bad,round(e,3),h,flush=True)
        if best is None or s<best[0]: best=(s,a,h,bad)
        if n>=1 and not best[3]: break
    sf.write(f'fx/{k}.flac',best[1],sr); json.dump({'text':t,'heard':best[2],'bad':best[3]},open(f'fx/{k}.json','w'),ensure_ascii=False)
