# Voiceover: speaks each caption line of a scene.html on its cue time.
# Usage: python3 voice.py <scene.html> <out.wav> <seconds> [voice]
import os,re,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
scene,out,total=sys.argv[1],sys.argv[2],float(sys.argv[3]);VOICE=sys.argv[4] if len(sys.argv)>4 else 'af_heart'
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models')
src=open(scene).read()
ph=[(float(a),float(b),re.sub(r'[*^]','',t)) for a,b,t in re.findall(r'\[([\d.]+),([\d.]+),"([^"]+)"\]',src.split('const phrases=')[1].split(';')[0])]
k=Kokoro(os.path.join(M,'kokoro.onnx'),os.path.join(M,'voices.bin'))
sr=24000;mix=np.zeros(int(total*sr)+sr)
rep=[]
for a,b,t in ph:
    say=t.replace('1080p','ten eighty p').replace('30-second','thirty second').replace('Free AI Desk','Free A.I. Desk')
    sp=1.08
    aud,sr=k.create(say,voice=VOICE,speed=sp,lang='en-us')
    slot=b-a-0.05
    if len(aud)/sr>slot:
        sp=min(1.45,sp*(len(aud)/sr)/slot);aud,sr=k.create(say,voice=VOICE,speed=sp,lang='en-us')
    # trim leading/trailing silence
    nz=np.where(np.abs(aud)>0.01)[0];aud=aud[max(0,nz[0]-240):nz[-1]+2400] if len(nz) else aud
    s=int((a+0.03)*sr);mix[s:s+len(aud)]+=aud[:len(mix)-s]
    rep.append((a,b,round(len(aud)/sr,2),round(sp,2),t))
mix=mix[:int(total*sr)];mix/=max(1e-6,np.abs(mix).max()/0.89)
sf.write(out,mix,sr)
for r in rep: print(r)
