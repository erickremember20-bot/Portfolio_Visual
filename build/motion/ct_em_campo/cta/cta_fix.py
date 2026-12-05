"""CT em Campo · correção de acessibilidade do CTA — "A inspeção".
Fica ao lado da animação do KV (mesmo azul-noite da seção). O botão real (componente cta_primary, biblioteca do
projeto) passa pela lupa de contraste, reprova, o token sobe um degrau na rampa verde real e passa.
  0.0  o card com o botão em green-500 #009732 (o valor original)
  0.5  a lupa entra e pousa na borda da letra; saem as duas amostras (#FFFFFF texto, #009732 fundo)
  1.4  a razão sobe de 1,00 até 3,84:1 e o ponteiro para antes da linha AA 4,5:1: reprova (vermelho, ✕)
  2.8  a lupa sai de lado; sobe a rampa Core green (50…900, hex reais); o anel sai do 500 e sobe para o 600
  3.8  a cor do 600 corre até o botão e o inunda de baixo para cima (#00892E)
  4.4  a lupa mede de novo: 3,84 -> 4,55:1, o ponteiro cruza a linha AA: passa (verde, ✓)
  5.4  o botão sobe, ganha sombra e um brilho passa por ele
  7.3  tudo volta ao estado inicial (o verde escorre de volta para a rampa): primeiro quadro de novo
Valores conferidos pela fórmula WCAG: #009732 = 3,837:1 · #00892E = 4,548:1 (texto branco).
1920x1080, 30 fps, 8.5 s, loop.  Uso: python3 cta_fix.py OUT.mp4  |  AT=1,2 python3 cta_fix.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); CT=HERE+'/..'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/cta.mp4'
W,H,FPS,T=1920,1080,30,8.5
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.3): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
def hx(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lum(h):
    c=[v/255 for v in hx(h)]; c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def ratio(h): return 1.05/(lum(h)+.05)
G500,G600='009732','00892E'; R0,R1=ratio(G500),ratio(G600)          # 3.837, 4.548
RAMP=[('50','E6F5EB'),('100','B0DFBF'),('200','8ACFA1'),('300','54B976'),('400','33AC5B'),('500','009732'),('600','00892E'),('700','006B24'),('800','00531C'),('900','003F15')]
RED=(205,45,30); OKC=(14,140,60); GREY=(110,116,112); INK=(20,24,22)
FB=lambda s,st='Bold': ImageFont.truetype('/root/.fonts/Barlow-%s.ttf'%st,s)
SS=2   # card drawn at 2x, downsampled
# ------------------------------------------------------------------ background (same navy as the KV section)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
BG=np.empty((H,W,3),np.float32); BG[:]=np.float32([66,24,8])
BG+=np.exp(-(((xx-1300)/900)**2+((yy-150)/600)**2))[...,None]*np.float32([40,20,6])
BG*=(1-.35*np.clip(np.sqrt(((xx-W/2)/(W*.7))**2+((yy-H/2)/(H*.75))**2),0,1))[...,None]
# ------------------------------------------------------------------ card geometry
CX,CY,CWD,CHT=W//2,H//2,1240,800
X0,Y0=CX-CWD//2,CY-CHT//2
BTN=Image.open(CT+'/ds/L/cta_default.png').convert('RGBA')      # 2400x336, fill #00892E (green-600)
BW=840; BH=int(336*BW/2400); BCX,BCY=CX,Y0+330
def btn_tex(fill_hex):
    a=np.asarray(BTN).astype(np.float32); g=(a[...,1]>90)&(a[...,0]<60)&(a[...,2]<90)
    c=hx(fill_hex); a[g,0],a[g,1],a[g,2]=c
    return Image.fromarray(a.astype(np.uint8)).resize((BW*SS,BH*SS),Image.LANCZOS)
B500,B600=btn_tex(G500),btn_tex(G600)
B500a=np.asarray(B500).astype(np.float32); B600a=np.asarray(B600).astype(np.float32)
# meter
MX0,MX1,MY=X0+120,X0+CWD-120,Y0+520
def mx(r): return MX0+(MX1-MX0)*(r-1)/(7-1)       # 1:1 .. 7:1
# ramp
RW=86; RG=10; RX0=CX-(10*RW+9*RG)//2; RY=Y0+640
def ramp_x(i): return RX0+i*(RW+RG)+RW/2
# ------------------------------------------------------------------ helpers
def fmt(r): return ('%.2f'%r).replace('.',',')+':1'
def card_static(t,st):
    """everything on the card except the button (PIL, 2x)"""
    c=Image.new('RGBA',(CWD*SS,CHT*SS),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,c.width-1,c.height-1],34*SS,fill=(250,251,250,255))
    o=lambda x,y:((x-X0)*SS,(y-Y0)*SS)
    fix=st['fix']
    hexs='#'+G600 if fix>.5 else '#'+G500
    d.text(o(X0+64,Y0+52),'CTA PRIMÁRIO  ·  '+hexs,font=FB(26*SS,'SemiBold'),fill=GREY)
    # ratio readout
    if st['ra']>0:
        r=st['r']; col=tuple(int(lerp(a_,b_,st['vcol'])) for a_,b_ in zip(GREY,st['vtarget']))
        txt=fmt(r); f=FB(92*SS); d.text(o(X0+64,Y0+92),txt,font=f,fill=col+(int(255*st['ra']),))
        if st['verdict']>0:
            vx=X0+64+d.textlength(txt,font=f)/SS+30; vy=Y0+128
            a=int(255*st['verdict']); vc=st['vtarget']
            d.text(o(vx,vy),'WCAG AA',font=FB(30*SS,'SemiBold'),fill=vc+(a,))
            gx=vx+d.textlength('WCAG AA',font=FB(30*SS,'SemiBold'))/SS+16; gy=vy+18
            if st['pass']:
                d.line([o(gx,gy),o(gx+10,gy+10),o(gx+28,gy-10)],fill=vc+(a,),width=5*SS)
            else:
                d.line([o(gx,gy-10),o(gx+20,gy+10)],fill=vc+(a,),width=5*SS); d.line([o(gx+20,gy-10),o(gx,gy+10)],fill=vc+(a,),width=5*SS)
    # meter: 1:1 .. 7:1, AA line at 4,5:1
    ma=st['ma']
    if ma>0:
        A=lambda c_: c_+(int(255*ma),)
        d.rounded_rectangle([*o(MX0,MY-6),*o(MX1,MY+6)],6*SS,fill=A((226,230,227)))
        nx=mx(st['r']); fc=tuple(int(lerp(a_,b_,st['vcol'])) for a_,b_ in zip((150,156,152),st['vtarget']))
        d.rounded_rectangle([*o(MX0,MY-6),*o(max(MX0+12,nx),MY+6)],6*SS,fill=A(fc))
        ax=mx(4.5); d.line([o(ax,MY-26),o(ax,MY+26)],fill=A(INK),width=3*SS)
        d.text(o(ax-36,MY+34),'AA 4,5:1',font=FB(24*SS,'SemiBold'),fill=A(INK))
        for r_,lab in ((1,'1:1'),(7,'7:1')):
            d.text(o(mx(r_)-(0 if r_==1 else 34),MY+34),lab,font=FB(24*SS,'Regular'),fill=A(GREY))
        d.ellipse([*o(nx-13,MY-13),*o(nx+13,MY+13)],fill=A((255,255,255)),outline=A(fc),width=4*SS)
    return c
def ramp_layer(rk):
    """green ramp strip; rk = ring position (5 = 500, 6 = 600)"""
    c=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(c)
    for i,(n,h) in enumerate(RAMP):
        x=RX0+i*(RW+RG); d.rounded_rectangle([x*SS,RY*SS,(x+RW)*SS,(RY+70)*SS],12*SS,fill=hx(h)+(255,))
        d.text(((x+RW/2-d.textlength(n,font=FB(24*SS,'SemiBold'))/SS/2)*SS,(RY+82)*SS),n,font=FB(24*SS,'SemiBold'),fill=GREY+(255,))
    # ring
    x=RX0+rk*(RW+RG)-6; d.rounded_rectangle([x*SS,(RY-6)*SS,(x+RW+12)*SS,(RY+76)*SS],16*SS,outline=INK+(255,),width=4*SS)
    return c
RAMP_CACHE={}
def to_np(im):
    a=np.asarray(im).astype(np.float32); al=a[...,3:4]/255.; return a[...,[2,1,0]]*al, al[...,0]
def place(img,col,al,x,y,alpha=1.):
    h,w=al.shape; xa,ya=max(0,int(x)),max(0,int(y)); xb,yb=min(W,int(x)+w),min(H,int(y)+h)
    if xb<=xa or yb<=ya: return
    c=col[ya-int(y):yb-int(y),xa-int(x):xb-int(x)]; a=al[ya-int(y):yb-int(y),xa-int(x):xb-int(x)]*alpha
    reg=img[ya:yb,xa:xb]; reg[:]=reg*(1-a[...,None])+c*alpha
def down(im): return im.resize((im.width//SS,im.height//SS),Image.LANCZOS)
# ------------------------------------------------------------------ state over time
SAMPLE=(768,BCY-2)        # a point on the edge of the first letters, where the loupe lands
def state(t):
    rst=sm(seg(t,7.3,8.2))                  # loop reset
    fix=sm(seg(t,3.95,4.45))*(1-rst)
    r1=eout(seg(t,1.4,2.3)); r2=eout(seg(t,4.55,5.35))
    r=lerp(1,R0,r1) if t<4.55 else lerp(R0,R1,r2)
    fail=sm(seg(t,2.25,2.5))*(1-sm(seg(t,4.5,4.7)))
    ok=sm(seg(t,5.25,5.5))*(1-rst)
    gone=sm(seg(t,7.2,7.5))
    st=dict(fix=fix,r=lerp(r,1,rst),ra=sm(seg(t,1.3,1.5))*(1-gone),ma=1.,
            vcol=max(fail,ok),vtarget=OKC if t>=4.6 else RED,verdict=max(fail,ok)*(1-gone),**{'pass':t>=4.6})
    return st
LOUPE_PATH=[(0.5,(W+200,H-120)),(1.15,SAMPLE),(2.8,SAMPLE),(3.25,(X0+CWD+170,Y0+280)),(4.3,(X0+CWD+170,Y0+280)),(4.6,SAMPLE),(5.6,SAMPLE),(6.1,(W+200,H-120))]
def loupe_pos(t):
    for (a,p),(b,q) in zip(LOUPE_PATH,LOUPE_PATH[1:]):
        if a<=t<=b: u=sm((t-a)/(b-a)); return lerp(p[0],q[0],u),lerp(p[1],q[1],u)
    return LOUPE_PATH[-1][1] if t>LOUPE_PATH[-1][0] else LOUPE_PATH[0][1]
def render(t):
    img=BG.copy(); st=state(t)
    # card shadow + card
    m=np.zeros((H,W),np.float32); cv2.rectangle(m,(X0+20,Y0+40),(X0+CWD-20,Y0+CHT+10),1.,-1); m=cv2.GaussianBlur(m,(0,0),40)
    img*=(1-.45*m)[...,None]
    cs=down(card_static(t,st)); col,al=to_np(cs); place(img,col,al,X0,Y0)
    # ramp (slides up, sits, slides down)
    ru=eout(seg(t,2.85,3.3))*(1-sm(seg(t,6.4,6.9)))
    rk=lerp(5,6,ob(seg(t,3.35,3.8),1.6)) if t<7.3 else lerp(6,5,sm(seg(t,7.3,7.8)))
    if ru>0:
        key=round(rk,2)
        if key not in RAMP_CACHE: RAMP_CACHE[key]=to_np(down(ramp_layer(rk)))
        col,al=RAMP_CACHE[key]; place(img,col,al,0,(1-ru)*40,alpha=ru)
    # the drop: colour of 600 runs from its swatch up to the button
    du=seg(t,3.75,4.05)
    if 0<du<1:
        sx,sy=ramp_x(6),RY; ex,ey=BCX,BCY+BH/2
        px=lerp(sx,ex,eout(du)); py=lerp(sy,ey,eout(du))-math.sin(du*math.pi)*60
        cv2.circle(img,(int(px*4),int(py*4)),int(14*4),hx(G600)[::-1],-1,cv2.LINE_AA,shift=2)
    # button: flood from the bottom centre (fix) / drain back (reset)
    lift=ob(seg(t,5.45,5.9),1.5)*(1-sm(seg(t,7.0,7.35)))
    fl=sm(seg(t,3.98,4.5)); dr=sm(seg(t,7.35,8.1))
    h2,w2=B500a.shape[:2]; gy,gx=np.ogrid[0:h2,0:w2]
    d=np.sqrt((gx-w2/2)**2+((gy-h2)*2.2)**2); Rm=math.hypot(w2/2,h2*2.2)
    mfix=np.clip((fl*Rm*1.02-d)/(6*SS),0,1)
    if dr>0: mfix=mfix*np.clip(((1-dr)*Rm*1.02-d)/(6*SS),0,1)
    B=B500a*(1-mfix[...,None])+B600a*mfix[...,None]
    s=1+.035*lift; bw,bh=int(BW*s),int(BH*s)
    Bi=cv2.resize(B,(bw,bh),interpolation=cv2.INTER_AREA); al=Bi[...,3]/255.; col=Bi[...,[2,1,0]]*al[...,None]
    bx,by=BCX-bw/2,BCY-bh/2-10*lift
    if lift>0:
        sh=np.zeros((H,W),np.float32); cv2.rectangle(sh,(int(bx+20),int(by+20+14*lift)),(int(bx+bw-20),int(by+bh+10+14*lift)),1.,-1)
        img*=(1-.4*lift*cv2.GaussianBlur(sh,(0,0),18+10*lift))[...,None]
    place(img,col,al,bx,by)
    # sheen across the button after it passes
    shu=seg(t,5.6,6.3)
    if 0<shu<1:
        gx2=np.arange(bw,dtype=np.float32)[None,:]; gy2=np.arange(bh,dtype=np.float32)[:,None]
        band=np.exp(-((gx2+gy2*.6-lerp(-150,bw+150,sm(shu)))/40)**2)*al
        reg=img[int(by):int(by)+bh,int(bx):int(bx)+bw]; reg+=band[:reg.shape[0],:reg.shape[1],None]*70
    # fail outline pulse
    fu=seg(t,2.3,2.9)
    if 0<fu<1:
        lay=np.zeros_like(img); g=int(lerp(6,26,eout(fu)))
        cv2.rectangle(lay,(int(bx-g),int(by-g)),(int(bx+bw+g),int(by+bh+g)),RED[::-1],3,cv2.LINE_AA)
        img+=lay*(1-fu)
    # loupe: magnifies the frame under it, with the two sampled swatches
    la=sm(seg(t,0.5,0.9))*(1-sm(seg(t,5.7,6.1)))
    if la>0:
        lx,ly=loupe_pos(t); R=110; k=4.0
        src=np.clip(img,0,255).astype(np.uint8)
        M=np.float32([[k,0,R-lx*k],[0,k,R-ly*k]]); zoom=cv2.warpAffine(src,M,(2*R,2*R),flags=cv2.INTER_NEAREST).astype(np.float32)
        gy_,gx_=np.ogrid[0:2*R,0:2*R]; dm=np.sqrt((gx_-R)**2+(gy_-R)**2); m=np.clip(R-dm,0,1)
        # shadow
        sh=np.zeros((H,W),np.float32); cv2.circle(sh,(int(lx),int(ly+16)),R,1.,-1); img*=(1-.45*la*cv2.GaussianBlur(sh,(0,0),18))[...,None]
        x0,y0=int(lx-R),int(ly-R)
        xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
        if xb>xa and yb>ya:
            mm=m[ya-y0:yb-y0,xa-x0:xb-x0]*la; img[ya:yb,xa:xb]=img[ya:yb,xa:xb]*(1-mm[...,None])+zoom[ya-y0:yb-y0,xa-x0:xb-x0]*mm[...,None]
        cv2.circle(img,(int(lx*4),int(ly*4)),R*4,(255,255,255),int(6),cv2.LINE_AA,shift=2) if la>.5 else None
        cv2.line(img,(int(lx-14),int(ly)),(int(lx+14),int(ly)),(255,255,255),2,cv2.LINE_AA); cv2.line(img,(int(lx),int(ly-14)),(int(lx),int(ly+14)),(255,255,255),2,cv2.LINE_AA)
        # sampled swatches pop out of the loupe
        for j,(h_,a0) in enumerate((('FFFFFF',1.15),(G600 if t>4.3 else G500,1.25))):
            u=ob(seg(t,a0 if t<4.3 else a0+3.4,(a0 if t<4.3 else a0+3.4)+.35),1.5)*(1-sm(seg(t,2.75 if t<4.3 else 5.55,3.0 if t<4.3 else 5.8)))
            if u<=0: continue
            cxs,cys=lx+R+30+j*190*u, ly+R-46
            chip=Image.new('RGBA',(180*SS,64*SS),(0,0,0,0)); dc=ImageDraw.Draw(chip)
            dc.rounded_rectangle([0,0,chip.width-1,chip.height-1],14*SS,fill=(250,251,250,255),outline=(200,204,201,255),width=SS)
            dc.rounded_rectangle([10*SS,10*SS,54*SS,54*SS],10*SS,fill=hx(h_)+(255,),outline=(190,194,191,255),width=SS)
            dc.text((66*SS,16*SS),'#'+h_,font=FB(26*SS,'SemiBold'),fill=INK+(255,))
            chip=down(chip); col_,al_=to_np(chip); place(img,col_,al_,cxs,cys,alpha=min(1,u))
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
