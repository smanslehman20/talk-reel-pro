from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.on('pageerror',lambda m:print(m));pg.goto('http://localhost:8123/engine.html');pg.wait_for_function('window.ready',timeout=20000)
    n=pg.evaluate('need');I=pg.evaluate('info');json.dump(n,open('need.json','w'));json.dump(I,open('info.json','w'));print(len(n),I['BODY'],I['TOT'],[c[0] for c in I['C']])
