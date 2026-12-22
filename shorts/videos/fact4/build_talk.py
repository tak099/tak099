# Two-voice talking-robot build data for Short 6.
# Writes voice.wav (full mix), data.js (lines, captions, mouth envelope) next to this file.
import json,re,sys,numpy as np,soundfile as sf,os
from kokoro_onnx import Kokoro
H=os.path.dirname(os.path.abspath(__file__));M=os.path.join(H,'../../engine/models')
k=Kokoro(M+'/kokoro.onnx',M+'/voices.bin');sr=24000
SRC=sys.argv[1] if len(sys.argv)>1 else 'talk.json';OUT=sys.argv[2] if len(sys.argv)>2 else 'data.js';WAV=sys.argv[3] if len(sys.argv)>3 else 'voice.wav'
L=json.load(open(H+'/'+SRC))
V={'human':('am_michael',1.0),'ai':('af_heart',1.05)}
clips=[]
for l in L:
    v,s=V[l['who']];a,_=k.create(l['say'].replace('Free AI Desk','Free A.I. Desk'),voice=v,speed=s,lang='en-us')
    nz=np.where(np.abs(a)>0.01)[0];clips.append(a[max(0,nz[0]-120):nz[-1]+1200])
t=0.15;rows=[]
for i,(l,a) in enumerate(zip(L,clips)):
    s=t;e=s+len(a)/sr;rows.append([s,e]);t=e+(0.7 if l['who']=='human' else 0.22)
total=round(rows[-1][1]+1.5,2);N=int(total*sr)
mix=np.zeros(N);ai=np.zeros(N)
for (s,e),a,l in zip(rows,clips,L):
    i=int(s*sr);mix[i:i+len(a)]+=a
    if l['who']=='ai':ai[i:i+len(a)]+=a
g=0.89/np.abs(mix).max();sf.write(H+'/'+WAV,mix*g,sr)
# mouth envelope at 30 fps
F=int(total*30);hop=sr//30;rms=np.array([np.sqrt(np.mean(ai[j*hop:(j+1)*hop]**2)) for j in range(F)])
ref=np.percentile(rms[rms>1e-4],92);m=np.clip(rms/ref,0,1)**0.6
sm=np.zeros(F);acc=0
for j in range(F):acc+= (0.75 if m[j]>acc else 0.4)*(m[j]-acc);sm[j]=acc
# captions: pieces of up to 7 words
caps=[]
for l,(s,e) in zip(L,rows):
    if l['id']=='q':caps.append([0,e+0.7,l['caption']]);continue
    w=l['caption'].split();ps=[];cur=[]
    for x in w:
        cur.append(x)
        if len(cur)>=7 or (len(cur)>=3 and re.search(r'[.?!,]$',x)):ps.append(' '.join(cur));cur=[]
    if cur:ps.append(' '.join(cur))
    n=sum(len(p) for p in ps);x=s
    for p in ps:d=(e-s)*len(p)/n;caps.append([x,x+d,p]);x+=d
caps[0][0]=0
for i in range(len(caps)-1):caps[i][1]=caps[i+1][0]
caps[-1][1]=total
lines=[dict(id=l['id'],who=l['who'],expr=l.get('expr',''),s=round(s,3),e=round(e,3)) for l,(s,e) in zip(L,rows)]
open(H+'/'+OUT,'w').write('window.LINES='+json.dumps(lines)+';\nwindow.CAPS='+json.dumps([[round(a,3),round(b,3),p] for a,b,p in caps])+';\nwindow.MOUTH='+json.dumps([round(x,3) for x in sm])+';\nwindow.TOTAL='+str(total)+';\n')
print('total',total);[print(l['id'],l['who'],round(s,2),round(e,2)) for l,(s,e) in zip(L,rows)]
