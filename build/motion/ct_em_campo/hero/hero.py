"""CT em Campo · hero do case — "Duas telas, um relógio".
A página real (desktop e mobile, exportadas do Figma do projeto) num notebook e num celular genéricos.
Os dois contadores saem da tela juntos e correm em sincronia (o mesmo segundo vira nas duas telas, com
rolagem de dígito e um pulso amarelo ligando um ao outro), depois voltam ao lugar.
Valores reais da página: 02d 14h 30m 00s contando para baixo. 1920x1080, 30 fps, loop.
Uso: python3 hero.py OUT.mp4  |  AT=1.0,2.0 python3 hero.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LP=HERE+'/../L/'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/hero.mp4'
W,H,FPS,T=1920,1080,30,12.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.3): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
FB='/root/.fonts/Barlow-Bold.ttf'
def pil2(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); return np.ascontiguousarray(a[...,[2,1,0]]), a[...,3]/255.
def blit(img,tex,cx,cy,s=1.,alpha=1.,shadow=0.,sh_off=14,sh_blur=22):
    bgr,a=tex
    if alpha<=0.004 or s<=0.004: return
    h,w=a.shape
    if s<.7:
        k=max(1,int(.7/s))
        if k>1:
            nw,nh=max(1,w//k),max(1,h//k); bgr=cv2.resize(bgr,(nw,nh),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA); s*=w/nw; h,w=a.shape
    pad=(sh_blur*3+abs(sh_off)+4) if shadow>0 else 4
    hw=w*s/2+pad; hh=h*s/2+pad
    X0,Y0,X1,Y1=int(max(0,cx-hw)),int(max(0,cy-hh)),int(min(W,cx+hw)),int(min(H,cy+hh))
    if X1<=X0 or Y1<=Y0: return
    M=np.float32([[s,0,cx-X0-s*w/2],[0,s,cy-Y0-s*h/2]]); size=(X1-X0,Y1-Y0)
    col=cv2.warpAffine(bgr,M,size,flags=cv2.INTER_LINEAR); al=cv2.warpAffine(a,M,size,flags=cv2.INTER_LINEAR)
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        sh=cv2.GaussianBlur(al,(0,0),max(.5,sh_blur)); sh=cv2.warpAffine(sh,np.float32([[1,0,0],[0,1,sh_off]]),size)
        sa=(sh*shadow*alpha)[...,None]; reg[:]=reg*(1-sa)
    aa=(al*alpha)[...,None]; reg[:]=reg*(1-aa)+col*aa
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],r,fill=255); o=im.copy(); o.putalpha(m); return o
# ---------------- background: campaign green, soft key light, faint pitch stripes, grain
def build_bg():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    base=np.float32([18,46,10])  # BGR of #0A2E12
    img=np.empty((H,W,3),np.float32); img[:]=base
    stripe=((xx//160).astype(int)%2==0); img[stripe]*=1.06
    key=np.exp(-(((xx-900)/900)**2+((yy-430)/560)**2)); img+=key[...,None]*np.float32([30,70,24])
    y2=np.exp(-(((xx-1560)/420)**2+((yy-860)/300)**2)); img+=y2[...,None]*np.float32([0,40,46])*.6
    vig=1-.45*np.clip(np.sqrt(((xx-W/2)/(W*.66))**2+((yy-H/2)/(H*.7))**2),0,1); img*=vig[...,None]
    return img
BGI=build_bg()
# ---------------- devices
DESK=Image.open(LP+'desktop.png').convert('RGB'); MOB=Image.open(LP+'mobile.png').convert('RGB')
LW=1120; LS=LW/1960; LH=int(1225*LS)          # laptop screen shows the 16:10 top of the page
LAP_C=(830,455)
def laptop_body():
    bw,bh=LW+40,LH+40; c=Image.new('RGBA',(bw+180,bh+70),(0,0,0,0)); d=ImageDraw.Draw(c)
    ox=90; d.rounded_rectangle([ox,0,ox+bw-1,bh-1],26,fill=(22,23,25,255)); d.rounded_rectangle([ox+2,2,ox+bw-3,bh-3],24,outline=(78,80,84,255),width=2)
    # base (hinge + deck seen slightly from above)
    d.polygon([(0,bh+6),(bw+180,bh+6),(bw+150,bh+40),(30,bh+40)],fill=(150,152,156,255))
    d.rectangle([0,bh,bw+180,bh+8],fill=(120,122,126,255)); d.rounded_rectangle([ox+bw/2-110,bh+6,ox+bw/2+110,bh+16],5,fill=(96,98,102,255))
    return pil2(c), (c.width,c.height)
LAPT,LAPSZ=laptop_body()
LSCR=pil2(DESK.crop((0,0,1960,1225)).resize((LW,LH),Image.LANCZOS).convert('RGBA'))
PW=396; PK=PW/1080; PHH=int(2340*PK); PH_C=(1530,585)
def mob_view():
    vp=MOB.crop((0,0,1080,2340-237)); st=MOB.crop((0,4395,1080,4632))
    full=Image.new('RGB',(1080,2340),(255,255,255)); full.paste(vp,(0,0)); full.paste(st,(0,2340-237))
    return rounded(full.resize((PW,PHH),Image.LANCZOS).convert('RGBA'),44)
PSCR=pil2(mob_view())
def phone_body():
    w,h=PW+30,PHH+30; c=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,w-1,h-1],58,fill=(16,17,18,255)); d.rounded_rectangle([2,2,w-3,h-3],56,outline=(80,82,86,255),width=3); return pil2(c)
PHONE=phone_body()
# ---------------- countdown faces, redrawn from the page crops with rolling digits
def secs(n): return ((2*24+14)*60+30)*60-n
def fields(n):
    tot=secs(n); dd,r=divmod(tot,86400); hh,r=divmod(r,3600); mm,ss=divmod(r,60); return ['%02d'%dd,'%02d'%hh,'%02d'%mm,'%02d'%ss]
class Face:
    def __init__(s,img,box,cap_top,cap_bot,x0,x1):
        s.crop=img.crop(box).convert('RGBA'); a=np.asarray(s.crop).astype(np.float32)
        col=a[:,12:20].mean(1); band0,band1=cap_top-14,cap_bot+16
        a[band0:band1,x0-14:x1+24]=col[band0:band1,None,:]; s.base=Image.fromarray(a.astype(np.uint8))
        s.b0,s.b1=band0,band1
        # fit font so the cap height and the span match the page
        cap=cap_bot-cap_top; fs=int(round(cap/0.72)); s.fb=ImageFont.truetype(FB,fs); s.fu=ImageFont.truetype(FB,int(fs*.7))
        s.gap=fs*.22; s.top=cap_top-s.fb.getbbox('0')[1]; s.x0=x0
        w=s.layout(['02','14','30','00'])[-1]; s.k=(x1-x0)/w
        s.fb=ImageFont.truetype(FB,int(fs*s.k)); s.fu=ImageFont.truetype(FB,int(fs*.7*s.k)); s.gap*=s.k; s.top=cap_top-s.fb.getbbox('0')[1]
        s.uoff=(s.fb.getbbox('0')[3]-s.fu.getbbox('d')[3])
    def layout(s,f):
        d=ImageDraw.Draw(Image.new('L',(1,1))); x=0; pos=[]
        for i,n in enumerate(f):
            pos.append(x); x+=d.textlength(n,font=s.fb); x+=d.textlength('dhms'[i],font=s.fu)
            if i<3: x+=s.gap*2+d.textlength(':',font=s.fu)
        return pos,x
    def render(s,n,roll=1.):
        c=s.base.copy(); f_new=fields(n); f_old=fields(max(0,n-1)) if n>0 else f_new
        d=ImageDraw.Draw(c); x=s.x0; g=(255,255,255,255); u_=(176,176,176,255)
        hcap=s.b1-s.b0
        for i in range(4):
            for j in range(2):
                ch_new=f_new[i][j]; ch_old=f_old[i][j]; w=d.textlength(ch_new,font=s.fb)
                if ch_new!=ch_old and roll<1:
                    e=eout(roll); lay=Image.new('RGBA',c.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
                    dl.text((x,s.top-e*hcap),ch_old,font=s.fb,fill=g); dl.text((x,s.top+(1-e)*hcap),ch_new,font=s.fb,fill=g)
                    m=Image.new('L',c.size,0); ImageDraw.Draw(m).rectangle([0,s.b0,c.width,s.b1],fill=255)
                    la=np.minimum(np.asarray(lay.getchannel('A')),np.asarray(m)); lay.putalpha(Image.fromarray(la)); c.alpha_composite(lay)
                else: d.text((x,s.top),ch_new,font=s.fb,fill=g)
                x+=w
            d.text((x,s.top+s.uoff),'dhms'[i],font=s.fu,fill=u_); x+=d.textlength('dhms'[i],font=s.fu)
            if i<3: x+=s.gap; d.text((x,s.top+s.uoff*.45),':',font=s.fu,fill=u_); x+=d.textlength(':',font=s.fu)+s.gap
        return c
DF=Face(DESK,(1093,538,1790,674),73,111,111,587)
MF=Face(MOB,(48,1798,1032,2071),155,223,83,902)
# face positions on screen
def desk_face_pos():
    x=LAP_C[0]-LW/2+(1093+1790)/2*LS; y=LAP_C[1]-LH/2+(538+674)/2*LS; return x,y,LS
def mob_face_pos():
    x=PH_C[0]-PW/2+(48+1032)/2*PK; y=PH_C[1]-PHH/2+(1798+2071)/2*PK; return x,y,PK
# ---------------- timeline
LIFT=(0.8,1.35); SETTLE=(10.55,11.1); T0=1.55; NT=9   # ticks at 1.55, 2.55 ... 9.55
def tick_state(t):
    if t<T0: return 0,1.
    k=min(NT,int(t-T0)+1); r=seg(t,T0+(k-1),T0+(k-1)+.24); return k,r
def frame(t):
    t=t%T; img=BGI.copy()
    # gentle camera: slow push centred between the two devices
    z=lerp(1.0,1.045,sm(t/T*2) if t<T/2 else sm((T-t)/T*2))
    lift=ob(seg(t,*LIFT))*(1-sm(seg(t,*SETTLE)))
    # laptop + screen
    lx=LAP_C[0]; ly=LAP_C[1]
    blit(img,LAPT,lx,ly+(LAPSZ[1]-LH-40)/2-2,1.,shadow=.55,sh_off=30,sh_blur=40)
    blit(img,LSCR,lx,ly,1.)
    blit(img,PHONE,*PH_C,1.,shadow=.6,sh_off=30,sh_blur=40)
    blit(img,PSCR,*PH_C,1.)
    n,roll=tick_state(t)
    # seam: from the last tick back to the start value, crossfaded while both faces sit in the page
    seam=sm(seg(t,11.45,11.95))
    for F_,pos,lk,ly_ in ((DF,desk_face_pos(),1.1,14),(MF,mob_face_pos(),1.2,18)):
        x,y,s=pos
        k=lift
        if k>0.01:   # the socket left in the page
            hole=Image.new('RGBA',F_.crop.size,(0,0,0,0)); ImageDraw.Draw(hole).rounded_rectangle([0,0,F_.crop.width-1,F_.crop.height-1],int(F_.crop.height*.12),fill=(10,12,14,255))
            blit(img,pil2(hole),x,y,s,alpha=min(1,k*3))
        sc=s*lerp(1,lk,k); yy=y-lerp(0,ly_,k)
        face=pil2(rounded(F_.render(n,roll),int(F_.crop.height*.12)))
        blit(img,face,x,yy,sc,alpha=1-seam,shadow=.55*min(1,k),sh_off=lerp(2,28,k),sh_blur=lerp(3,26,k))
        if seam>0: blit(img,pil2(rounded(F_.render(0),int(F_.crop.height*.12))),x,yy,sc,alpha=seam)
    # sync pulse: on every tick a yellow light travels from the laptop clock to the phone clock
    if T0<=t<SETTLE[0] and lift>.5:
        k=int(t-T0); u=seg(t,T0+k-.02,T0+k+.34)
        if 0<u<1:
            ax,ay,_=desk_face_pos(); bx,by,_=mob_face_pos(); ay-=14*lift; by-=18*lift
            ax+=DF.crop.width*LS*1.1/2; bx-=MF.crop.width*PK*1.2/2
            cx_,cy_=(ax+bx)/2,min(ay,by)-60
            ts=np.linspace(0,1,60); P=[((1-v)**2*ax+2*(1-v)*v*cx_+v*v*bx,(1-v)**2*ay+2*(1-v)*v*cy_+v*v*by) for v in ts]
            m=np.zeros((H,W),np.float32)
            head=eout(u); tail=max(0,head-.35)
            seg_pts=[p for v,p in zip(ts,P) if tail<=v<=head]
            if len(seg_pts)>1: cv2.polylines(m,[np.int32(np.array(seg_pts)*16)],False,1.,3,cv2.LINE_AA,shift=4)
            m=cv2.GaussianBlur(m,(0,0),1.2)*(1-sm(seg(u,.75,1)))
            img[:]=img*(1-m[...,None])+np.float32([0,238,255])*m[...,None]
    if z!=1.0:
        M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]); img=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return img+np.random.default_rng(int(t*FPS)).normal(0,1.6,(H,W))[...,None]
if __name__=='__main__':
    at_=os.environ.get('AT')
    if at_:
        os.makedirs(OUT,exist_ok=True)
        for tt in at_.split(','): cv2.imwrite(OUT+'/h_%s.png'%tt,frame(float(tt)).clip(0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(round(T*FPS))): p.stdin.write(frame(i/FPS).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
