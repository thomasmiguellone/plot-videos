# Alinha frases.txt com voz.wav (precisa de asr/sherpa-onnx-whisper-small/ na pasta). Rode com SANDBOX_SHERPA_ONNX_WHISPER_FILES=0. Gera falas.json.
import re,json,difflib,unicodedata,numpy as np,librosa,sherpa_onnx as s
W='asr/sherpa-onnx-whisper-small/small-'
a,sr=librosa.load('voz.wav',sr=16000);F=[x.strip() for x in open('frases.txt') if x.strip()]
R=s.OfflineRecognizer.from_whisper(encoder=W+'encoder.onnx',decoder=W+'decoder.onnx',tokens=W+'tokens.txt',language='pt',num_threads=2)
n=lambda x:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',x.lower()).encode('ascii','ignore').decode()).split()
J=[]
for x in [list(x) for x in librosa.effects.split(a,top_db=38,frame_length=1024,hop_length=160)]:
    if J and x[0]-J[-1][1]<.18*sr: J[-1][1]=x[1]
    else: J.append(x)
print('trechos',len(J),'max',max((e-b)/sr for b,e in J))
O=[]
for i,(b,e) in enumerate(J):
    z=R.create_stream();z.set_option('max_tokens_per_second','15');z.accept_waveform(sr,np.pad(a[b:e],(3200,3200)));R.decode_stream(z);w=n(z.result.text);print(f'{b/sr:.2f}-{e/sr:.2f}',z.result.text)
    tot=sum(len(k)+2 for k in w) or 1;u=b
    for k in w: d=(e-b)*(len(k)+2)/tot;O.append((k,u/sr,(u+d)/sr,i));u+=d
P=[k for f in F for k in n(f)];m=difflib.SequenceMatcher(None,P,[o[0] for o in O],autojunk=False);T={}
for x,y,l in m.get_matching_blocks():
    for q in range(l): T[x+q]=y+q
H=[];pos=0;I0=[]
for f in F: L=len(n(f));I0.append(pos);H.append([T[j] for j in range(pos,pos+L) if j in T]);pos+=L
# tempo por palavra: interpola as nao reconhecidas
N=len(P);ini=np.full(N,np.nan);fim=np.full(N,np.nan)
for j,y in T.items(): ini[j]=O[y][1];fim[j]=O[y][2]
r=[];last=0
for i,f in enumerate(F):
    h=H[i]
    if not h:
        g=[(max(b/sr,last),e/sr) for b,e in J if e/sr>last+.05]
        prox=next((O[x[0]][1] for x in H[i+1:] if x),len(a)/sr);g=[z for z in g if z[0]<prox-.02]
        A=g[0][0] if g else last;B=min(g[-1][1],prox) if g else last+.3;last=B
        vv=f.split();r.append(dict(txt=f,ini=round(A,3),fim=round(B,3),w=[[v,round(A+(B-A)*x/len(vv),3)] for x,v in enumerate(vv)]));print('SEM MATCH, tempo pelo silencio, CONFIRA:',i,round(A,2),round(B,2),f);continue
    p,q=O[h[0]],O[h[-1]];ant=next((O[x[-1]][3] for x in H[:i][::-1] if x),-1);dep=next((O[x[0]][3] for x in H[i+1:] if x),-1)
    k=p[3]
    if ant<k-1 and i and h[0]!=T.get(I0[i]): k=ant+1
    A=max(p[1] if ant==p[3] else J[k][0]/sr,last);B=max(q[2] if dep==q[3] else J[q[3]][1]/sr,A+.3);last=B
    # palavras visuais
    vis=f.split();ks=[len(n(v)) for v in vis];t=[];j=I0[i]
    for v,c in zip(vis,ks):
        t.append(float(ini[j]) if c and not np.isnan(ini[j]) else None);j+=c
    t[0]=float(A)
    for x in range(1,len(t)):
        if t[x] is not None and t[x]<max(y for y in t[:x] if y is not None): t[x]=None
    for x in range(len(t)):
        if t[x] is None:
            y=next((y for y in range(x+1,len(t)) if t[y] is not None),None);pt=t[x-1];nt=t[y] if y else float(B);yy=y or len(t)
            t[x]=pt+(nt-pt)*(len(vis[x-1])+2)/sum(len(v)+2 for v in vis[x-1:yy])
    r.append(dict(txt=f,ini=round(float(A),3),fim=round(float(B),3),w=[[v,round(z,3)] for v,z in zip(vis,t)]))
json.dump(dict(dur=len(a)/sr,falas=r),open('falas.json','w'),ensure_ascii=False)
for i,x in enumerate(r): print(i,x['ini'],x['fim'],x['txt'][:60])
for i,(x,z) in enumerate(zip(r,r[1:])):
    if z['ini']-x['fim']>1.3: print('BURACO, CONFIRA e ajuste o fim da frase',i,x['fim'],z['ini'],x['txt'])
