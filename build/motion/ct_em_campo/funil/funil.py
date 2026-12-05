"""CT em Campo · funil — "Cada toque abre a próxima porta".
Três celulares lado a lado, apagados: o caminho real de quem comprou.
  0.0  visão geral: três telas apagadas (story, comunidade no WhatsApp, página exclusiva)
  0.5  a câmera entra no primeiro; o story acende em íris
  2.0  o toque em "Entrar no Grupo VIP" (o botão sobe); o toque vira um rastro amarelo
  2.3  o rastro leva a câmera até o segundo celular; a comunidade acende a partir do ponto onde o rastro pousa
  3.9  chega a oferta real no grupo (card + texto com cupom e link)
  4.9  toque no link; o rastro segue para o terceiro celular
  6.2  a página exclusiva acende de onde o rastro pousou; o contador real corre (02d 14h 30m 00s)
  7.5  toque em COMPRAR AGORA (estado pressionado do componente)
  8.0  a câmera abre: o caminho inteiro desenhado, um pulso de luz corre do story até a compra
 10.0  as telas apagam na ordem inversa e o rastro recolhe: primeiro quadro de novo
Telas reais exportadas do Figma do projeto. 1920x1080, 30 fps, 11 s, loop.
Uso: python3 funil.py OUT.mp4  |  AT=1.0,2.0 python3 funil.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LP=HERE+'/../L/'
sys.path.insert(0,HERE+'/../hero'); _argv=sys.argv; sys.argv=[_argv[0]]
import hero as HR          # countdown face (odometer digits fitted to the real page)
sys.argv=_argv
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/funil.mp4'
W,H,FPS,T=1920,1080,30,11.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.3): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
YEL=np.float32([0,238,255])      # BGR #FFEE00
def FB(sz,st='Bold'): return ImageFont.truetype('/root/.fonts/Barlow-%s.ttf'%st,sz)
# ------------------------------------------------------------------ world layout
SW,SH=1080,2340                    # phone screen texture
PWW=460; KS=PWW/SW; PHW=PWW*SH/SW  # world size of the screen
PX=[-1250,0,1250]; PY=0
def s2w(i,x,y): return PX[i]-PWW/2+x*KS, PY-PHW/2+y*KS
TAP1=(540,210+1697)                # "Entrar no Grupo VIP" (story1 white pill rows 1644-1751)
MSG_S=964/1340; MSG_Y=2340-int(2216*MSG_S)-230
TAP2=(58+(280+1115)/2*MSG_S, MSG_Y+2075*MSG_S)    # the link line of the real message
TAP3=((483+1030)/2, 2340-237+(4513-4395))         # COMPRAR AGORA, sticky bar
LAND2=(540,1300); LAND3=(540,1150)
# ------------------------------------------------------------------ camera
OV=(0,0,.56); F1=(PX[0],0,.93); F2=(PX[1],0,.93); F3=(PX[2],0,.93)
CAM=[(0.0,)+OV,(0.5,)+OV,(1.45,)+F1,(2.25,)+F1,(3.35,)+F2,(5.0,)+F2,(6.15,)+F3,(7.9,)+F3,(8.95,)+OV,(11.0,)+OV]
def cam(t):
    for i in range(len(CAM)-1):
        a,b=CAM[i],CAM[i+1]
        if a[0]<=t<=b[0]:
            u=sm((t-a[0])/(b[0]-a[0]))
            return lerp(a[1],b[1],u),lerp(a[2],b[2],u),math.exp(lerp(math.log(a[3]),math.log(b[3]),u))
    return CAM[-1][1:]
def M_of(c): cx,cy,z=c; return np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
def w2s(c,x,y): cx,cy,z=c; return W/2+(x-cx)*z, H/2+(y-cy)*z
# ------------------------------------------------------------------ world background (campaign green, pitch stripes)
WX0,WY0,WWD,WHT=-3000,-1500,6000,3000
def build_bg():
    yy,xx=np.mgrid[0:WHT,0:WWD].astype(np.float32); xx+=WX0; yy+=WY0
    img=np.empty((WHT,WWD,3),np.float32); img[:]=np.float32([16,40,9])
    img[((np.floor((xx+6000)/200)).astype(int)%2==0)]*=1.07
    for (kx,ky,r,c) in [(0,-150,2000,(26,64,20)),(-1250,-80,700,(10,30,30)),(1250,-80,700,(0,30,34))]:
        g=np.exp(-(((xx-kx)/r)**2+((yy-ky)/(r*.7))**2)); img+=g[...,None]*np.float32(c)
    return np.clip(img,0,255).astype(np.uint8)
BGW=build_bg()
def bg_screen(c):
    cx,cy,z=c; M=np.float32([[z,0,W/2-(cx-WX0)*z],[0,z,H/2-(cy-WY0)*z]])
    return cv2.warpAffine(BGW,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
yy_,xx_=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.42*np.clip(np.sqrt(((xx_-W/2)/(W*.68))**2+((yy_-H/2)/(H*.72))**2),0,1))[...,None]
# ------------------------------------------------------------------ blitting (premultiplied float layers)
def to_layer(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); al=a[...,3:4]/255.
    return np.ascontiguousarray(a[...,[2,1,0]]*al), np.ascontiguousarray(al[...,0])
def wblit(img,lay,wx,wy,ww,c,alpha=1.,shadow=0.):
    col,a=lay
    if alpha<=.003: return
    h,w=a.shape; cx,cy,z=c; s=ww/w*z
    sx,sy=w2s(c,wx,wy)
    if s<.75:
        k=max(1,int(.75/s))
        if k>1:
            nw,nh=max(1,w//k),max(1,h//k); col=cv2.resize(col,(nw,nh),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA); s*=w/nw; h,w=a.shape
    pad=(90*z if shadow else 4)
    X0,Y0,X1,Y1=int(max(0,sx-w*s/2-pad)),int(max(0,sy-h*s/2-pad)),int(min(W,sx+w*s/2+pad)),int(min(H,sy+h*s/2+pad))
    if X1<=X0 or Y1<=Y0: return
    M=np.float32([[s,0,sx-X0-s*w/2],[0,s,sy-Y0-s*h/2]]); size=(X1-X0,Y1-Y0)
    cc=cv2.warpAffine(col,M,size,flags=cv2.INTER_LINEAR); aa=cv2.warpAffine(a,M,size,flags=cv2.INTER_LINEAR)
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        sh=cv2.GaussianBlur(aa,(0,0),max(1.,30*z)); sh=cv2.warpAffine(sh,np.float32([[1,0,0],[0,1,22*z]]),size)
        reg*=(1-sh*shadow*alpha)[...,None]
    reg[:]=reg*(1-(aa*alpha)[...,None])+cc*alpha
def rmask(w,h,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return m
# ------------------------------------------------------------------ phone body + screens (1080x2340 textures)
def phone_body():
    b=36; c=Image.new('RGBA',(SW+2*b,SH+2*b),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,c.width-1,c.height-1],150,fill=(16,17,18,255)); d.rounded_rectangle([4,4,c.width-5,c.height-5],146,outline=(78,80,84,255),width=6)
    return to_layer(c), (SW+2*b)*KS
BODY,BODY_W=phone_body()
SMASK=np.asarray(rmask(SW,SH,118)).astype(np.float32)/255.
def ld(n): return Image.open(LP+n+'.png').convert('RGBA')
def scr_story(lift=0.):
    c=Image.new('RGBA',(SW,SH),(0,0,0,255)); st=ld('story1'); c.alpha_composite(st,(0,210))
    d=ImageDraw.Draw(c)
    for k in range(3):   # generic story progress bars
        x0=40+k*340; d.rounded_rectangle([x0,150,x0+320,158],4,fill=(255,255,255,235 if k==0 else 90))
    if lift>0:   # the button lifts off the story when touched
        pill=st.crop((150,1620,930,1775)); s=1+.08*lift; pw,ph=int(pill.width*s),int(pill.height*s)
        sh=Image.new('RGBA',(pw+80,ph+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,52,40+pw,52+ph],ph//2,fill=(0,0,0,int(140*lift)))
        from PIL import ImageFilter; sh=sh.filter(ImageFilter.GaussianBlur(18*lift+1))
        cx,cy=540,210+1697-int(14*lift)
        c.alpha_composite(sh,(cx-pw//2-40,cy-ph//2-40)); c.alpha_composite(pill.resize((pw,ph),Image.LANCZOS),(cx-pw//2,cy-ph//2))
    return c
LOGO=ld('logo').crop((0,0,502,502))
CHAT3=ld('chat3')
def scr_chat(msg_u,link=0.):
    c=Image.new('RGBA',(SW,SH),(11,20,26,255)); d=ImageDraw.Draw(c)
    d.rectangle([0,0,SW,270],fill=(31,44,52,255))
    c.alpha_composite(LOGO.resize((120,120),Image.LANCZOS),(40,120))
    d.text((190,124),'Canaltech Ofertas',font=FB(54),fill=(240,240,240,255))
    d.text((190,190),'comunidade · 400 mil+ membros',font=FB(40,'Regular'),fill=(160,175,180,255))
    if msg_u>0:
        m=CHAT3.resize((964,int(2216*MSG_S)),Image.LANCZOS)
        mk=rmask(m.width,m.height,34); a=np.asarray(m).copy(); a[...,3]=np.minimum(a[...,3],np.asarray(mk)); m=Image.fromarray(a)
        if link>0:   # touched link: the line highlights
            hl=Image.new('RGBA',m.size,(0,0,0,0)); ImageDraw.Draw(hl).rounded_rectangle([int(150*MSG_S),int(2030*MSG_S),int(1140*MSG_S),int(2120*MSG_S)],14,fill=(83,189,235,int(70*link)))
            m.alpha_composite(hl)
        e=eout(msg_u); y=int(lerp(SH-200,MSG_Y,e)); s=lerp(.94,1,e)
        mm=m.resize((int(m.width*s),int(m.height*s)),Image.LANCZOS)
        a=np.asarray(mm).copy(); a[...,3]=(a[...,3]*min(1,msg_u*2.2)).astype(np.uint8)
        c.alpha_composite(Image.fromarray(a),(int(58+(964-mm.width)/2),y))
    d.rounded_rectangle([40,SH-176,SW-40,SH-60],58,fill=(31,44,52,255))
    d.text((100,SH-146),'Mensagem',font=FB(44,'Regular'),fill=(130,145,150,255))
    return c
MOB=ld('mobile')
PAGE=Image.new('RGBA',(SW,SH),(255,255,255,255)); PAGE.alpha_composite(MOB.crop((0,0,1080,SH-237)),(0,0)); PAGE.alpha_composite(MOB.crop((0,4395,1080,4632)),(0,SH-237))
def scr_page(t,press=0.):
    c=PAGE.copy()
    n,roll=0,1.
    for k,tk in enumerate([6.75,7.75,8.75,9.75]):
        if t>=tk: n=k+1; roll=seg(t,tk,tk+.24)
    if n>0: c.alpha_composite(HR.MF.render(n,roll),(48,1798))
    if press>0:   # pressed variant: the green darkens, as in the component set
        a=np.asarray(c).astype(np.float32); y0,y1,x0,x1=SH-237+35,SH-237+202,483,1032
        reg=a[y0:y1,x0:x1]; g=(reg[...,1]>100)&(reg[...,0]<60); reg[g,:3]*=(1-.32*press); a[y0:y1,x0:x1]=reg; c=Image.fromarray(a.astype(np.uint8))
    return c
def iris(tex,u,ox,oy):
    """reveal the screen texture in a growing circle from (ox,oy)"""
    if u>=1: return tex
    a=np.asarray(tex).copy(); R=eout(u)*math.hypot(max(ox,SW-ox),max(oy,SH-oy))*1.02
    yy,xx=np.ogrid[0:SH,0:SW]; m=np.clip(R-np.sqrt((xx-ox)**2+(yy-oy)**2),0,1)*(1 if u>0 else 0)
    a[...,3]=(a[...,3]*m).astype(np.uint8)
    out=Image.new('RGBA',(SW,SH),(8,9,10,255)); out.alpha_composite(Image.fromarray(a)); return out
OFF=Image.new('RGBA',(SW,SH),(8,9,10,255))
def screen_layer(tex):
    a=np.asarray(tex).astype(np.float32); al=(a[...,3]/255.)*SMASK
    return np.ascontiguousarray(a[...,[2,1,0]]*al[...,None]), np.ascontiguousarray(al)
# ------------------------------------------------------------------ trail: world path through the three touches
def bez(p0,p1,p2,n):
    u=np.linspace(0,1,n)[:,None]; return (1-u)**2*np.array(p0)+2*(1-u)*u*np.array(p1)+u*u*np.array(p2)
P1=s2w(0,*TAP1); L2=s2w(1,*LAND2); P2=s2w(1,*TAP2); L3=s2w(2,*LAND3); P3=s2w(2,*TAP3)
SEGS=[bez(P1,((P1[0]+L2[0])/2,-760),L2,140), bez(L2,(L2[0]+60,(L2[1]+P2[1])/2),P2,40),
      bez(P2,((P2[0]+L3[0])/2,-760),L3,140), bez(L3,(L3[0]+200,(L3[1]+P3[1])/2),P3,40)]
SEGT=[(2.25,3.35),(4.45,4.9),(5.0,6.15),(6.95,7.5)]
PATH=np.concatenate(SEGS); NS=[len(s) for s in SEGS]
def trail_upto(t):
    """number of path points drawn and the head position"""
    n=0; head=None
    for s,(a,b),L in zip(SEGS,SEGT,NS):
        u=sm(seg(t,a,b))
        if u<=0: break
        k=max(1,int(u*(L-1))+1); n+=k; head=s[k-1]
        if u<1: break
    return n,head
RESET=(10.0,10.9)
def draw_trail(img,c,t):
    n,head=trail_upto(t)
    r=sm(seg(t,RESET[0]-.05,RESET[1]))
    n0=0; n=int(n*(1-r))          # retracts from the end, in step with the screens switching off (3 -> 2 -> 1)
    if n<2: return None
    z=c[2]; pts=np.array([w2s(c,*p) for p in PATH[n0:n]],np.float32)
    lay=np.zeros_like(img)
    cv2.polylines(lay,[np.int32(np.round(pts*8))],False,YEL.tolist(),max(2,int(7*z)),cv2.LINE_AA,shift=3)
    # over a screen the trail steps back (the UI stays readable); between phones it is full strength
    ins=np.zeros((H,W),np.float32)
    for i in range(3):
        x0,y0=w2s(c,PX[i]-PWW/2,PY-PHW/2); x1,y1=w2s(c,PX[i]+PWW/2,PY+PHW/2)
        cv2.rectangle(ins,(int(x0),int(y0)),(int(x1),int(y1)),1.,-1)
    ins=cv2.GaussianBlur(ins,(0,0),6)
    k_=(1-.62*ins)[...,None]; lay*=k_
    glow=cv2.GaussianBlur(lay,(0,0),max(2,14*z))
    img+=glow*.75; a=lay[...,1:2]/238.; img[:]=img*(1-a*.92)+lay*.92
    # light pulse travelling the whole path once the camera opens
    pu=seg(t,8.95,9.85)
    if 0<pu<1:
        k=int(pu*(len(PATH)-1)); seg_=pts[max(0,k-30-n0):max(0,k-n0)]
        if len(seg_)>1:
            l2=np.zeros_like(img); cv2.polylines(l2,[np.int32(np.round(seg_*8))],False,(255,255,255),max(3,int(10*z)),cv2.LINE_AA,shift=3)
            img+=cv2.GaussianBlur(l2,(0,0),10*z)*.9+l2*.5
    return head
def touch(img,c,x,y,u_in,press,ripple):
    """the finger: soft white disc; press shrinks it; ripple ring expands"""
    if u_in<=0: return
    z=c[2]; X,Y=w2s(c,x,y); r=(34-10*press)*z*lerp(1.6,1,eout(u_in))
    lay=np.zeros_like(img); cv2.circle(lay,(int(X*8),int(Y*8)),int(r*8),(255,255,255),-1,cv2.LINE_AA,shift=3)
    img[:]=img*(1-lay[...,:1]/255.*.38*u_in)+lay*.38*u_in
    cv2.circle(lay,(int(X*8),int(Y*8)),int(r*8),(255,255,255),max(1,int(3*z)),cv2.LINE_AA,shift=3)
    if 0<ripple<1:
        l2=np.zeros_like(img); cv2.circle(l2,(int(X*8),int(Y*8)),int((r+90*z*eout(ripple))*8),YEL.tolist(),max(2,int(5*z)),cv2.LINE_AA,shift=3)
        img+=l2*(1-ripple)
def burst(img,c,x,y,u):
    if not 0<u<1: return
    z=c[2]; X,Y=w2s(c,x,y); lay=np.zeros_like(img)
    for k in range(12):
        ang=k*math.pi/6+.2; r0=(40+160*eout(u))*z; r1=r0+(50*(1-u)+10)*z
        p0=(int((X+math.cos(ang)*r0)*8),int((Y+math.sin(ang)*r0)*8)); p1=(int((X+math.cos(ang)*r1)*8),int((Y+math.sin(ang)*r1)*8))
        cv2.line(lay,p0,p1,YEL.tolist(),max(2,int(6*z)),cv2.LINE_AA,shift=3)
    img+=(cv2.GaussianBlur(lay,(0,0),6*z)*.8+lay)*(1-u*.6)
# ------------------------------------------------------------------ frame
def frame_world(t,c):
    img=bg_screen(c)
    off=[sm(seg(t,10.55,10.95)),sm(seg(t,10.3,10.7)),sm(seg(t,10.05,10.45))]   # reverse order
    # screen states
    s1=sm(seg(t,0.9,1.5)); lift1=ob(seg(t,2.0,2.3))*(1-sm(seg(t,2.5,2.9)))
    s2=seg(t,3.3,3.9); msg=seg(t,3.85,4.35); link=sm(seg(t,4.9,5.05))*(1-sm(seg(t,5.6,6.0)))
    s3=seg(t,6.1,6.65); press=sm(seg(t,7.5,7.58))*(1-sm(seg(t,7.85,8.1)))
    texs=[iris(scr_story(lift1),s1,540,1170) if s1>0 else OFF,
          iris(scr_chat(msg,link),s2,*LAND2) if s2>0 else OFF,
          iris(scr_page(t,press),s3,*LAND3) if s3>0 else OFF]
    for i in range(3):
        tx=texs[i]
        if off[i]>0 and tx is not OFF:
            ox,oy=[(540,1170),LAND2,LAND3][i]; tx=iris(tx,1-off[i],ox,oy) if off[i]<1 else OFF
        wblit(img,BODY,PX[i],PY,BODY_W,c,1.,shadow=.6)
        wblit(img,screen_layer(tx),PX[i],PY,PWW,c,1.)
    head=draw_trail(img,c,t)
    # touches: approach, press, ripple
    for (tp,i,tt) in [(TAP1,0,2.0),(TAP2,1,4.9),(TAP3,2,7.5)]:
        x,y=s2w(i,*tp)
        u_in=sm(seg(t,tt-.45,tt-.1))*(1-sm(seg(t,tt+.25,tt+.45)))
        pr=sm(seg(t,tt-.08,tt))*(1-sm(seg(t,tt+.12,tt+.25)))
        touch(img,c,x,y,u_in,pr,seg(t,tt,tt+.45))
    burst(img,c,*s2w(2,*TAP3),seg(t,7.52,8.15))
    # trail head: a bright dot leading the path
    if head is not None and t<8.9 and trail_upto(t)[0]<len(PATH):
        X,Y=w2s(c,*head); lay=np.zeros_like(img); cv2.circle(lay,(int(X*8),int(Y*8)),int(12*c[2]*8),(255,255,255),-1,cv2.LINE_AA,shift=3)
        img+=cv2.GaussianBlur(lay,(0,0),10*c[2])*.9+lay*.6
    return img
def render(t):
    c=cam(t); img=frame_world(t,c)
    c2=cam(max(0,t-.3/FPS)); A1=np.vstack([M_of(c),[0,0,1]]); A2=np.vstack([M_of(c2),[0,0,1]]); D=(A2@np.linalg.inv(A1))[:2]
    if abs(D[0,2])+abs(D[1,2])+abs(D[0,0]-1)*W>1.2:
        acc=np.zeros_like(img); N=9
        for k in range(N):
            u=k/(N-1); Mk=np.float32([[lerp(1,D[0,0],u),0,lerp(0,D[0,2],u)],[0,lerp(1,D[1,1],u),lerp(0,D[1,2],u)]])
            acc+=cv2.warpAffine(img,Mk,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        img=acc/N
    img*=VIG
    rng=np.random.default_rng(int(round(t*FPS))%int(T*FPS)); img+=rng.normal(0,3.2,(H,W,1)).astype(np.float32)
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
