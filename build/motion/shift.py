import cv2,numpy as np,subprocess,sys
src,out=sys.argv[1],sys.argv[2]
DY=123;H,W=1080,1920
bgm=np.load('bgm.npy')
w=np.ones(H,np.float32);ys=np.arange(H)
w=np.clip((900-ys)/40,0,1).astype(np.float32)   # keep original rows < 860, fade to 0 by 900 (drops the stepper)
cap=cv2.VideoCapture(src)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-',
 '-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
n=0
while True:
    ok,f=cap.read()
    if not ok:break
    res=(f.astype(np.float32)-bgm)*w[:,None,None]
    o=bgm.copy(); o[DY:]+=res[:H-DY]
    p.stdin.write(o.clip(0,255).astype(np.uint8).tobytes());n+=1
p.stdin.close();p.wait();print(out,n)
