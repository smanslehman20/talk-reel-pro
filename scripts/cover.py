import base64,subprocess
from playwright.sync_api import sync_playwright
# cover.py : writes cover-1.jpg, cover-2.jpg ... (one per entry in COVER) and cover-grid.jpg (3:4 crop as seen in the TikTok profile grid)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.on('pageerror',lambda m:print(m));pg.goto('http://localhost:8123/engine.html');pg.wait_for_function('window.ready')
    n=pg.evaluate('[].concat(COVER).length')
    for i in range(n): open(f'cover-{i+1}.jpg','wb').write(base64.b64decode(pg.evaluate(f'coverShot({i})').split(',')[1]))
subprocess.run(['montage']+[f'cover-{i+1}.jpg' for i in range(n)]+['-gravity','center','-crop','1080x1440+0+0','+repage','-resize','360x','-geometry','+8+8','cover-grid.jpg'])
print(n,'covers')
