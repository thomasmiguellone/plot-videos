# Uso: python3 voz.py PASTA_DO_MODELO/   le frases.txt (texto da tela) e, se existir, fala.txt (mesmas linhas, grafadas como se fala). Linha vazia = pausa maior.
import sys,json,os,re,numpy as np,sherpa_onnx as s,soundfile as sf
D=sys.argv[1]
c=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=2))
t=s.OfflineTts(c);g=s.GenerationConfig();g.sid=9;g.speed=1.08;g.num_steps=16;g.extra={'lang':'pt'}
A=open('frases.txt').read().split('\n');B=open('fala.txt').read().split('\n') if os.path.exists('fala.txt') else A
assert len(A)==len(B),'fala.txt precisa ter as mesmas linhas de frases.txt'
out=[];pos=0;F=[];sr=None
for a,b in zip(A,B):
    if not a.strip():
        if sr: out.append(np.zeros(int(.45*sr)));pos+=.45
        continue
    r=t.generate(b.strip(),g);sr=r.sample_rate;x=np.array(r.samples);e=np.where(np.abs(x)>.012)[0];x=x[max(0,e[0]-int(.02*sr)):e[-1]+int(.06*sr)];d=len(x)/sr
    v=a.split();p=[len(k)+2+(5 if re.search(r'[.,?!:]$',k) else 0) for k in v];T=sum(p);u=pos;w=[]
    for k,q in zip(v,p): w.append([k,round(u,3)]);u+=d*q/T
    F.append(dict(txt=a.strip(),ini=round(pos,3),fim=round(pos+d,3),w=w));out+=[x,np.zeros(int(.18*sr))];pos+=d+.18
y=np.concatenate(out);sf.write('voz.wav',y/np.abs(y).max()*.95,sr);json.dump(dict(dur=len(y)/sr,falas=F),open('falas.json','w'),ensure_ascii=False)
print('duracao',round(len(y)/sr,1));[print(i,f['ini'],f['fim'],f['txt']) for i,f in enumerate(F)]
