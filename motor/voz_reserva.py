# RESERVA (so se o Gemini pelo Zapier falhar): voz pm_santa, do Kokoro. Uso: python3 voz_reserva.py PASTA/ (com kokoro-v1.0.onnx e voices-v1.0.bin)
# pip install --break-system-packages -q kokoro-onnx soundfile numpy
# Le frases.txt e, se existir, fala.txt (mesmas linhas, como se fala). Linha vazia = pausa maior. Todas as frases saem no mesmo volume.
import sys,os,json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1];k=Kokoro(D+'kokoro-v1.0.onnx',D+'voices-v1.0.bin')
A=open('frases.txt').read().rstrip('\n').split('\n');B=open('fala.txt').read().rstrip('\n').split('\n') if os.path.exists('fala.txt') else A
assert len(A)==len(B),'fala.txt precisa ter as mesmas linhas de frases.txt'
out=[];pos=0;F=[];sr=24000
for a,b in zip(A,B):
    if not a.strip(): out.append(np.zeros(int(.45*sr)));pos+=.45;continue
    x,sr=k.create(b.strip(),voice='pm_santa',speed=1.05,lang='pt-br');e=np.where(np.abs(x)>.01)[0];x=x[max(0,e[0]-int(.02*sr)):e[-1]+int(.06*sr)]
    x=x*10**((-20-20*np.log10(np.sqrt((x**2).mean())))/20);d=len(x)/sr
    v=a.split();p=[len(q)+2+(5 if re.search(r'[.,?!:]$',q) else 0) for q in v];T=sum(p);u=pos;w=[]
    for q,r in zip(v,p): w.append([q,round(u,3)]);u+=d*r/T
    F.append(dict(txt=a.strip(),ini=round(pos,3),fim=round(pos+d,3),w=w));out+=[x,np.zeros(int(.3*sr))];pos+=d+.3
y=np.concatenate(out);sf.write('voz.wav',y/np.abs(y).max()*.95,sr);json.dump(dict(dur=len(y)/sr,falas=F),open('falas.json','w'),ensure_ascii=False);print('duracao',round(len(y)/sr,1))
