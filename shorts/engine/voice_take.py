# Natural voiceover: each scene's lines are voiced as one continuous take, then the
# scene and caption timings are rewritten to match the real audio.
# Usage: python3 voice_take.py <script.json> <scene.html> <out.wav> [voice] [speed]
# script.json: [{"scene":"sA","say":"spoken text","caption":"caption text with ^pink and *bold"}, ...]
import json,os,re,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
spath,scene,out=sys.argv[1:4];VOICE=sys.argv[4] if len(sys.argv)>4 else 'af_heart';SPEED=float(sys.argv[5]) if len(sys.argv)>5 else 0.98
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models');k=Kokoro(M+'/kokoro.onnx',M+'/voices.bin')
S=json.load(open(spath));sr=24000;GAP=0.32;LEAD=0.08;TAIL=1.4
clips=[]
for c in S:
    say=c['say'].replace('Free AI Desk','Free A.I. Desk')
    a,sr=k.create(say,voice=VOICE,speed=SPEED,lang='en-us')
    nz=np.where(np.abs(a)>0.01)[0];a=a[max(0,nz[0]-120):nz[-1]+1200]
    clips.append(a)
t=LEAD;starts=[];ends=[]
for a in clips:starts.append(t);t+=len(a)/sr;ends.append(t);t+=GAP
total=round(ends[-1]+TAIL,2)
mix=np.zeros(int(total*sr)+sr)
for s,a in zip(starts,clips):i=int(s*sr);mix[i:i+len(a)]+=a
mix=mix[:int(total*sr)];mix/=max(1e-6,np.abs(mix).max()/0.89);sf.write(out,mix,sr)
# caption chunks: split each caption into pieces of about 7 words, timed by character share
phr=[]
for c,s,e in zip(S,starts,ends):
    words=c['caption'].split();pieces=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)>=7 or (len(cur)>=4 and re.search(r'[.?!,]$',w)):pieces.append(' '.join(cur));cur=[]
    if cur:pieces.append(' '.join(cur))
    L=sum(len(p) for p in pieces);x=s
    for p in pieces:
        d=(e-s)*len(p)/L;phr.append([round(x,2),round(x+d,2),p]);x+=d
# scene windows: each scene starts 0.12 s before its line, the first at 0, the last runs to the end
bounds=[0]+[round(s-0.12,2) for s in starts[1:]]+[total]
phr[0][0]=0
for i in range(len(phr)-1):phr[i][1]=phr[i+1][0]
phr[-1][1]=total
html=open(scene).read()
ptxt='const phrases=['+','.join(f'[{a},{b},{json.dumps(p)}]' for a,b,p in phr)+'];'
html=re.sub(r'const phrases=\[.*?\]\];',ptxt,html,flags=re.S)
sc='const scenes=['+','.join(f'[{bounds[i]},{bounds[i+1]},{c["scene"]}]' for i,c in enumerate(S))+'];'
html=re.sub(r'const scenes=\[.*?\];',sc,html,flags=re.S)
st='const ST={'+','.join(f'{c["scene"]}:{bounds[i]}' for i,c in enumerate(S))+'};'
html=re.sub(r'const ST=\{.*?\};\n','',html)
html=html.replace('const phrases=',st+'\nconst phrases=',1)
for c in S:html=re.sub(r'(function '+c['scene']+r'\(t\)\{const u=t-)[\d.]+;',r'\g<1>ST.'+c['scene']+';',html)
open(scene,'w').write(html)
print('total',total);[print(round(s,2),round(e,2),c['scene']) for s,e,c in zip(starts,ends,S)]
