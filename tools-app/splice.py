import json,subprocess,sys,glob,os,numpy as np
SR=24000; F='/home/claude/final/'
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
rms=lambda a:np.sqrt(np.mean(a[abs(a)>.01]**2))
for p in sys.argv[1:]:
    k=os.path.basename(p)[:-5]; ch=k[:7]; v=int(k[-3:]); T=json.load(open(f'{F}timing/{ch}.json')); a=dec(f'{F}audio/{ch}.mp3'); n=dec(p); b=int((T[v-1] if v else .25)*SR); nx=next((t for t in T[v:] if t>(T[v-1] if v else 0)),None); e=int(nx*SR) if nx else len(a); gap=np.zeros(int(SR*(.5 if v else .9)),np.float32); old=a[b:e]
    n=n*(rms(old)/rms(n)); n=n/max(1,abs(n).max()/.95); fa=int(.01*SR); n[:fa]*=np.linspace(0,1,fa); n[-fa:]*=np.linspace(1,0,fa); new=np.concatenate([n,gap]); o=np.concatenate([a[:b],new,a[e:]]); d=(len(new)-len(old))/SR
    T=[t if v and t<=T[v-1] else round(t+d,2) for t in T]
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','48k',f'{F}audio/{ch}.mp3'],input=o.tobytes(),check=True); json.dump(T,open(f'{F}timing/{ch}.json','w')); print(k,'old',round(len(old)/SR,1),'new',round(len(new)/SR,1),'chapter',round(len(o)/SR,1),T==sorted(T))
