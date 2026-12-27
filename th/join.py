import json,glob,os,subprocess,numpy as np,soundfile as sf
os.makedirs('th/audio',exist_ok=True); os.makedirs('th/timing',exist_ok=True); bad=[];tries=n=0;left=[]
for p in sorted(glob.glob('th/text/*.json')):
    b=os.path.basename(p)[:-5]
    for c,x in json.load(open(p))['chapters'].items():
        need=[0]+[i for i,v in enumerate(x['verses'],1) if v]; F=lambda v:f'o/{b}_{int(c):03d}_{v:03d}'
        if not any(os.path.exists(F(v)+'.flac') for v in need): continue
        miss=[v for v in need if not os.path.exists(F(v)+'.flac')]
        if miss: left.append([b,c,miss]); continue
        o=[np.zeros(12000,np.float32)];pos=None;T=[]
        for v in range(0,len(x['verses'])+1):
            if v in need:
                a,sr=sf.read(F(v)+'.flac',dtype='float32'); q=json.load(open(F(v)+'.json')); n+=1;tries+=q['tries']; q['bad'] and bad.append(q)
                pos=pos or len(o[0]); v and T.append(round(pos/sr,2)); g=np.zeros(int(sr*(.9 if v==0 else .5)),np.float32); o+=[a,g]; pos+=len(a)+len(g)
            else: T.append(round(pos/sr,2))
        f=f'{b}_{int(c):03d}'; sf.write('j.wav',np.concatenate(o),sr); subprocess.run(['ffmpeg','-loglevel','error','-y','-i','j.wav','-af','loudnorm=I=-16:TP=-1.5','-ar','24000','-ac','1','-b:a','48k',f'th/audio/{f}.mp3'],check=True); json.dump(T,open(f'th/timing/{f}.json','w'))
json.dump({'verses':n,'tries':tries,'unfinished':left,'to_fix':bad},open('th/report_'+open('th/run.txt').read().strip().replace(',','_')+'.json','w'),ensure_ascii=False,indent=1); print(n,tries,len(bad),left)
