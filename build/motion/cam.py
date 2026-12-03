import cv2,numpy as np,subprocess,sys,math
src,out=sys.argv[1],sys.argv[2]
W,H=1920,1080
# (time, cx, cy, zoom) — holds are consecutive equal keys
K=[(0.00, 960,540,1.00),
   (0.55, 960,540,1.05),
   (1.00, 720,575,1.40),(1.80, 735,575,1.40),      # escolher imagem + remover fundo
   (2.25,1180,570,1.28),(3.65,1195,575,1.28),      # filtro e cor do texto (popouts à direita)
   (4.10, 780,640,1.50),(4.65, 795,640,1.50),      # título sendo digitado
   (5.05,1150,620,1.26),(6.05,1160,620,1.27),      # moldura + custo da thumb
   (6.50, 960,540,1.06),(7.10, 960,540,1.00),(8.0,960,540,1.0)]
def ease(u): return u*u*u*(u*(u*6-15)+10)
def cam(t):
    t=min(max(t,0),K[-1][0])
    for a,b in zip(K,K[1:]):
        if a[0]<=t<=b[0]:
            u=ease((t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1)
            z=math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*u)
            return a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z
def M(t):
    cx,cy,z=cam(t);vw,vh=W/z,H/z
    cx=min(max(cx,vw/2),W-vw/2);cy=min(max(cy,vh/2),H-vh/2)
    return np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]])
cap=cv2.VideoCapture(src)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-',
 '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
i=0;S=[-.18,-.12,-.06,0,.06,.12,.18]
while True:
    ok,f=cap.read()
    if not ok:break
    t=i/30
    acc=np.zeros((H,W,3),np.float32)
    for s in S:
        acc+=cv2.warpAffine(f,M(t+s/30),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    o=acc/len(S)
    z=cam(t)[2]
    if z>1.05:
        bl=cv2.GaussianBlur(o,(0,0),1.0);o=o+(o-bl)*min(.45,(z-1)*.9)
    p.stdin.write(o.clip(0,255).astype(np.uint8).tobytes());i+=1
p.stdin.close();p.wait();print(out,i)
