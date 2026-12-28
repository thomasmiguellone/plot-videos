import sys,subprocess,os,json
from playwright.sync_api import sync_playwright
k=int(sys.argv[1]);N=int(json.load(open('data.json'))['dur']*30);H=N//2;a,b=(0,H) if k==0 else (H,N)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=br.new_page(viewport=dict(width=1080,height=1920));pg.goto('file://'+os.getcwd()+'/page.html');pg.evaluate("document.fonts.load('20px \"Bowlby One\"')");pg.wait_for_timeout(500)
    ff=subprocess.Popen(f'ffmpeg -y -v error -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p tmp{k}.mp4'.split(),stdin=subprocess.PIPE)
    for n in range(a,b):
        pg.evaluate(f"draw({n/30})");ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        if n%500==0: print(k,n,flush=True)
    ff.stdin.close();assert ff.wait()==0;os.rename(f'tmp{k}.mp4',f'v{k}.mp4');print('ok',k)
