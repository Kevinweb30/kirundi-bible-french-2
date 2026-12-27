import json,glob,numpy as np,soundfile as sf,subprocess
o=[];T=[];pos=0
for i,f in enumerate(sorted(glob.glob('o/*.wav'))):
    a,sr=sf.read(f,dtype='float32'); l=np.where(abs(a)>.01)[0]; a=a[max(0,l[0]-sr//20):l[-1]+sr//8]
    if i==0: o.append(np.zeros(sr//4,np.float32)); pos+=sr//4
    T.append(round(pos/sr,2)); g=np.zeros(int(sr*(.9 if i==0 else .5)),np.float32); o+=[a,g]; pos+=len(a)+len(g)
sf.write('j.wav',np.concatenate(o),sr); subprocess.run('mkdir -p done; ffmpeg -loglevel error -y -i j.wav -af loudnorm=I=-16:TP=-1.5 -ar 24000 -ac 1 -b:a 64k done/john3.mp3',shell=True,check=True); json.dump(T,open('done/times.json','w'))
json.dump([json.load(open(f)) for f in sorted(glob.glob('o/*.json'))],open('done/heard.json','w'),ensure_ascii=False,indent=0)
