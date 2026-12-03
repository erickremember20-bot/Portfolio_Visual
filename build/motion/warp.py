import cv2,numpy as np,subprocess
def ease_out(t): return 1-(1-t)**3
def ease_io(t): return 3*t*t-2*t*t*t if t<1 else 1
class Screen:
    """plane rect (x0,y0,w,h) in homography plane coords -> composite content onto base"""
    def __init__(s,base,Hm,x0,y0,w,h,cs=.4,ss=2):
        s.base=base.astype(np.float32); s.H=Hm; s.x0,s.y0,s.w,s.h=x0,y0,w,h; s.cs=cs; s.ss=ss
        s.cw,s.ch=int(round(w*cs)),int(round(h*cs))
        T=np.array([[1/cs,0,x0],[0,1/cs,y0],[0,0,1]]); S=np.diag([ss,ss,1.])
        s.M=S@Hm@T
        H_,W_=base.shape[:2]; s.out=(W_*ss,H_*ss)
        m=np.full((s.ch,s.cw),255,np.uint8)
        mm=cv2.warpPerspective(m,s.M,s.out,flags=cv2.INTER_LINEAR)
        s.mask=(cv2.resize(mm,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255)[...,None]
    def comp(s,content):
        """content: BGR image of the plane rect at any res (aspect w:h)"""
        c=cv2.resize(content,(s.cw,s.ch),interpolation=cv2.INTER_AREA)
        wc=cv2.warpPerspective(c,s.M,s.out,flags=cv2.INTER_LINEAR)
        wc=cv2.resize(wc,(s.base.shape[1],s.base.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)
        return (s.base*(1-s.mask)+wc*s.mask).clip(0,255).astype(np.uint8)
def writer(path,w,h,fps=30):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-',
        '-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE)

def round_mask(w,h,r,top=False,bottom=True):
    m=np.full((h,w),255,np.uint8)
    for (cx,cy,on) in [(r,r,top),(w-r-1,r,top),(r,h-r-1,bottom),(w-r-1,h-r-1,bottom)]:
        if not on: continue
        x0=0 if cx==r else w-r; y0=0 if cy==r else h-r
        m[y0:y0+r,x0:x0+r]=0
        cv2.circle(m,(cx,cy),r,255,-1,cv2.LINE_AA)
    return m
class Screen2(Screen):
    def __init__(s,base,Hm,x0,y0,w,h,cs=.5,ss=2,radius=0,clipx=None):
        super().__init__(base,Hm,x0,y0,w,h,cs,ss)
        m=round_mask(s.cw,s.ch,int(radius*cs)) if radius else np.full((s.ch,s.cw),255,np.uint8)
        if clipx:
            a=int(max(0,(clipx[0]-x0)*cs)); b=int(min(s.cw,(clipx[1]-x0)*cs)); m[:,:a]=0; m[:,b:]=0
        mm=cv2.warpPerspective(m,s.M,s.out,flags=cv2.INTER_LINEAR)
        H_,W_=base.shape[:2]
        s.mask=(cv2.resize(mm,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255)[...,None]
def touch(img,x,y,age,scale=3):
    """draw Android-style tap indicator; age in s since tap"""
    if age<0 or age>.5: return img
    o=img.copy().astype(np.float32)
    a=min(1,age/.08)*(1-max(0,(age-.2)/.3))
    r=int((20+8*min(1,age/.15))*scale)
    ov=img.copy(); cv2.circle(ov,(int(x*scale),int(y*scale)),r,(255,255,255),-1,cv2.LINE_AA)
    o=o*(1-.45*a)+ov.astype(np.float32)*.45*a
    ov2=o.copy(); cv2.circle(ov2,(int(x*scale),int(y*scale)),r,(60,60,60),max(2,int(1.2*scale)),cv2.LINE_AA)
    o=o*(1-.35*a)+ov2*.35*a
    return o.clip(0,255).astype(np.uint8)
