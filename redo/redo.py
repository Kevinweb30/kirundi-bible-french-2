import json,re,numpy as np,soundfile as sf,torch,torchaudio
torch.set_num_threads(4)
import voxcpm.model.voxcpm2 as vm; vm.pick_runtime_dtype=lambda device,d:'bfloat16'
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
V=json.load(open('john3/v.json')); REF=json.load(open('text.json'))['JHN3'][1]
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8'); N=lambda x:re.sub(r'[^\u0e00-\u0e7f]','',x)
def err(p,q):
    d=list(range(len(q)+1))
    for r,c in enumerate(p,1):
        k,d[0]=d[0],r
        for j,y in enumerate(q,1): k,d[j]=d[j],min(d[j]+1,d[j-1]+1,k+(c!=y))
    return d[-1]
for n in (14,23,33):
    best=None
    for t in range(3):
        torch.manual_seed(9000+100*t+n); a=np.asarray(m.generate(text=V[n],reference_wav_path='john3/ref.wav',prompt_wav_path='john3/ref.wav',prompt_text=REF,cfg_value=2.0,inference_timesteps=10),dtype=np.float32)
        h=''.join(q.text for q in w.transcribe(torchaudio.functional.resample(torch.tensor(a),sr,16000).numpy(),language='th',beam_size=5)[0]); e=err(N(V[n]),N(h)); r=len(a)/sr/len(V[n]); print(n,t,e,len(N(V[n])),round(r,3),h,flush=True)
        s=e/len(N(V[n]))+(1 if r>.1 else 0)
        if best is None or s<best[0]: best=(s,a,e,h)
        if s<.04: break
    sf.write(f'o/{n:02d}.wav',best[1],sr); json.dump([n,best[2],len(N(V[n])),V[n],best[3]],open(f'o/{n:02d}.json','w'),ensure_ascii=False)
