import sys,os,json,time,re,glob,numpy as np,soundfile as sf,torch,torchaudio
sys.path.insert(0,'th'); from check import compare,spoken
K=json.load(open('th/job.json')); job,jobs=int(sys.argv[1]),K['shards']; books=sorted({x[0] for x in K['todo']}); todo={tuple(x) for x in K['todo']}; T0=time.time(); LIMIT=5*3600
torch.set_num_threads(4)
import voxcpm.model.voxcpm2 as vm; vm.pick_runtime_dtype=lambda device,d:'bfloat16'
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
J=[]
for b in books:
    d=json.load(open(f'th/text/{b}.json'))
    for c,x in d['chapters'].items(): J+=[(b,int(c),0,f"{d['title']} บทที่ {c}")]+[(b,int(c),i,v) for i,v in enumerate(x['verses'],1) if v]
J=[j for j in J if j[:3] in todo]; J.sort(key=lambda j:(-len(j[3]),j)); load=[0]*jobs; mine=[]
for j in J:
    k=load.index(min(load)); load[k]+=len(j[3])+12; k==job and mine.append(j)
REF=json.load(open('text.json'))['JHN3'][1]; m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4); os.makedirs('o',exist_ok=True)
for n,(b,c,v,t) in enumerate(mine,1):
    if time.time()-T0>LIMIT: print('TIME',len(mine)-n+1,'left',flush=True); break
    best=None
    for k in range(4):
        torch.manual_seed(c*1000+v+7919*k+50021); a=np.asarray(m.generate(text=spoken(t),reference_wav_path='john3/ref.wav',prompt_wav_path='john3/ref.wav',prompt_text=REF,cfg_value=2.0,inference_timesteps=10,max_len=max(60,4*len(t)),retry_badcase=False),dtype=np.float32)
        l=np.where(abs(a)>.01)[0]
        if not len(l): continue
        a=a[max(0,l[0]-sr//20):l[-1]+sr//8]; h=''.join(q.text for q in w.transcribe(torchaudio.functional.resample(torch.tensor(a),sr,16000).numpy(),language='th',beam_size=5,condition_on_previous_text=False)[0]); bad,e=compare(t,h,len(a)/sr); s=(len(bad),e)
        if best is None or s<best[0]: best=(s,a,h,bad)
        if not bad: break
    f=f'o/{b}_{c:03d}_{v:03d}'; sf.write(f+'.flac',best[1],sr); json.dump({'b':b,'c':c,'v':v,'tries':k+1,'bad':best[3],'diff':round(best[0][1],3),'text':t,'heard':best[2]},open(f+'.json','w'),ensure_ascii=False)
    print(f'{n}/{len(mine)} {b} {c}:{v} tries {k+1} {best[3]} [{(time.time()-T0)/60:.0f} min]',flush=True)
