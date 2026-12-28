# Trava antes de publicar: python3 confere_som.py video.mp4   (usa falas.json da pasta). Sai com erro se o som fugir do padrao aprovado (episodio 1).
import sys,json,subprocess,numpy as np,soundfile as sf
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-ac','1','-ar','48000','_c.wav'],check=True)
x,s=sf.read('_c.wav');S=(np.abs(np.fft.rfft(x[:len(x)//s*s].reshape(-1,s),axis=1))**2).mean(0);g=100*S[:150].sum()/S.sum()
y,sr=sf.read('voz.wav');db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);F=json.load(open('falas.json'))['falas'];v=[db(y[int(f['ini']*sr):int(f['fim']*sr)]) for f in F];m=np.median(v)
fora=[(i,round(float(q-m),1)) for i,q in enumerate(v) if abs(q-m)>4]
print('grave abaixo de 150 Hz: %.0f%% (ep1 12%%, maximo 25%%)'%g);print('frases fora do volume (mais de 4 dB da mediana):',fora)
sys.exit(1 if g>25 or fora else print('SOM OK') or 0)
