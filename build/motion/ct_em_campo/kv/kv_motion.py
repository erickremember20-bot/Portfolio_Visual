"""CT em Campo · seção KV / fundação — "A bandeira sobe".
A mesma composição da imagem estática do case (KV à esquerda, assinatura e elementos da página à direita),
agora montada em movimento. Todas as camadas são reais (KV final da página Projeto do Figma, lockup
CT OFERTAS × netshoes, selo, bloco de destaque e ícone da biblioteca do projeto).
  0.0  três molduras vazias no azul-noite da página
  0.3  o vento entra pela esquerda e a bandeira do KV se desenrola (ondulação que assenta)
  1.1  o card da assinatura enche de azul; CT OFERTAS e netshoes chegam dos lados; o × carimba
  2.2  o selo SELEÇÃO desce e assenta, o check acende, o texto se escreve linha a linha, a bola do ícone gira
  4.3  respiro: câmera aproxima devagar da bola, um brilho passa pela assinatura
  7.3  tudo sai na ordem inversa e a bandeira é levada pelo vento: primeiro quadro de novo
1920x1080, 30 fps, 9 s, loop.  Uso: python3 kv_motion.py OUT.mp4  |  AT=1,2 python3 kv_motion.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); CT=HERE+'/..'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/kv.mp4'
W,H,FPS,T=1920,1080,30,9.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.3): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def ein(u): u=clamp(u); return u**3
def lerp(a,b,u): return a+(b-a)*u
BGR=lambda r,g,b: np.float32([b,g,r])
NAVY=BGR(11,32,83); CARD=BGR(4,16,52); EDGE=BGR(11,27,85); BLUE=BGR(0,57,255); YEL=BGR(255,238,0)
# ------------------------------------------------------------------ layout (same arrangement as the static section image)
KVR=(72,190,1220,700); LKR=(1332,190,516,270); ELR=(1332,500,516,390); RAD=28
# ------------------------------------------------------------------ background: page navy with soft light, grain
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
BG=np.empty((H,W,3),np.float32); BG[:]=BGR(8,24,66)
BG+=np.exp(-(((xx-500)/900)**2+((yy-200)/600)**2))[...,None]*BGR(6,20,40)
BG+=np.exp(-(((xx-1600)/700)**2+((yy-900)/500)**2))[...,None]*BGR(0,8,30)
BG*=(1-.35*np.clip(np.sqrt(((xx-W/2)/(W*.7))**2+((yy-H/2)/(H*.75))**2),0,1))[...,None]
def rr_mask(w,h,r,ss=4):
    m=Image.new('L',(w*ss,h*ss),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*ss-1,h*ss-1],r*ss,fill=255)
    return np.asarray(m.resize((w,h),Image.LANCZOS)).astype(np.float32)/255.
MK={k:rr_mask(r[2],r[3],RAD) for k,r in (('kv',KVR),('lk',LKR),('el',ELR))}
def card_frame(img,r,m,fill,a=1.):
    x,y,w,h=r; reg=img[y:y+h,x:x+w]
    edge=np.clip(m-cv2.erode(m,np.ones((5,5),np.uint8)),0,1)
    # shadow
    sh=cv2.GaussianBlur(np.pad(m,40),(0,0),22)
    Y0,X0=y-40+18,x-40; img[Y0:Y0+h+80,X0:X0+w+80]*=(1-.35*a*sh)[...,None]
    reg[:]=reg*(1-m[...,None]*a)+fill*m[...,None]*a
    reg[:]=reg*(1-edge[...,None]*a)+EDGE*1.4*edge[...,None]*a
# ------------------------------------------------------------------ layers
def lay(path):
    im=Image.open(path).convert('RGBA'); a=np.asarray(im).astype(np.float32); al=a[...,3:4]/255.
    return np.ascontiguousarray(a[...,[2,1,0]]*al), np.ascontiguousarray(al[...,0])
def blit(img,L,cx,cy,s=1.,alpha=1.,rot=0.,shadow=0.,sh_off=12,clip=None):
    col,a=L
    if alpha<=.003 or s<=.003: return
    h,w=a.shape
    if s<.7:
        k=max(1,int(.7/s))
        if k>1: nw,nh=max(1,w//k),max(1,h//k); col=cv2.resize(col,(nw,nh),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA); s*=w/nw; h,w=a.shape
    pad=int(math.hypot(w,h)*s/2)+60
    X0,Y0,X1,Y1=int(max(0,cx-pad)),int(max(0,cy-pad)),int(min(W,cx+pad)),int(min(H,cy+pad))
    R=cv2.getRotationMatrix2D((w/2,h/2),rot,s); R[0,2]+=cx-X0-w/2; R[1,2]+=cy-Y0-h/2; size=(X1-X0,Y1-Y0)
    cc=cv2.warpAffine(col,R,size,flags=cv2.INTER_LINEAR); aa=cv2.warpAffine(a,R,size,flags=cv2.INTER_LINEAR)
    if clip is not None: c_=clip[Y0:Y1,X0:X1]; aa=aa*c_; cc=cc*c_[...,None]
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        sh=cv2.GaussianBlur(aa,(0,0),10+14*shadow); sh=cv2.warpAffine(sh,np.float32([[1,0,0],[0,1,sh_off*(1+shadow)]]),size)
        reg*=(1-sh*.5*shadow*alpha)[...,None]
    reg[:]=reg*(1-(aa*alpha)[...,None])+cc*alpha
# KV: final image (Figma file CT_em_Campo, page Projeto), cropped to the card around the ball
KV=cv2.imread(CT+'/ai/L/kv1_bola.jpg').astype(np.float32)      # 2459x1372
BALL=(1010/2459,  1020/1372)     # approximate ball centre in the KV (fraction), used as the camera target
LOCK=Image.open(CT+'/L/lockup.png').convert('RGBA')               # CT OFERTAS × netshoes
LK_PARTS={'ct':LOCK.crop((0,0,700,212)),'x':LOCK.crop((830,0,968,212)),'ns':LOCK.crop((1080,0,1799,212))}
LKS=(LKR[2]-2*48)/1799
def part(im,s):
    im=im.resize((max(1,int(im.width*s*2)),max(1,int(im.height*s*2))),Image.LANCZOS)   # 2x, blitted at .5
    a=np.asarray(im).astype(np.float32); al=a[...,3:4]/255.
    return np.ascontiguousarray(a[...,[2,1,0]]*al), np.ascontiguousarray(al[...,0])
LKL={k:part(v,LKS) for k,v in LK_PARTS.items()}
LKX={'ct':700/2,'x':(830+968)/2,'ns':(1080+1799)/2}
BADGE=lay(CT+'/ds/L/badge.png'); FEAT=Image.open(CT+'/ds/L/feature.png').convert('RGBA'); THUMB=Image.open(CT+'/ds/L/thumb.png').convert('RGBA')
FS=0.32
FEATL=part(FEAT,FS)
fa=np.asarray(FEAT)[...,3]>0; rows=np.where(fa.any(1))[0]; brk=np.where(np.diff(rows)>8)[0]
LINES=[(rows[0] if i==0 else rows[brk[i-1]+1], rows[b] if i<len(brk) else rows[-1]) for i,b in enumerate(list(brk)+[None])]
# thumb: tile + ball icon split so only the icon spins
ta=np.asarray(THUMB).copy(); tile=ta.copy(); ic=ta.copy()
yy_t,xx_t=np.ogrid[0:ta.shape[0],0:ta.shape[1]]; disk=((xx_t-272)**2+(yy_t-272)**2)<=150**2
tilecol=ta[60,272,:3]; tile[disk,:3]=tilecol; ic[~disk,3]=0
TILE=part(Image.fromarray(tile),.20); ICON=part(Image.fromarray(ic),.20)
# ------------------------------------------------------------------ KV with wind/fabric ripple
KH,KW=KV.shape[:2]
def kv_view(t):
    x,y,w,h=KVR
    z=lerp(1.0,1.045,sm(seg(t,0.6,7.6)))
    base=max(w/KW,h/KH)*1.02*z
    fx,fy=BALL; cx=lerp(KW*.5,KW*fx,.55); cy=lerp(KH*.5,KH*fy,.12)
    M=np.float32([[base,0,w/2-cx*base],[0,base,h/2-cy*base]])
    # fabric ripple: travelling wave whose amplitude settles after the flag enters / grows when it leaves
    amp=6*(1-sm(seg(t,1.0,2.6)))+7*sm(seg(t,7.4,8.4))
    if amp>.05:
        gy,gx=np.mgrid[0:h,0:w].astype(np.float32)
        ph=t*7.0
        dx=amp*np.sin(gy/55-ph)*(0.4+0.6*gx/w); dy=amp*.8*np.sin(gx/70-ph*1.2)
        Mi=cv2.invertAffineTransform(M)
        mx=Mi[0,0]*(gx+dx)+Mi[0,2]; my=Mi[1,1]*(gy+dy)+Mi[1,2]
        out=cv2.remap(KV,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        # shading of the folds
        out*= (1+ .045*amp/6*np.sin(gy/55-ph+1.2))[...,None]
    else:
        out=cv2.warpAffine(KV,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
        if z>1.03: out=cv2.addWeighted(out,1.25,cv2.GaussianBlur(out,(0,0),1.2),-.25,0)
    return out
def wind_mask(t,w,h,a,b,out=False):
    """soft wavy front sweeping left->right (in) or left->right taking it away (out)"""
    u=sm(seg(t,a,b)); gy=np.arange(h,dtype=np.float32)[:,None]; gx=np.arange(w,dtype=np.float32)[None,:]
    front=lerp(-160,w+160,u)+38*np.sin(gy/60+t*5)
    m=np.clip((front-gx)/120,0,1)
    return (1-m) if out else m
# ------------------------------------------------------------------ frame
def render(t):
    img=BG.copy()
    # card frames (always present: the empty state is the first and the last frame)
    card_frame(img,KVR,MK['kv'],CARD); card_frame(img,LKR,MK['lk'],CARD); card_frame(img,ELR,MK['el'],CARD)
    # --- KV
    if 0.3<t<8.6:
        x,y,w,h=KVR; v=kv_view(t)
        m=wind_mask(t,w,h,0.3,1.7)*wind_mask(t,w,h,7.3,8.5,out=True)*MK['kv']
        reg=img[y:y+h,x:x+w]; reg[:]=reg*(1-m[...,None])+v*m[...,None]
    # --- lockup card: blue floods from the centre, logos arrive, the × stamps
    x,y,w,h=LKR; cxL,cyL=x+w/2,y+h/2
    fl=eout(seg(t,1.1,1.5))*(1-sm(seg(t,7.7,8.15)))
    if fl>0:
        gy,gx=np.ogrid[0:h,0:w]; R=fl*math.hypot(w,h)/2*1.05
        m=np.clip(R-np.sqrt((gx-w/2)**2+(gy-h/2)**2),0,1)*MK['lk']
        img[y:y+h,x:x+w]=img[y:y+h,x:x+w]*(1-m[...,None])+BLUE*m[...,None]
        clip=np.zeros((H,W),np.float32); clip[y:y+h,x:x+w]=MK['lk']
        ox=x+48
        for k,(a0,dirx) in (('ct',(1.45,-1)),('ns',(1.55,1))):
            u=eout(seg(t,a0,a0+.5)); o=sm(seg(t,7.35 if k=='ns' else 7.45,7.85 if k=='ns' else 7.95))
            cx=ox+LKX[k]*LKS+dirx*(1-u)*260+dirx*o*260
            blit(img,LKL[k],cx,cyL,.5,alpha=min(1,u*1.6)*(1-o),clip=clip)
        us=seg(t,2.0,2.35); o=sm(seg(t,7.3,7.6))
        if us>0:
            s=lerp(2.4,1,ob(us,1.6))
            blit(img,LKL['x'],ox+LKX['x']*LKS,cyL,.5*s,alpha=min(1,us*3)*(1-o))
            if us<1:
                lay_=np.zeros_like(img); cv2.circle(lay_,(int(ox+LKX['x']*LKS),int(cyL)),int(20+90*eout(us)),YEL.tolist(),3,cv2.LINE_AA)
                img+=lay_*(1-us)
        # sheen across the card during the hold
        sh=seg(t,5.2,6.0)
        if 0<sh<1:
            gx=np.arange(w,dtype=np.float32)[None,:]; gy=np.arange(h,dtype=np.float32)[:,None]
            band=np.exp(-((gx+gy*.5-lerp(-200,w+300,sm(sh)))/60)**2)*MK['lk']
            img[y:y+h,x:x+w]+=band[...,None]*55
    # --- page elements: badge lands, check + text write in, tile pops and the ball icon spins
    x,y,w,h=ELR; cyE=y+24+52
    bx=x+36+50; bu=seg(t,2.2,2.75); bo=sm(seg(t,7.1,7.5))
    if bu>0:
        lift=1-ob(bu,1.5)
        blit(img,BADGE,bx,cyE-lift*40+bo*30,.152*(1+.25*lift),alpha=min(1,bu*2.5)*(1-bo),shadow=max(0,lift)*1.2+.15)
    fw,fh=FEATL[1].shape[1]*.5,FEATL[1].shape[0]*.5; fx0=x+36; fyc=y+h-26-fh/2
    fo=sm(seg(t,7.0,7.4))
    if t>2.55 and fo<1:
        col,a=FEATL; a2=a.copy()
        for i,(r0,r1) in enumerate(LINES):
            u=sm(seg(t,2.6+i*.17,2.95+i*.17))
            R0,R1=int(r0*FS*2)-2,int(r1*FS*2)+3
            cutx=int(lerp(0,a.shape[1],u)) if i>0 else (a.shape[1] if u>0 else 0)
            a2[R0:R1,cutx:]=0
        # check icon (line 0 region, left): pops with overshoot
        blit(img,(col*(a2/np.maximum(a,1e-6))[...,None],a2),fx0+fw/2,fyc+fo*24,.5,alpha=1-fo)
    tx=x+w-36-54; tu=seg(t,3.3,3.75); to=sm(seg(t,6.9,7.3))
    if tu>0:
        s=ob(tu,1.4)
        blit(img,TILE,tx,cyE+to*30,.5*s,alpha=min(1,tu*2)*(1-to),shadow=.3)
        spin=-360*eout(seg(t,3.45,4.4))
        blit(img,ICON,tx,cyE+to*30,.5*s,alpha=min(1,tu*2)*(1-to),rot=spin)
    rng=np.random.default_rng(int(round(t*FPS))%int(T*FPS)); img+=rng.normal(0,2.6,(H,W,1)).astype(np.float32)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    AT=os.environ.get('AT')
    if AT:
        os.makedirs(OUT,exist_ok=True)
        for s in AT.split(','): cv2.imwrite(OUT+'/f_%05.2f.png'%float(s),render(float(s)))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): p.stdin.write(render(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
