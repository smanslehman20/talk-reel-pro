import sys,base64,json,os,subprocess
from playwright.sync_api import sync_playwright
tag=sys.argv[1];d=f'pv_{tag}';os.makedirs(d,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.on('pageerror',lambda m:print(m));pg.goto('http://localhost:8123/engine.html');pg.wait_for_function('window.ready')
    if len(sys.argv)>2: L=[int(x) for x in sys.argv[2:]]
    else: L=pg.evaluate('''(()=>{const o=[];C.forEach((c,i)=>{const e=C[i+1]?C[i+1].f:TOT;const g=(c.g||[[c.s]]);g.forEach((x,k)=>o.push((g[k+1]?fr(T(g[k+1][0])):e)-3))});return o})()''')
    for f in L: open(f'{d}/{f:05d}.jpg','wb').write(base64.b64decode(pg.evaluate(f'shot({f},.85)').split(',')[1]))
    print(len(L))
