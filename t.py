import sys,json,time,re,numpy as np,soundfile as sf,torch
torch.set_num_threads(4)
from voxcpm import VoxCPM
i=int(sys.argv[1])
D=['A middle-aged Thai man with a deep, warm, calm voice, reading the Bible aloud slowly and clearly','A young Thai man with a gentle, clear voice, narrating an audiobook at a calm steady pace','A Thai woman with a warm, soft, mature voice, reading the Bible aloud slowly and clearly','An older Thai man with a kind, low, peaceful voice, telling a story slowly'][i]
T=json.load(open('text.json')); V=T['JHN3']+T['PSA23']
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate
def gen(seed,**k): torch.manual_seed(seed); return m.generate(**k)
t0=time.time(); ref=gen(42+i,text=f'({D}){V[1]}',cfg_value=2.0,inference_timesteps=10); sf.write('ref.wav',ref,sr); print('design',len(ref)/sr,'s audio in',time.time()-t0,flush=True)
o=[];tt=ta=0;W=[]
for n,x in enumerate(V):
    t0=time.time(); a=gen(100+n,text=x,reference_wav_path='ref.wav',prompt_wav_path='ref.wav',prompt_text=V[1],cfg_value=2.0,inference_timesteps=10); tt+=time.time()-t0; ta+=len(a)/sr; W.append(np.asarray(a,dtype=np.float32)); o+=[W[-1],np.zeros(int(sr*(.5 if n!=4 else 1.2)),np.float32)]; print(n,round(len(a)/sr,1),'s in',round(time.time()-t0),flush=True)
sf.write(f'voice{i}.wav',np.concatenate(o),sr); print('SPEED',round(tt/ta,1),'seconds of work for 1 second of sound',flush=True)
del m
from faster_whisper import WhisperModel
w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8'); N=lambda s:re.sub(r'[^\u0e00-\u0e7f]','',s); E=L=0; import torchaudio
for n,(x,a) in enumerate(zip(V,W)):
    b=torchaudio.functional.resample(torch.tensor(a),sr,16000).numpy(); h=''.join(s.text for s in w.transcribe(b,language='th',beam_size=5)[0]); p,q=N(x),N(h); d=list(range(len(q)+1))
    for r,c in enumerate(p,1):
        k,d[0]=d[0],r
        for j,y in enumerate(q,1): k,d[j]=d[j],min(d[j]+1,d[j-1]+1,k+(c!=y))
    E+=d[-1];L+=len(p); print(n,d[-1],len(p),'\n  T',x,'\n  H',h,flush=True)
print('RESULT voice',i,'letters different',round(100*E/L,1),'%',D)
