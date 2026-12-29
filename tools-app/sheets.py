from PIL import Image
import glob
f=[x for x in sorted(glob.glob('/tmp/shots/s_*.png')) if 'full' not in x]; print([x[13:-4] for x in f])
for k in range(0,len(f),5):
    W=Image.new('RGB',(5*400,820),'#888')
    for i,x in enumerate(f[k:k+5]): W.paste(Image.open(x).convert('RGB').resize((390,800)),(i*400+5,10))
    W.save(f'/tmp/shots/sheet{k//5}.png')
