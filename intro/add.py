# Puts the spoken title in front of every chapter, without re-encoding the chapter, and moves the verse times.
import sys,os,glob,json,subprocess,numpy as np,soundfile as sf,onnxruntime as ort
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[R+'/tools',R+'/intro']
from say import say
from titles import parts
from kokoro_onnx import Kokoro
me,of=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None
so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),'voices-v1.0.bin'); VOICE=k.get_voice_style('ff_siwis')*.45+k.get_voice_style('im_nicola')*.55
def run(*a,**kw): return subprocess.run(a,check=True,capture_output=True,**kw).stdout
def pcm(f,t=None): return np.frombuffer(run('ffmpeg','-loglevel','error','-i',f,*(['-t',str(t)] if t else []),'-ac','1','-ar','24000','-f','f32le','-'),dtype=np.float32)
def level(x):
    n=len(x)//1200; q=np.sqrt((x[:n*1200].reshape(n,1200)**2).mean(1)); return np.sqrt((q[q>.02]**2).mean())
sr=24000; gap=lambda s:np.zeros(int(sr*s),np.float32); said={}
os.makedirs('new/audio',exist_ok=True); os.makedirs('new/timing',exist_ok=True)
F=sorted(glob.glob(R+'/audio/*.mp3'))
if only: F=[f for f in F if os.path.basename(f)[:-4] in only]
for f in F[me::of]:
    n=os.path.basename(f)[:-4]; b,c=n.split('_'); c=int(c); o=[gap(.25)]
    for p in parts(b,c):
        if p not in said: said[p]=k.create(say(p),voice=VOICE,speed=.84,lang='fr-fr')[0].astype(np.float32)
        o+=[said[p],gap(.4)]
    x=np.concatenate(o+[gap(.35)]); old=pcm(f); x=np.clip(x*level(old[:sr*40])/level(x),-.84,.84)
    w=f'w{me}'; sf.write(w+'.wav',x,sr); run('ffmpeg','-loglevel','error','-y','-i',w+'.wav','-ar','24000','-ac','1','-b:a','48k',w+'.mp3')
    open(w+'.txt','w').write(f"file '{os.path.abspath(w)}.mp3'\nfile '{f}'\n")
    run('ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',w+'.txt','-c','copy','-metadata',f'title={b} {c}','-metadata','album=La Bible, J. N. Darby (voix de synthèse)',f'new/audio/{n}.mp3')
    new=pcm(f'new/audio/{n}.mp3'); T=json.load(open(f'{R}/timing/{n}.json'))
    # where does the old chapter really begin in the new file?
    i=int(T[0]*sr); a=old[i:i+sr*2]; lo=len(x)+i-sr//2; z=new[lo:lo+sr*3]; m=2**18
    cc=np.fft.irfft(np.fft.rfft(z,m)*np.conj(np.fft.rfft(a,m)),m)[:sr]; j=int(cc.argmax()); score=cc[j]/(np.linalg.norm(a)*np.linalg.norm(z[j:j+len(a)])+1e-9); d=(lo+j-i)/sr
    if score<.9 or abs(d-len(x)/sr)>.25: raise SystemExit(f'JOIN {n} {score} {d} {len(x)/sr}')
    T=[round(t+d,2) for t in T]; json.dump(T,open(f'new/timing/{n}.json','w')); print(n,f'title {d:.2f}s match {score:.3f} verse1 {T[0]}',flush=True)
