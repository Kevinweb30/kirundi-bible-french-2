import sys,json,time,re,numpy as np,soundfile as sf,torch
torch.set_num_threads(4); s=int(sys.argv[1]); mode='bfloat16' if s==0 else 'float32'
import voxcpm.model.voxcpm2 as vm; vm.pick_runtime_dtype=lambda device,d: mode
from voxcpm import VoxCPM
V=json.load(open('john3/v.json')); REF=json.load(open('text.json'))['JHN3'][1]
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; import os; os.makedirs('o',exist_ok=True)
tw=ta=0;R=[]
for n in range(s,len(V),6):
    t=time.time(); torch.manual_seed(500+n); a=np.asarray(m.generate(text=V[n],reference_wav_path='john3/ref.wav',prompt_wav_path='john3/ref.wav',prompt_text=REF,cfg_value=2.0,inference_timesteps=10),dtype=np.float32)
    sf.write(f'o/{n:02d}.wav',a,sr); tw+=time.time()-t; ta+=len(a)/sr; R.append((n,a)); print(n,len(V[n]),round(len(a)/sr,1),flush=True)
print('SPEED',mode,round(tw/ta,2),open('/proc/cpuinfo').read().split('model name')[1].split('\n')[0],flush=True)
del m
from faster_whisper import WhisperModel
import torchaudio
w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8'); N=lambda x:re.sub(r'[^\u0e00-\u0e7f]','',x)
for n,a in R:
    h=''.join(q.text for q in w.transcribe(torchaudio.functional.resample(torch.tensor(a),sr,16000).numpy(),language='th',beam_size=5)[0]); p,q=N(V[n]),N(h); d=list(range(len(q)+1))
    for r,c in enumerate(p,1):
        k,d[0]=d[0],r
        for j,y in enumerate(q,1): k,d[j]=d[j],min(d[j]+1,d[j-1]+1,k+(c!=y))
    json.dump([n,d[-1],len(p),V[n],h],open(f'o/{n:02d}.json','w'),ensure_ascii=False)
