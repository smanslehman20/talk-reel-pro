import cv2,numpy as np,subprocess,sys,json,os
cv2.setNumThreads(1)
K=json.load(open('keep.json'));os.makedirs('spc',exist_ok=True);P=json.load(open('project.json'));SRC=P['src']
X0,Y0,X1,Y1=P['crop'];mode=sys.argv[1];me=int(sys.argv[2]) if len(sys.argv)>2 else 0
# natural grade: slight contrast + warmth
x=np.arange(256)/255.;c=x+.10*np.sin(2*np.pi*(x-.5))*.5*1.0
c=np.where(x<.5,x-.018*np.sin(2*np.pi*x),x-.018*np.sin(2*np.pi*x))
L=np.stack([np.clip(255*c*.985,0,255),np.clip(255*c*1.005,0,255),np.clip(255*c*1.0,0,255)],-1).astype(np.uint8).reshape(1,256,3) # BGR
k5=np.ones((5,5),np.uint8)
def proc(f):
    f=f[Y0:Y1,X0:X1]; b,g,r=cv2.split(f)
    gf=np.maximum(g,30).astype(np.float32); k=(g.astype(np.float32)-r)/gf
    a=np.clip((.50-k)*(1/.33),0,1); a=cv2.GaussianBlur(a,(0,0),.7); a=np.clip((a-.24)*1.42,0,1)
    m=(a>.3).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
    big=1+np.argmax(st[1:,4]);a*=cv2.dilate((l==big).astype(np.uint8),k5)
    n,l,st,_=cv2.connectedComponentsWithStats((a<.5).astype(np.uint8),connectivity=4)
    if n>2:
        sm=np.where(st[:,4]<250)[0]; sm=sm[sm>0]
        if len(sm): a[np.isin(l,sm)]=1
    # despill: green never above mean(r,b)-ish; un-mix edge from bg
    e=(a<.97)&(a>0)
    F=f.astype(np.float32)
    if e.any():
        A=np.maximum(a[e],.62)[:,None];F[e]=np.clip((F[e]-(1-A)*np.array([105,148,5],np.float32))/A,0,255)
    lim=np.maximum(F[...,2],F[...,0])*.5+np.minimum(F[...,2],F[...,0])*.5
    lim=np.maximum(lim,F[...,2]*.93); F[...,1]=np.minimum(F[...,1],lim+3)
    o=F.astype(np.uint8);o=cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.4),-.3,0);o=cv2.LUT(o,L)
    return cv2.merge([*cv2.split(o),(a*255).astype(np.uint8)])
i=0
need=set(json.load(open('need.json'))) if os.path.exists('need.json') else None
for q,(s,e) in enumerate(K):
    n=round((e-s)*30)
    if mode=='test':
        if q not in(0,len(K)//2,len(K)-1): i+=n;continue
        n0=n;n=1
    elif q%2!=me: i+=n;continue
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{s:.3f}','-i',SRC,'-t',str(e-s+.2),'-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);last=None
    for j in range(n):
        d=p.stdout.read(P['w']*P['h']*3)
        if len(d)==P['w']*P['h']*3:last=np.frombuffer(d,np.uint8).reshape(P['h'],P['w'],3)
        if mode=='test' or need is None or i+j in need: cv2.imwrite(f'spc/{"t%d"%q if mode=="test" else "%05d"%(i+j)}.webp',proc(last),[cv2.IMWRITE_WEBP_QUALITY,90])
    p.kill();i+=n0 if mode=='test' else n
print('KEYDONE',i)
