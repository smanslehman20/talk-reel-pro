import sys,base64,subprocess,time
from playwright.sync_api import sync_playwright
me=int(sys.argv[1])
import json,os
os.makedirs('full',exist_ok=True);I=json.load(open('info.json'));S=[0]
for c in I['C'][1:]:
    if c[0]-S[-1]>=850 and I['TOT']-c[0]>400:S.append(c[0])
S.append(I['TOT'])
if len(sys.argv)>2: only=[int(x) for x in sys.argv[2:]]
else: only=None
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('http://localhost:8123/engine.html');pg.wait_for_function('window.ready')
    for i in range(len(S)-1):
        if i%2!=me or(only and i not in only): continue
        t=time.time()
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','16M','-bufsize','24M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',f'full/seg{i:02d}.mp4'],stdin=subprocess.PIPE)
        for f in range(S[i],S[i+1]): e.stdin.write(base64.b64decode(pg.evaluate(f'shot({f})').split(',')[1]))
        e.stdin.close();e.wait();print(i,S[i+1]-S[i],round(time.time()-t),flush=True)
print('DONE',me)
