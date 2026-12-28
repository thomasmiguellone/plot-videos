import sys,json,os
from playwright.sync_api import sync_playwright
from PIL import Image
import io
ts=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] not in ('fim','meio') else None
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport=dict(width=1080,height=1920))
    er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('file://'+os.getcwd()+'/page.html');pg.wait_for_timeout(500)
    if er: print(er)
    sc=pg.evaluate("SC.map(s=>[s[1],s[2]])");print(len(sc));bad=[i for i,(a,c) in enumerate(sc) if c<=a or (i and abs(a-sc[i-1][1])>.3)];print('bad',bad,[sc[i] for i in bad])
    e=pg.evaluate("(()=>{const r=[];for(let t=0;t<D.dur;t+=.25){try{draw(t)}catch(e){r.push(t.toFixed(2)+' '+e.message)}if(document.getElementById('r').innerHTML.includes('NaN'))r.push('NaN '+t.toFixed(2))}return r})()");print(e[:20])
    if ts is None: ts=[(a+(c-a)*.5 if sys.argv[2]=='meio' else c-(.25 if c-a>1 else .1)) for a,c in sc]
    im=[]
    for t in ts:
        pg.evaluate(f"draw({t})");im.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=90))))
    n=int(sys.argv[3]) if len(sys.argv)>3 else 12
    for s in range(0,len(im),n):
        q=im[s:s+n];W,H=(360,640) ;c=6;sh=Image.new('RGB',(W*c,H*((len(q)+c-1)//c)))
        for i,x in enumerate(q): sh.paste(x.resize((W,H)),((i%c)*W,(i//c)*H))
        sh.save(f'{sys.argv[1]}_{s//n}.jpg',quality=85)
