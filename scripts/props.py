import sys,base64,time
from playwright.sync_api import sync_playwright
import re,os
os.makedirs('obj',exist_ok=True)
N={k:int(v) for k,v in re.findall(r'(\w+):(\d+)',re.search(r'const N=\{(.*?)\}',open('scenes.js').read()).group(1))}
full=sys.argv[1]=='full'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page();pg.on('console',lambda m:print(m.text[:200]));pg.on('pageerror',lambda m:print(m))
    pg.goto('http://localhost:8123/props.html');pg.wait_for_function('window.ready')
    for n in (sys.argv[2:] or N):
        pg.evaluate(f'setup("{n}")');t=time.time();k=N[n]
        for i in (range(k) if full else [k//2]):
            d=pg.evaluate(f'shot({i/(k-1)})');open(f'obj/{n}{i:03d}.jpg' if full else f'obj/_{n}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        print(n,time.time()-t,flush=True)
