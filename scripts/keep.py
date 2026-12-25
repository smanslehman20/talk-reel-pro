import re,subprocess,json,sys
END=float(sys.argv[1])  # last second of speech to keep
o=subprocess.run('ffmpeg -hide_banner -i sp.wav -af silencedetect=-30dB:0.6 -f null -'.split(),capture_output=True,text=True).stderr
S=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)];E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
K=[];st=0
for s,e in zip(S,E):
    if s<.01 or s>END-.9: continue
    if e-s>.7: K.append([st,s+.24]);st=e-.2
K.append([st,END]); K=[[a,a+round((b-a)*30)/30] for a,b in K]
json.dump(K,open('keep.json','w'));print(len(K),sum(b-a for a,b in K))
