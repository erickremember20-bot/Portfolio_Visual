"""Capa da Home · CT em Campo (Canaltech × Netshoes) — "A jogada".
A campanha inteira como uma jogada numa prancheta tática, de ponta a ponta:
logo (a bola sai da marca) -> design system (o bug de contraste do CTA corrigido no token, 3,84:1 -> 4,55:1)
-> ✦ IA desdobra o KV em formação (feed, story, cards de WhatsApp) -> passe para a comunidade no WhatsApp
-> toque no link, cartão amarelo vira transição -> a página exclusiva: o contador sai da tela e corre
-> COMPRAR AGORA -> gol. A câmera abre e mostra a jogada inteira; cartão amarelo volta ao início.
Peças reais exportadas do Figma do projeto (FtcQy17MpdYvRHuysCVNJj). 1920x1080, 30 fps, loop sem costura.
Uso: python3 capa_ct_em_campo.py OUT.mp4  |  AT=1.0,2.0 python3 capa_ct_em_campo.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LD=HERE+'/L/'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/capa_ct_em_campo.mp4'
W,H,FPS,T=1920,1080,30,13.0
OFF=1.2   # the partnership opening runs before the play (story time = t - OFF)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.5): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def ein(u): u=clamp(u); return u*u*u
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
def hexc(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
YEL=hexc('FFEE00'); BLUE=hexc('0039FF'); WHITE=np.float32([255,255,255]); CYAN=hexc('00D6E8'); VIO=hexc('8B5CF6')
G_BEFORE=hexc('009732'); G_AFTER=hexc('00892E')
def font(n,s): return ImageFont.truetype('/root/.fonts/'+n,s)
# ---------------- world: tactical board (pitch seen from above)
WW,WH=5900,3400; CY=1700
def build_pitch():
    yy,xx=np.mgrid[0:WH,0:WW].astype(np.float32)
    base=hexc('0B4424')
    img=np.empty((WH,WW,3),np.float32); img[:]=base
    stripe=((xx//340).astype(int)%2==0)
    img[stripe]*=1.09
    # broad light falloff from the centre line + vignette
    r=np.sqrt(((xx-WW/2)/(WW*.62))**2+((yy-CY)/(1700))**2)
    img*=(1.08-.32*np.clip(r,0,1))[...,None]
    img+=np.random.default_rng(3).normal(0,2.2,img.shape[:2])[...,None]
    # chalk lines (slightly soft, like chalk on a board)
    m=np.zeros((WH*2,WW*2),np.uint8); s=2
    def L(p,q,w=6): cv2.line(m,(int(p[0]*s),int(p[1]*s)),(int(q[0]*s),int(q[1]*s)),255,w,cv2.LINE_AA)
    x0,x1,y0,y1=140,5640,CY-980,CY+980
    cv2.rectangle(m,(x0*s,y0*s),(x1*s,y1*s),255,6,cv2.LINE_AA)
    L((2890,y0),(2890,y1)); cv2.circle(m,(2890*s,CY*s),340*s,255,6,cv2.LINE_AA); cv2.circle(m,(2890*s,CY*s),10*s,255,-1,cv2.LINE_AA)
    for sx in (1,-1):   # penalty areas
        gx=x1 if sx==1 else x0
        cv2.rectangle(m,(int((gx-sx*660)*s),int((CY-620)*s)),(gx*s,int((CY+620)*s)),255,6,cv2.LINE_AA)
        cv2.rectangle(m,(int((gx-sx*220)*s),int((CY-290)*s)),(gx*s,int((CY+290)*s)),255,6,cv2.LINE_AA)
        cv2.circle(m,(int((gx-sx*440)*s),CY*s),9*s,255,-1,cv2.LINE_AA)
        # penalty arc: only the part outside the box, ending exactly on the box line
        px=gx-sx*440; th=math.acos(220/340); ang=np.linspace(-th,th,400)
        arc=np.stack([px-sx*340*np.cos(ang),CY+340*np.sin(ang)],1)*s
        cv2.polylines(m,[np.int32(np.round(arc*16))],False,255,6,cv2.LINE_AA,shift=4)
    m=cv2.resize(m,(WW,WH),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    m=np.clip(m*.62*(.85+.15*np.random.default_rng(5).random((WH,WW)).astype(np.float32)),0,1)
    img=img*(1-m[...,None])+np.float32([235,240,236])*m[...,None]
    return np.clip(img,0,255).astype(np.uint8)
PITCH=build_pitch(); PITCH_H=cv2.pyrDown(PITCH); PITCH_Q=cv2.pyrDown(PITCH_H)
GOAL=(5640,CY)
# ---------------- camera (world -> screen)
_CS=[(0.75,800,CY+40,1.0),(1.6,1850,CY+20,1.12),(2.45,1850,CY+20,1.12),(3.1,2890,CY,.68),(4.35,2890,CY,.70),
     (5.3,4230,CY,.82),(6.9,4230,CY,.83),(8.4,4230,CY+10,.85),(9.25,4900,CY,.62),(10.05,2890,CY,.327),(10.4,2890,CY,.327)]
CAM=[(0.0,800,CY,1.0),(0.9,800,CY,1.0),(1.75,800,CY+40,1.0)]+[(a+OFF,b,c,d) for a,b,c,d in _CS]+[(13.0,800,CY,1.0)]
def cam(t):
    for a,b in zip(CAM,CAM[1:]):
        if a[0]<=t<=b[0]:
            u=sm((t-a[0])/(b[0]-a[0]))
            return lerp(a[1],b[1],u),lerp(a[2],b[2],u),math.exp(lerp(math.log(a[3]),math.log(b[3]),u))
    return CAM[-1][1:]
def bg(cx,cy,z):
    src,k=(PITCH,1) if z>.7 else ((PITCH_H,2) if z>.38 else (PITCH_Q,4))
    zz=z*k; M=np.float32([[zz,0,W/2-zz*cx/k],[0,zz,H/2-zz*cy/k]])
    return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
# ---------------- texture helpers
def pil2(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32)
    return np.ascontiguousarray(a[...,[2,1,0]]), a[...,3]/255.
def ldi(n): return Image.open(LD+n+'.png').convert('RGBA')
def fitw(im,w): return im.resize((max(1,int(round(w))),max(1,int(round(im.height*w/im.width)))),Image.LANCZOS)
def fith(im,h): return im.resize((max(1,int(round(im.width*h/im.height))),max(1,int(round(h)))),Image.LANCZOS)
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],r,fill=255)
    o=im.copy(); a=np.minimum(np.asarray(im.getchannel('A')),np.asarray(m)); o.putalpha(Image.fromarray(a)); return o
def blit(img,tex,cx,cy,sx=1.,sy=None,alpha=1.,rot=0.,shadow=0.,sh_off=14,sh_blur=22):
    if sy is None: sy=sx
    bgr,a=tex
    if alpha<=0.004 or abs(sx)<=0.004 or sy<=0.004: return
    h,w=a.shape; big=max(abs(sx),sy)
    if big<.7:   # pre-shrink for clean minification
        k=max(1,int(.7/big));
        if k>1:
            bgr=cv2.resize(bgr,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA)
            sx*=w/max(1,w//k); sy*=h/max(1,h//k); h,w=a.shape
    ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    pad=sh_blur*3+abs(sh_off)+4 if shadow>0 else 4
    hw=(abs(w*sx*ca)+abs(h*sy*sa))/2+pad; hh=(abs(w*sx*sa)+abs(h*sy*ca))/2+pad
    X0,Y0,X1,Y1=int(max(0,cx-hw)),int(max(0,cy-hh)),int(min(W,cx+hw)),int(min(H,cy+hh))
    if X1<=X0 or Y1<=Y0: return
    A=np.float32([[ca*sx, sa*sy],[-sa*sx, ca*sy]])
    tv=np.float32([cx-X0,cy-Y0])-A@np.float32([w/2,h/2])
    M=np.hstack([A,tv[:,None]]).astype(np.float32); size=(X1-X0,Y1-Y0)
    col=cv2.warpAffine(bgr,M,size,flags=cv2.INTER_LINEAR); al=cv2.warpAffine(a,M,size,flags=cv2.INTER_LINEAR)
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        s=cv2.GaussianBlur(al,(0,0),max(.5,sh_blur)); s=cv2.warpAffine(s,np.float32([[1,0,0],[0,1,sh_off]]),size)
        sa_=(s*shadow*alpha)[...,None]; reg[:]=reg*(1-sa_)
    aa=(al*alpha)[...,None]; reg[:]=reg*(1-aa)+col*aa
class Cam:
    def __init__(s,cx,cy,z): s.cx,s.cy,s.z=cx,cy,z
    def p(s,x,y): return ((x-s.cx)*s.z+W/2,(y-s.cy)*s.z+H/2)
def wblit(img,C,tex,x,y,s=1.,**k):
    X,Y=C.p(x,y); sy=k.pop('sy',None); blit(img,tex,X,Y,s*C.z,None if sy is None else sy*C.z,**k)
def disk(img,cx,cy,r,col,alpha,soft=0.):
    if alpha<=0 or r<=0.3: return
    pad=int(r+soft*3+4); X0,Y0,X1,Y1=max(0,int(cx-pad)),max(0,int(cy-pad)),min(W,int(cx+pad)),min(H,int(cy+pad))
    if X1<=X0 or Y1<=Y0: return
    m=np.zeros((Y1-Y0,X1-X0),np.float32); cv2.circle(m,(int((cx-X0)*16),int((cy-Y0)*16)),int(r*16),1.0,-1,cv2.LINE_AA,shift=4)
    if soft>0: m=cv2.GaussianBlur(m,(0,0),soft)
    a=(m*alpha)[...,None]; img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+col*a
def ring(img,cx,cy,r,col,width,alpha):
    if alpha<=0.004 or r<=1: return
    m=np.zeros((H,W),np.float32); cv2.circle(m,(int(cx*16),int(cy*16)),int(r*16),1.0,max(1,int(width)),cv2.LINE_AA,shift=4)
    a=(m*alpha)[...,None]; img[:]=img*(1-a)+col*a
def poly(img,pts,col,width,alpha,dash=None):
    if alpha<=0.004 or len(pts)<2: return
    m=np.zeros((H,W),np.uint8)
    P=np.int32(np.array(pts)*4)
    if dash:
        acc=0.; on=True; d0,d1=dash
        for i in range(len(pts)-1):
            p,q=np.array(pts[i]),np.array(pts[i+1]); L=np.linalg.norm(q-p)
            if on: cv2.line(m,tuple(np.int32(p*4)),tuple(np.int32(q*4)),255,max(1,int(width)),cv2.LINE_AA,shift=2)
            acc+=L
            if acc>(d0 if on else d1): acc=0; on=not on
    else: cv2.polylines(m,[P],False,255,max(1,int(width)),cv2.LINE_AA,shift=2)
    a=(m.astype(np.float32)/255*alpha)[...,None]; img[:]=img*(1-a)+col*a
# ---------------- assets
LOGO=ldi('logo'); LOGO_W=1100; LOGO_S=LOGO_W/LOGO.width; LOGO_C=(800,CY)
LOGOT=pil2(fitw(LOGO,LOGO_W))
LOGO_BALL=(LOGO_C[0]-LOGO_W/2+660*LOGO_S, CY, 250*LOGO_S)       # centre + radius of the ball inside the mark
def ball_tex(R=200):
    b=ldi('ball').resize((2*R,2*R),Image.LANCZOS); c=Image.new('RGBA',(2*R,2*R),(0,0,0,0))
    ImageDraw.Draw(c).ellipse([3,3,2*R-4,2*R-4],fill=(24,26,24,255)); c.alpha_composite(b); return c
BALLIM=ball_tex(); BR=56
CTL=pil2(fith(ldi('canaltech'),120)); NSL=pil2(fith(ldi('netshoes'),92))
def x_tex(S=200):
    c=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(c); w=int(S*.17); p=int(S*.1)
    d.line([(p,p),(S-p,S-p)],fill=(255,238,0,255),width=w); d.line([(S-p,p),(p,S-p)],fill=(255,238,0,255),width=w); return pil2(c)
XT=x_tex()
_cw=CTL[1].shape[1]; _nw=NSL[1].shape[1]; _xw=90; _g=74
_tot=_cw+_g+_xw+_g+_nw; _l=-_tot/2
LOCK=[(CTL,_l+_cw/2,1.),(XT,_l+_cw+_g+_xw/2,_xw/200),(NSL,_l+_cw+_g+_xw+_g+_nw/2,1.)]   # (tex, x offset, scale)
CREDIT_Y=CY+262; CREDIT_S=.40
# --- design-system station: CTA button before/after + contrast chip + tokens
DS_C=(1850,CY)
def ds_card(after):
    Wc,Hc=760,540; c=Image.new('RGBA',(Wc,Hc),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,Wc-1,Hc-1],28,fill=(246,247,246,255))
    f12=font('Barlow-SemiBold.ttf',26); f_big=font('Barlow-Bold.ttf',76); f_b=font('Barlow-Bold.ttf',30)
    d.text((48,44),'CONTRASTE · CTA PRIMÁRIO',font=f12,fill=(110,116,112,255))
    hexs='#00892E' if after else '#009732'; ratio='4,55:1' if after else '3,84:1'
    col=(0,137,46) if after else (0,151,50); rc=(14,140,60) if after else (205,45,30)
    d.text((48,92),ratio,font=f_big,fill=rc+(255,))
    d.text((48,190),'WCAG AA',font=f12,fill=rc+(255,)); xi=48+d.textlength('WCAG AA',font=f12)+16
    if after: d.line([(xi,206),(xi+9,215),(xi+24,196)],fill=rc+(255,),width=4)
    else: d.line([(xi+2,198),(xi+20,216)],fill=rc+(255,),width=4); d.line([(xi+20,198),(xi+2,216)],fill=rc+(255,),width=4)
    d.text((xi+44,190),hexs,font=f12,fill=(110,116,112,255))
    btn=ldi('cta').crop((498,240,1698,408)); btn=fitw(btn,664)
    if not after:   # the original token: one step lighter on the ramp
        a=np.asarray(btn).astype(np.float32); g=(a[...,1]>90)&(a[...,0]<80)
        a[g,0]=0; a[g,1]=151; a[g,2]=50; btn=Image.fromarray(a.astype(np.uint8))   # #009732 = 3,84:1 on white
    c.alpha_composite(btn,(48,262))
    for i,hx in enumerate(['00892E','FFEE00','0039FF','1C1C1C','F4F4F4']):
        x=48+i*86; d.ellipse([x,420,x+60,480],fill=tuple(int(hx[j:j+2],16) for j in (0,2,4))+(255,),outline=(210,214,210,255),width=2)
    return pil2(c)
DS_BEFORE=ds_card(False); DS_AFTER=ds_card(True)
# --- formation (✦ IA desdobra o KV)
MID_C=(2890,CY)
def piece(n,w=None,h=None,r=18):
    im=ldi(n); im=fitw(im,w) if w else fith(im,h); return pil2(rounded(im,r))
COLS=[-530,0,530]; ROWS=[-555,-185,185,555]
FORM=[('story1',None,350),('feed2',270,None),('wa1',300,None),('feed4',270,None),
      ('wa2',300,None),('feed3',270,None),('feed1',270,None),('wa3',300,None),
      ('feed5',270,None),('wa4',300,None),('story2',None,350),('feed6',270,None)]
FORMT=[(piece(n,w,h),MID_C[0]+COLS[i//4],CY+ROWS[i%4]) for i,(n,w,h) in enumerate(FORM)]
KV=piece('feed1',w=420)
# --- phone: chat + page
PH_C=(4230,CY); PH_H=1160; SCR_W,SCR_H=520,1126
def phone_frame():
    Wp,Hp=SCR_W+44,PH_H; c=Image.new('RGBA',(Wp,Hp),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,Wp-1,Hp-1],78,fill=(18,19,20,255)); d.rounded_rectangle([3,3,Wp-4,Hp-4],75,outline=(70,72,76,255),width=3)
    return c
PHONE=phone_frame()
def screen_chat(msg_u):
    c=Image.new('RGBA',(SCR_W,SCR_H),(11,20,26,255)); d=ImageDraw.Draw(c)
    d.rectangle([0,0,SCR_W,132],fill=(31,44,52,255))
    xb=Image.open(LD+'logo.png').convert('RGBA').crop((0,0,502,502)); xb=fith(xb,58); c.alpha_composite(xb,(20,57))
    d.text((92,60),'Canaltech Ofertas',font=font('Barlow-Bold.ttf',26),fill=(240,240,240,255))
    d.text((92,92),'comunidade · 400 mil+ membros',font=font('Barlow-Regular.ttf',20),fill=(160,175,180,255))
    if msg_u>0:
        m=fitw(ldi('chat3'),SCR_W-56); m=rounded(m,16)
        y=int(lerp(SCR_H+20,SCR_H-m.height-110,eout(msg_u)))
        c.alpha_composite(m,(28,y))
    d.rounded_rectangle([20,SCR_H-84,SCR_W-20,SCR_H-28],28,fill=(31,44,52,255))
    d.text((48,SCR_H-73),'Mensagem',font=font('Barlow-Regular.ttf',22),fill=(130,145,150,255))
    return c
MOB=ldi('mobile')
def screen_page(press=0.):
    vp=MOB.crop((0,0,1080,2340-237)).convert('RGBA')
    st=MOB.crop((0,4395,1080,4632)).convert('RGBA')
    full=Image.new('RGBA',(1080,2340),(255,255,255,255)); full.alpha_composite(vp,(0,0)); full.alpha_composite(st,(0,2340-237))
    if press>0:   # pressed state: the button darkens (as the component's pressed variant)
        a=np.asarray(full).astype(np.float32); y0,y1,x0,x1=2340-237+35,2340-237+200,483,1032
        reg=a[y0:y1,x0:x1]; g=(reg[...,1]>100)&(reg[...,0]<60); reg[g,:3]*=(1-.35*press); a[y0:y1,x0:x1]=reg; full=Image.fromarray(a.astype(np.uint8))
    return full.resize((SCR_W,SCR_H),Image.LANCZOS)
PAGE0=screen_page(0.); PAGE1=screen_page(1.)
# countdown component (lifted): rebuilt from the page crop, digits drawn live (02d 14h 30m 00s, counting down)
CD=MOB.crop((48,1798,1032,2071)).convert('RGBA')
def cd_tex(n):
    c=CD.copy(); a=np.asarray(c).astype(np.float32)
    col=a[:,30:40].mean(1)
    a[118:230,60:930]=col[118:230,None,:]; c=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(c)
    tot=((2*24+14)*60+30)*60-n; dd,r=divmod(tot,86400); hh,r=divmod(r,3600); mm,ss=divmod(r,60)
    parts=[('%02d'%dd,'d'),('%02d'%hh,'h'),('%02d'%mm,'m'),('%02d'%ss,'s')]
    fb=font('Barlow-Bold.ttf',100); fu=font('Barlow-Bold.ttf',70)
    x=80; y=124
    for i,(n_,u) in enumerate(parts):
        d.text((x,y),n_,font=fb,fill=(255,255,255,255)); x+=d.textlength(n_,font=fb)
        d.text((x,y+26),u,font=fu,fill=(176,176,176,255)); x+=d.textlength(u,font=fu)
        if i<3: x+=22; d.text((x,y+10),':',font=fu,fill=(176,176,176,255)); x+=d.textlength(':',font=fu)+22
    return pil2(rounded(c,32))
CDT={}
def cdt(n):
    if n not in CDT: CDT[n]=cd_tex(n)
    return CDT[n]
def tick_count(t):   # the clock runs: time-lapse while lifted (10x), real time after it lands
    if t<6.95: return 0
    if t<8.05: return int((t-6.95)/0.1)
    return 11+int(t-8.05)
# ---------------- ✦ sparkle (approved style)
def sparkle(img,cx,cy,R,ang,alpha=1.):
    if alpha<=0 or R<2: return
    S=int(R*2.4)|1; K=4; c=S*K/2; pts=[]
    tips=[(0,-1),(1,0),(0,1),(-1,0)]; ctrl=[(.1,-.1),(.1,.1),(-.1,.1),(-.1,-.1)]
    ca,sa=math.cos(ang),math.sin(ang)
    for i in range(4):
        p0,p2,q=tips[i],tips[(i+1)%4],ctrl[i]
        for j in range(48):
            u=j/48; x=(1-u)**2*p0[0]+2*(1-u)*u*q[0]+u*u*p2[0]; y=(1-u)**2*p0[1]+2*(1-u)*u*q[1]+u*u*p2[1]
            pts.append((c+R*K*(x*ca-y*sa),c+R*K*(x*sa+y*ca)))
    big=np.zeros((S*K,S*K),np.uint8); cv2.fillPoly(big,[np.int32(np.array(pts))],255,cv2.LINE_AA)
    m=cv2.resize(big,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    xs=np.linspace(0,1,S)[None,:,None]; ys=np.linspace(0,1,S)[:,None,None]; u=np.clip((xs*.6+ys*.4),0,1)
    colr=CYAN*(1-u)+VIO*u; x0,y0=int(cx-S/2),int(cy-S/2)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+S),min(H,y0+S)
    if X1<=X0 or Y1<=Y0: return
    a=m[Y0-y0:Y1-y0,X0-x0:X1-x0,None]*alpha
    img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+colr[Y0-y0:Y1-y0,X0-x0:X1-x0]*a
# ---------------- the play: ball path (world), timed key points
BK=[(0.70,LOGO_BALL[0],CY),(1.50,DS_C[0]-470,CY+300),(1.85,DS_C[0]-420,CY+320),(2.45,DS_C[0]+400,CY+400),
    (3.05,MID_C[0]-60,CY+60),(3.2,MID_C[0],CY),(4.45,MID_C[0],CY),(5.25,PH_C[0]-60,CY+40)]
BTN=(PH_C[0]+(SCR_W/2-140),CY+(SCR_H/2-60))            # COMPRAR AGORA, world
SHOT=[(8.75,BTN[0]+30,BTN[1]-10),(9.35,GOAL[0]+40,CY-60)]
def catmull(pts,t):
    ts=[p[0] for p in pts]
    if t<=ts[0]: return pts[0][1:]
    if t>=ts[-1]: return pts[-1][1:]
    i=max(j for j in range(len(ts)-1) if ts[j]<=t)
    p0=pts[max(0,i-1)]; p1=pts[i]; p2=pts[i+1]; p3=pts[min(len(pts)-1,i+2)]
    u=(t-p1[0])/(p2[0]-p1[0]); u=.5-.5*math.cos(math.pi*u)
    def cr(a,b,c,d): return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
    return (cr(p0[1],p1[1],p2[1],p3[1]),cr(p0[2],p1[2],p2[2],p3[2]))
PT1=np.linspace(BK[0][0],BK[-1][0],300); PATH1=[catmull(BK,t) for t in PT1]
def shot_pos(u):
    (t0,x0,y0),(t1,x1,y1)=SHOT; e=ein(u)*.35+u*.65
    return (lerp(x0,x1,e), lerp(y0,y1,e)-math.sin(math.pi*u)*300)
PATH2=[shot_pos(u) for u in np.linspace(0,1,90)]
def ball_state(t):
    if t<0.7: return None
    if t<5.25: return catmull(BK,t)
    if SHOT[0][0]<=t<=SHOT[1][0]: return shot_pos(seg(t,SHOT[0][0],SHOT[1][0]))
    if t>SHOT[1][0]: return (GOAL[0]+40+math.sin((t-9.35)*7)*14*max(0,1-(t-9.35)*1.6),CY-60)
    return None
def spin(t): return -t*420
# ---------------- loop: the board is wiped clean and the camera glides back to the mark (staggered right -> left)
RS=(10.4,11.4)
def rs(t,x):   # reset factor for an element at world x
    k=(5800-x)/5800*.45; return sm(seg(t,RS[0]+k,RS[0]+k+.45))
# ---------------- scene
CHALK=np.float32([240,244,240])
def phone_screen(t):
    msg=seg(t,5.35,5.9); push=sm(seg(t,6.3,6.8))
    pg=PAGE1 if 8.35<t<8.7 else PAGE0
    if push<=0: return screen_chat(msg)
    if push>=1: return pg.copy()
    c=Image.new('RGBA',(SCR_W,SCR_H),(0,0,0,255))
    ch=screen_chat(1.); dk=Image.new('RGBA',ch.size,(0,0,0,int(110*push))); ch.alpha_composite(dk)
    c.alpha_composite(ch,(int(-.3*SCR_W*push),0))
    sh=Image.new('RGBA',(40,SCR_H),(0,0,0,0)); a=np.zeros((SCR_H,40,4),np.uint8); a[...,3]=(np.linspace(0,90,40)[None,:]).astype(np.uint8); sh=Image.fromarray(a)
    x=int(SCR_W*(1-push)); c.alpha_composite(sh,(max(0,x-40),0)) if x>40 else None
    c.alpha_composite(pg,(x,0)); return c
def scene(tr, C):
    t=tr-OFF
    img=bg(C.cx,C.cy,C.z); z=C.z
    dash=(26*z+6,16*z+4)
    # chalk trail of the play (dashed tactical arrow), drawn up to the ball; erased by the reset from its start
    er=sm(seg(t,RS[0],RS[0]+.6))
    pts=[C.p(*p) for p,tt in zip(PATH1,PT1) if tt<=t and tt>=BK[0][0]+er*(BK[-1][0]-BK[0][0])]
    if len(pts)>1: poly(img,pts,CHALK,max(2,4*z),.75*(1-er),dash=dash)
    if t>SHOT[0][0]:
        u=seg(t,SHOT[0][0],SHOT[1][0]); n=max(2,int(90*u)); r2=rs(t,5000)
        pts=[C.p(*p) for p in PATH2[int(r2*n):n]]; poly(img,pts,YEL,max(2,4*z),.9*(1-r2),dash=dash)
    # --- S0 Canaltech x Netshoes -> CT em Campo is born; the lockup settles under the mark as its signature
    u=sm(seg(tr,0.7,1.15))*(1-sm(seg(tr,12.45,12.97)))          # lockup: big (0) -> credit line (1)
    pop=ob(seg(tr,1.05,1.55),1.4)*(1-sm(seg(tr,12.05,12.5)))       # the CT em Campo mark
    cxL=LOGO_C[0]; cyL=lerp(CY,CREDIT_Y,u); sL=lerp(1.,CREDIT_S,u)
    for k,(tex,ox,sc) in enumerate(LOCK):
        wblit(img,C,tex,cxL+ox*sL,cyL,sc*sL,shadow=.25*(1-u),sh_off=10*z,sh_blur=14*z)
    fl=seg(tr,1.05,1.6)
    if 0<fl<1: X,Y=C.p(cxL,CY); ring(img,X,Y,(80+520*eout(fl))*z,YEL,4,(1-fl)*.85)
    if pop>0.01: wblit(img,C,LOGOT,*LOGO_C,.86+.14*pop,alpha=min(1,pop*1.6),shadow=.25,sh_off=10*z,sh_blur=14*z)
    # --- S1 design system: the token fix (3,84:1 -> 4,55:1)
    r1=rs(t,DS_C[0]); u_in=ob(seg(t,1.15,1.6))*(1-sm(r1)); fix=seg(t,1.95,2.2)
    if u_in>0:
        X,Y=C.p(*DS_C); lift=1+.05*math.sin(math.pi*fix); S=z*u_in*lift*.92
        blit(img,DS_BEFORE,X,Y,S,alpha=1,shadow=.35,sh_off=18*z,sh_blur=26*z)
        if fix>0: blit(img,DS_AFTER,X,Y,S,alpha=sm(fix))
        if 0<fix<1: ring(img,*C.p(DS_C[0]-420,CY+320),(40+200*fix)*z,YEL,3,(1-fix)*.9)
    # --- S2 ✦ AI unfolds the KV into the formation
    kv=seg(t,3.1,3.4); burst=seg(t,3.6,4.3)
    if kv>0 and burst<1:
        X,Y=C.p(*MID_C)
        blit(img,KV,X,Y,z*ob(kv),alpha=1-sm(seg(burst,.55,1)),shadow=.4,sh_off=18*z,sh_blur=24*z)
        ring(img,X,Y,(250+60*sm(burst))*z,CYAN*(1-burst)+VIO*burst,3,min(1,kv*2)*(1-sm(burst))*.9)
    if 3.3<t<4.2:
        ua=seg(t,3.3,4.2); X,Y=C.p(MID_C[0]+170,CY-250)
        sparkle(img,X,Y,lerp(34,80,sm(ua))*z/0.68,ua*3,min(1,ua*5,(1-ua)*4))
        X2,Y2=C.p(MID_C[0]-180,CY+230); sparkle(img,X2,Y2,lerp(18,40,sm(ua))*z/0.68,-ua*3,min(1,ua*4,(1-ua)*4)*.9)
    for i,(tex,px,py) in enumerate(FORMT):
        t0=3.6+i*.05; u=seg(t,t0,t0+.6)
        if u<=0: continue
        r_=rs(t,px)
        if r_>=1: continue
        pu=sm(u); s_=lerp(.35,1,ob(u,1.2))*(1-.6*r_)
        X,Y=C.p(lerp(MID_C[0],px,pu),lerp(CY,py,pu))
        ring(img,*C.p(px,py+205),36*z,CHALK,2,.45*pu*(1-r_))
        blit(img,tex,X,Y,z*s_,rot=lerp(8 if i%2 else -8,0,pu),alpha=min(1,u*4)*(1-r_),shadow=.38,sh_off=14*z,sh_blur=20*z)
    # --- S3/S4 phone: chat -> link -> the exclusive page -> the clock runs -> buy
    rp=rs(t,PH_C[0]); ph=ob(seg(t,4.75,5.2))*(1-sm(rp))
    if ph>0:
        X,Y=C.p(*PH_C); s_=z*ph; al=1-sm(rp)
        blit(img,pil2(PHONE),X,Y,s_,alpha=al,shadow=.45,sh_off=22*z,sh_blur=30*z)
        blit(img,pil2(rounded(phone_screen(t),56)),X,Y,s_,alpha=al)
        tp=seg(t,5.95,6.3)   # tap on the link inside the message
        if 0<tp<1:
            tx,ty=X+(-SCR_W/2+28+170)*s_,Y+(SCR_H/2-110-(767-2075*767/2216))*s_
            disk(img,tx,ty,22*s_*(1+tp*.5),WHITE,.45*(1-tp)); ring(img,tx,ty,(22+46*tp)*s_,WHITE,3,(1-tp))
        # the countdown lifts off the page, runs, and lands back in its place
        lu=seg(t,6.9,7.3); ld=seg(t,8.0,8.3); n=tick_count(t)
        if t>=6.9:
            k=ob(lu,1.25)*(1-sm(ld)); y0=Y+(-SCR_H/2+(1798+273/2)*SCR_H/2340)*s_
            if k>0.01:   # the socket it left behind
                hole=Image.new('RGBA',(984,273),(0,0,0,0)); ImageDraw.Draw(hole).rounded_rectangle([0,0,983,272],32,fill=(10,12,14,255))
                blit(img,pil2(hole),X,y0,s_*(SCR_W/1080),alpha=min(1,k*3)*al)
            sc=s_*(SCR_W/1080)*lerp(1,1.7,k)
            blit(img,cdt(n),X,lerp(y0,y0-150*s_,k),sc,alpha=al,shadow=.5*min(1,k),sh_off=lerp(3,40,k)*z,sh_blur=lerp(4,34,k)*z)
        if 8.35<t<8.85:   # press on COMPRAR AGORA
            pu=seg(t,8.35,8.85); bx,by=C.p(*BTN)
            ring(img,bx,by,(20+90*pu)*s_,WHITE,3,(1-pu)*.9)
    # --- the goal: net, bulge on the shot
    gs=seg(t,9.3,9.85); rg=rs(t,GOAL[0])
    gx,gy=C.p(*GOAL); depth=(130+90*math.sin(math.pi*gs))*z
    net=np.zeros((H,W),np.float32)
    for k in range(-6,7):
        cv2.line(net,(int(gx),int(gy+k*48*z)),(int(gx+depth),int(gy+k*44*z)),1.,1,cv2.LINE_AA)
    for k in range(1,4):
        xk=gx+depth*k/3; cv2.line(net,(int(xk),int(gy-290*z)),(int(xk),int(gy+290*z)),1.,1,cv2.LINE_AA)
    a=(net*.5)[...,None]; img[:]=img*(1-a)+CHALK*a
    poly(img,[(gx,gy-300*z),(gx+depth,gy-290*z),(gx+depth,gy+290*z),(gx,gy+300*z)],WHITE,max(2,6*z),.95)
    if 0<gs<1: disk(img,gx,gy,700*z*sm(gs),YEL,.22*(1-gs),soft=60*z)
    # --- the ball
    bs=ball_state(t)
    if bs is not None:
        X,Y=C.p(*bs)
        if t<1.0: r=lerp(LOGO_BALL[2],BR,sm(seg(t,0.7,1.0)))
        elif 4.9<t<5.25: r=BR*(1-sm(seg(t,4.9,5.25))*.6)
        else: r=BR
        if SHOT[0][0]<=t<=SHOT[1][0]: r=BR*lerp(.4,1.15,eout(seg(t,SHOT[0][0],SHOT[0][0]+.25)))
        elif t>SHOT[1][0]: r=BR*1.15
        alpha=(1-sm(seg(t,5.05,5.25))) if t<SHOT[0][0] else min(1,seg(t,SHOT[0][0],SHOT[0][0]+.08))*(1-rg)
        if alpha>0:
            disk(img,X+6*z,Y+r*z*.5,r*z*.9,np.float32([0,0,0]),.35*alpha,soft=10*z)
            blit(img,pil2(BALLIM.rotate(spin(t),resample=Image.BICUBIC)),X,Y,(r/200)*z,alpha=alpha)
    return img
def frame(t):
    t=t%T; return scene(t,Cam(*cam(t)))  # scene takes real time
def render(t):   # camera motion blur: shutter 0.3 frame, done in screen space from the rendered frame
    t=t%T; o=frame(t); c0=cam(t); acc=np.zeros_like(o); N=9; moved=0.
    for k in range(N):
        dt=(k/(N-1)-.5)*.3/FPS; c1=cam((t+dt)%T); r=c1[2]/c0[2]
        tx=W/2-W/2*r+(c0[0]-c1[0])*c1[2]; ty=H/2-H/2*r+(c0[1]-c1[1])*c1[2]
        moved=max(moved,abs(tx-(W/2-W/2*r))+abs(ty-(H/2-H/2*r))+abs(r-1)*W)
        acc+=cv2.warpAffine(o,np.float32([[r,0,tx],[0,r,ty]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if moved>0.6: o=acc/N
    z=c0[2]
    if z>1.02: bl=cv2.GaussianBlur(o,(0,0),1.0); o=o+(o-bl)*min(.3,(z-1)*2.5)
    o+=np.random.default_rng(int(t*FPS)).normal(0,1.6,(H,W))[...,None]*1.0
    return o
if __name__=='__main__':
    at_=os.environ.get('AT')
    if at_:
        os.makedirs(OUT,exist_ok=True)
        for tt in at_.split(','): cv2.imwrite(OUT+'/k_%s.png'%tt,render(float(tt)).clip(0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(round(T*FPS))): p.stdin.write(render(i/FPS).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
