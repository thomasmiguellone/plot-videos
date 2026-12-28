# De Onde Veio Esse Beat?
Vídeos e motor de animação do canal no TikTok.

Ordem de uso, em uma pasta de trabalho com a cópia de `motor/`:
1. `frases.txt` (uma frase por linha) e `fala.txt` opcional (mesma quantidade de linhas, grafia falada)
2. `python3 voz.py PASTA_DO_MODELO/` gera `voz.wav` e `falas.json`
3. `trocas.json` (lista de pares por extenso e algarismo, minúsculas) e `python3 caps.py` gera a legenda e `data.js`
4. `cenas.js` usa os ajudantes de `lib.js`; modelo completo em `exemplo_ep1/cenas.js`
5. `python3 shot.py folha meio` e `python3 shot.py folha fim` geram folhas de contato (`folha_0.jpg`...)
6. `eventos.json` ({"sinos":[],"impactos":[]}, índices de frases) e `python3 som.py`
7. `python3 render.py 0` e `python3 render.py 1` em paralelo, depois `bash monta.sh saida.mp4`

Ferramentas extras em `motor/` (de 27/12/2026, não fazem parte da ordem acima): `alinha.py` (gera falas.json a partir de um voz.wav gravado fora), `voz_reserva.py` (outra voz gratuita, Kokoro pm_santa) e `confere_som.py` (compara o som do vídeo com o do episódio 1).

Se `confere_som.py` acusar grave demais com a voz do `voz.py` (aconteceu no episódio 3), acrescente no filtro do `monta.sh`, depois de `highpass=f=60`, o trecho `equalizer=f=105:t=q:w=0.8:g=-9`.
