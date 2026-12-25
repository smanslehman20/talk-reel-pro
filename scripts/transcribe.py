import sherpa_onnx,json,re,subprocess,numpy as np
a=np.frombuffer(subprocess.run('ffmpeg -v error -i sp.wav -af highpass=f=80,dynaudnorm -f f32le -ac 1 -ar 16000 -'.split(),capture_output=True).stdout,np.float32);D=len(a)/16000
o=subprocess.run('ffmpeg -hide_banner -i sp.wav -af silencedetect=-29dB:0.16 -f null -'.split(),capture_output=True,text=True).stderr
S=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)];E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
cuts=[0]+[(s+e)/2 for s,e in zip(S,E)]+[D]
seg=[];st=0
for c in cuts[1:]:
    if c-st>=2.6: seg.append((st,c));st=c
def rec(m):
    d=f'mdl/sherpa-onnx-omnilingual-asr-1600-languages-{m}-ctc-int8-2025-11-12/'
    return sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=d+'model.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
def run(r,s,e):
    st=r.create_stream();st.accept_waveform(16000,np.concatenate([np.zeros(3200,np.float32),a[int(s*16000):int(e*16000)],np.zeros(3200,np.float32)]));r.decode_stream(st);x=st.result
    out='';p=' '
    for t,q in zip(x.tokens,x.timestamps):
        if p==' ' and t!=' ': out+=f' <{s+q-.2:.1f}>'
        out+=t.strip();p=t
    return out
A,B=rec('1B'),rec('300M')
for s,e in seg: print(f'[{s:.1f}-{e:.1f}]\n A{run(A,s,e)}\n B{run(B,s,e)}',flush=True)
