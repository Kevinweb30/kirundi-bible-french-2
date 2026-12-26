# Reads the French Bible (J. N. Darby, public domain) aloud, one MP3 per chapter, with the start time of every verse.
import sys,os,json,re,subprocess,time,numpy as np,soundfile as sf
from say import say,TEXT
from kokoro_onnx import Kokoro
H='GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA'.split()
A=H+'PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split()
half,shard,shards=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else None
J=[(b,int(c),v['v']) for b in A if (b in H)==(half==1) for c,v in json.load(open(f'{TEXT}/{b}.json',encoding='utf8'))['chapters'].items()]
if only: J=[j for j in J if j[0] in only]
J.sort(key=lambda j:-sum(map(len,j[2]))); load=[0]*shards; mine=[]
for j in J:
    k=load.index(min(load)); load[k]+=sum(map(len,j[2])); k==shard and mine.append(j)
os.makedirs('out/audio',exist_ok=True); os.makedirs('out/timing',exist_ok=True)
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),'voices-v1.0.bin'); VOICE=k.get_voice_style('ff_siwis')*.45+k.get_voice_style('im_nicola')*.55
t0=time.time()
for n,(b,c,V) in enumerate(mine,1):
    sr=24000; o=[np.zeros(int(sr*.3),np.float32)]; pos=len(o[0]); T=[]
    for i,x in enumerate(V,1):
        T.append(round(pos/sr,2))
        if not re.search(r'\w',x): continue
        s=say(x); a,_=k.create(s,voice=VOICE,speed=.92,lang='fr-fr'); r=len(a)/sr/len(s)
        if len(s)>25 and not .035<r<.115: print(f'CHECK {b} {c}:{i} {r:.3f} s/char',flush=True)
        if not np.isfinite(a).all() or abs(a).max()<.05: raise SystemExit(f'SILENT {b} {c}:{i}')
        g=np.zeros(int(sr*.45),np.float32); o+=[a.astype(np.float32),g]; pos+=len(a)+len(g)
    f=f'{b}_{c:03d}'; sf.write(f't{shard}.wav',np.concatenate(o),sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f't{shard}.wav','-af','loudnorm=I=-16:TP=-1.5','-ar','24000','-ac','1','-b:a','48k','-metadata',f'title={b} {c}','-metadata','album=La Bible, J. N. Darby (voix de synthèse)',f'out/audio/{f}.mp3'],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'out/audio/{f}.mp3'],capture_output=True,text=True).stdout)
    if abs(d-pos/sr)>.5: raise SystemExit(f'LENGTH {f} {d} {pos/sr}')
    json.dump(T,open(f'out/timing/{f}.json','w')); print(f'{n}/{len(mine)} {f} {d:.0f}s  [{(time.time()-t0)/60:.0f} min]',flush=True)
