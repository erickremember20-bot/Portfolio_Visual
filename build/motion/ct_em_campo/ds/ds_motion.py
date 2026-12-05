"""CT em Campo · seção Design System — "O sistema se monta".
Tudo vem do Figma do projeto (FtcQy17MpdYvRHuysCVNJj, páginas Styleguide e Library), sem valor inventado:
A) tipografia: os 13 text styles reais (Heading/h1..h9, Body/large..legal), com peso e tamanho
B) cor: as 4 rampas Core (blue, green, yellow, gray) e o token brand/cta subindo um degrau
   green-500 #009732 (3,84:1) -> green-600 #00892E (4,55:1)
C) estados: cta_primary (Default/Hover/Pressed/Disabled), cta_whatsapp e nav, com cursor
D) ícones da biblioteca
E) os componentes voam para os seus lugares exatos na página mobile real
1920x1080, 30 fps, loop sem costura (começa e termina no palco vazio).
Uso: python3 ds_motion.py OUT.mp4  |  AT=1.0,2.0 python3 ds_motion.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LD=HERE+'/L/'; LP=HERE+'/../L/'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/ds.mp4'
W,H,FPS,T=1920,1080,30,15.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.4): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
def F(n,s):
    p='/root/.fonts/'+n
    if not os.path.exists(p): p='/usr/share/fonts/opentype/inter/'+n
    return ImageFont.truetype(p,s)
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
BG=hx('141414')
# ---------------- data (Figma, read-only)
TS=[('Heading/h1','Barlow-ExtraBold.ttf','ExtraBold',44),('Heading/h2','Barlow-ExtraBold.ttf','ExtraBold',40),
    ('Heading/h3','Barlow-Bold.ttf','Bold',40),('Heading/h4','Barlow-Bold.ttf','Bold',36),('Heading/h5','Barlow-Bold.ttf','Bold',32),
    ('Heading/h6','Barlow-Bold.ttf','Bold',26),('Heading/h7','Inter-Bold.otf','Inter Bold',24),('Heading/h8','Barlow-Bold.ttf','Bold',20),
    ('Heading/h9','Barlow-Bold.ttf','Bold',18),('Body/large','Barlow-Regular.ttf','Regular',16),('Body/body','Barlow-Regular.ttf','Regular',14),
    ('Body/small','Barlow-Regular.ttf','Regular',12),('Body/legal','Barlow-Regular.ttf','Regular',10)]
RAMPS=[('blue',['e6ebff','b0c2ff','8aa4ff','547aff','3361ff','0039ff','0034e8','0028b5','001f8c','00186b']),
       ('green',['e6f5eb','b0dfbf','8acfa1','54b976','33ac5b','009732','00892e','006b24','00531c','003f15']),
       ('yellow',['fffee6','fffab0','fff88a','fff554','fff333','fff000','e8da00','b5aa00','8c8400','6b6500']),
       ('gray',['ffffff','e8e8e8','b6b6b6','626262','434343','141414','121212','0e0e0e','0b0b0b'])]
STEPS=[50,100,200,300,400,500,600,700,800,900]
# ---------------- compositing helpers (BGR float frame)
def pil2(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); return np.ascontiguousarray(a[...,[2,1,0]]), a[...,3]/255.
def blit(img,tex,cx,cy,s=1.,alpha=1.,rot=0.,shadow=0.,sh_off=14,sh_blur=22,clipx=None):
    bgr,a=tex
    if alpha<=0.004 or s<=0.004: return
    h,w=a.shape
    if s<.7:
        k=max(1,int(.7/s))
        if k>1:
            nw,nh=max(1,w//k),max(1,h//k); bgr=cv2.resize(bgr,(nw,nh),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)
            s*=w/nw; h,w=a.shape
    ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    pad=(sh_blur*3+abs(sh_off)+4) if shadow>0 else 4
    hw=(abs(w*s*ca)+abs(h*s*sa))/2+pad; hh=(abs(w*s*sa)+abs(h*s*ca))/2+pad
    X0,Y0,X1,Y1=int(max(0,cx-hw)),int(max(0,cy-hh)),int(min(W,cx+hw)),int(min(H,cy+hh))
    if X1<=X0 or Y1<=Y0: return
    A=np.float32([[ca*s,sa*s],[-sa*s,ca*s]]); tv=np.float32([cx-X0,cy-Y0])-A@np.float32([w/2,h/2])
    M=np.hstack([A,tv[:,None]]).astype(np.float32); size=(X1-X0,Y1-Y0)
    col=cv2.warpAffine(bgr,M,size,flags=cv2.INTER_LINEAR); al=cv2.warpAffine(a,M,size,flags=cv2.INTER_LINEAR)
    if clipx is not None:
        xs=np.arange(X0,X1)[None,:]; al=al*np.clip(clipx-xs,0,1)
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        sh=cv2.GaussianBlur(al,(0,0),max(.5,sh_blur)); sh=cv2.warpAffine(sh,np.float32([[1,0,0],[0,1,sh_off]]),size)
        sa_=(sh*shadow*alpha)[...,None]; reg[:]=reg*(1-sa_)
    aa=(al*alpha)[...,None]; reg[:]=reg*(1-aa)+col*aa
def ring(img,cx,cy,r,col,width,alpha):
    if alpha<=0.004 or r<=1: return
    m=np.zeros((H,W),np.float32); cv2.circle(m,(int(cx*16),int(cy*16)),int(r*16),1.0,max(1,int(width)),cv2.LINE_AA,shift=4)
    a=(m*alpha)[...,None]; img[:]=img*(1-a)+np.float32(col[::-1])*a
def ldi(n,d=LD): return Image.open(d+n+'.png').convert('RGBA')
def text_tex(s,font,fill,pad=6):
    b=font.getbbox(s); im=Image.new('RGBA',(b[2]+pad*2,b[3]+pad*2),(0,0,0,0)); ImageDraw.Draw(im).text((pad,pad),s,font=font,fill=fill); return im
# ---------------- stage background: surface-dark with the 8pt grid and two ambient lights
def build_bg():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    img=np.empty((H,W,3),np.float32); img[:]=np.float32(BG[::-1])
    g1=np.exp(-(((xx-260)/700)**2+((yy-120)/520)**2)); g2=np.exp(-(((xx-1700)/760)**2+((yy-1000)/560)**2))
    img+=g1[...,None]*np.float32([20,52,8])*.55+g2[...,None]*np.float32([60,16,0])*.5
    grid=((xx%48)<1)|((yy%48)<1); img[grid]+=5
    vig=1-.28*np.clip(np.sqrt(((xx-W/2)/(W*.7))**2+((yy-H/2)/(H*.75))**2),0,1); img*=vig[...,None]
    return img
BGI=build_bg()
# ---------------- A · typography
AA=pil2(text_tex('Aa',F('Barlow-Regular.ttf',300),(240,240,240,255)))
AAL=pil2(text_tex('Barlow',F('Barlow-Regular.ttf',34),(150,150,150,255)))
TSC=1.6
ROWS=[]; y=118
for i,(n,f,wn,sz) in enumerate(TS):
    if i==9: y+=26
    t=pil2(text_tex(n,F(f,int(round(sz*TSC))),(240,240,240,255),pad=2))
    m=pil2(text_tex('%s · %dpx'%(wn,sz),F('Barlow-Regular.ttf',24),(150,150,150,255),pad=2))
    hgt=sz*TSC*1.32+6; ROWS.append((t,m,y+hgt/2)); y+=hgt
TX0,TX1=740,1780
# ---------------- B · color
SW,SH_=300,66
def swatch(hexv,name):
    c=Image.new('RGBA',(SW,SH_),(0,0,0,0)); d=ImageDraw.Draw(c)
    rgb=hx(hexv); d.rounded_rectangle([0,0,SW-1,SH_-1],12,fill=rgb+(255,),outline=(255,255,255,40) if hexv in('141414','121212','0e0e0e','0b0b0b') else None,width=2)
    L=(.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2])/255; tc=(20,20,20,255) if L>.55 else (245,245,245,255)
    d.text((18,10),name,font=F('Barlow-SemiBold.ttf',22),fill=tc); d.text((18,36),'#'+hexv.upper(),font=F('Barlow-Regular.ttf',18),fill=tc)
    return pil2(c)
SWT=[[swatch(h,'%s-%d'%(n,STEPS[j])) for j,h in enumerate(hs)] for n,hs in RAMPS]
COLX=[360,760,1160,1560]; ROWY=lambda j: 178+j*80
TOKEN=pil2(text_tex('brand/cta',F('Barlow-SemiBold.ttf',30),(240,240,240,255)))
def ratio_tex(ok):
    c=Image.new('RGBA',(330,90),(0,0,0,0)); d=ImageDraw.Draw(c); col=(70,200,110,255) if ok else (240,80,60,255)
    d.text((0,0),'4,55:1' if ok else '3,84:1',font=F('Barlow-ExtraBold.ttf',56),fill=col)
    x=d.textlength('4,55:1' if ok else '3,84:1',font=F('Barlow-ExtraBold.ttf',56))+18
    d.text((x,22),'WCAG AA',font=F('Barlow-SemiBold.ttf',24),fill=col); x2=x+d.textlength('WCAG AA',font=F('Barlow-SemiBold.ttf',24))+12
    if ok: d.line([(x2,38),(x2+9,47),(x2+24,28)],fill=col,width=4)
    else: d.line([(x2+2,30),(x2+20,48)],fill=col,width=4); d.line([(x2+20,30),(x2+2,48)],fill=col,width=4)
    return pil2(c)
R_BAD,R_OK=ratio_tex(False),ratio_tex(True)
CTA_IM={k:ldi('cta_'+k) for k in ('default','hover','pressed','disabled')}
def cta_before():
    a=np.asarray(CTA_IM['default']).astype(np.float32); g=(a[...,1]>90)&(a[...,0]<80)&(a[...,3]>0)
    a[g,0]=0; a[g,1]=151; a[g,2]=50; return pil2(Image.fromarray(a.astype(np.uint8)))   # green-500 #009732
CTA_B=cta_before(); CTAT={k:pil2(v) for k,v in CTA_IM.items()}
# ---------------- C · states
WAT={k:pil2(ldi('wa_'+k)) for k in ('default','hover','pressed')}
NAVT={k:pil2(ldi('nav_'+k)) for k in ('default','hover','pressed')}
FS=F('Barlow-SemiBold.ttf',26)
STATE_T={k:pil2(text_tex(k,FS,(160,160,160,255))) for k in ('Default','Hover','Pressed','Disabled')}
NAME_T={n:pil2(text_tex(n,F('Barlow-SemiBold.ttf',26),(150,150,150,255))) for n in ('cta_primary','cta_whatsapp','nav')}
def cursor_tex():
    S=4; c=Image.new('RGBA',(40*S,56*S),(0,0,0,0)); d=ImageDraw.Draw(c)
    P=[(2,2),(2,42),(12,32),(19,49),(26,46),(19,30),(33,30)]; P=[(x*S,y*S) for x,y in P]
    d.polygon(P,fill=(20,20,20,255)); d.line(P+[P[0]],fill=(255,255,255,255),width=3*S,joint='curve')
    return pil2(c.resize((40,56),Image.LANCZOS))
CUR=cursor_tex()
# ---------------- D · icons + page elements
ICONS=[pil2(ldi('ic_%02d'%i)) for i in range(12)]
BADGE=pil2(ldi('badge')); THUMB=pil2(ldi('thumb')); WAM=pil2(ldi('wam_default'))
# ---------------- E · the real mobile page and the exact slots
MOB=Image.open(LP+'mobile.png').convert('RGBA'); PY0=2010; PH=2340
SLOTS={'cta':(48,2298,1032,2482),'badge':(96,2700,312,2958),'wam':(48,3836,1032,4346)}
def page_crop(holes=True):
    pg=MOB.crop((0,PY0,1080,PY0+PH)).copy()
    if holes:
        d=ImageDraw.Draw(pg); a=np.asarray(MOB.convert('RGB'))
        for k,(x0,y0,x1,y1) in SLOTS.items():
            ring_=np.concatenate([a[y0-6,x0:x1],a[y1+6,x0:x1]]); fill=tuple(int(v) for v in np.median(ring_,0))
            yy0,yy1=y0-PY0,min(PH-1,y1-PY0)
            d.rounded_rectangle([x0,yy0,x1,yy1],28,fill=fill+(255,))
            # dashed placeholder outline
            L=fill[0]*.3+fill[1]*.6+fill[2]*.1; oc=(120,120,120,255) if L>128 else (220,220,240,180)
            pts=[(x0,yy0),(x1,yy0),(x1,yy1),(x0,yy1),(x0,yy0)]
            for p,q in zip(pts,pts[1:]):
                Ln=math.hypot(q[0]-p[0],q[1]-p[1]); n=int(Ln/28)
                for i in range(0,n,2):
                    u0,u1=i/n,min(1,(i+1)/n); d.line([(p[0]+(q[0]-p[0])*u0,p[1]+(q[1]-p[1])*u0),(p[0]+(q[0]-p[0])*u1,p[1]+(q[1]-p[1])*u1)],fill=oc,width=5)
    return pg
SCR_W=440; PK=SCR_W/1080; SCR_H=int(PH*PK)
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],r,fill=255); o=im.copy(); o.putalpha(m); return o
PAGE_H=pil2(rounded(page_crop(True).resize((SCR_W,SCR_H),Image.LANCZOS),40))
PIECE={k:pil2(MOB.crop(v).resize((max(1,int((v[2]-v[0])*PK)),max(1,int((v[3]-v[1])*PK))),Image.LANCZOS)) for k,v in SLOTS.items()}
def phone():
    Wp,Hp=SCR_W+36,SCR_H+36; c=Image.new('RGBA',(Wp,Hp),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,Wp-1,Hp-1],58,fill=(16,17,18,255)); d.rounded_rectangle([3,3,Wp-4,Hp-4],55,outline=(70,72,76,255),width=3); return pil2(c)
PHONE=phone(); PC=(960,548)
def slot_center(k):
    x0,y0,x1,y1=SLOTS[k]; return (PC[0]-SCR_W/2+(x0+x1)/2*PK, PC[1]-SCR_H/2+((y0+y1)/2-PY0)*PK)
# ---------------- scene
CTA_STAGE=(960,400); CTA_S=1000/2400; WA_STAGE=(760,690); WA_S=560/1734; NAV_STAGE=(1290,690); NAV_S=150/400
CURSOR=[(6.7,1500,1000),(7.15,1090,425),(7.95,1090,425),(8.25,830,700),(8.85,830,700),(9.1,1300,700),(9.6,1300,700),(9.95,1700,560)]
def cur_pos(t):
    for a,b in zip(CURSOR,CURSOR[1:]):
        if a[0]<=t<=b[0]: u=sm((t-a[0])/(b[0]-a[0])); return lerp(a[1],b[1],u),lerp(a[2],b[2],u)
    return CURSOR[-1][1:] if t>CURSOR[-1][0] else CURSOR[0][1:]
def frame(t):
    t=t%T; img=BGI.copy()
    # ---- A typography
    out=sm(seg(t,2.9,3.45))
    ua=sm(seg(t,0.3,0.85))*(1-out)
    if ua>0:
        blit(img,AA,380,470-26*(1-ua)-60*out,1.,alpha=ua); blit(img,AAL,380,680-60*out,1.,alpha=ua*.9)
    for i,(tt,mt,yc) in enumerate(ROWS):
        u=seg(t,0.75+i*.09,1.25+i*.09); o=sm(seg(t,2.85+i*.025,3.3+i*.025))
        if u<=0 or o>=1: continue
        a=min(1,u*3)*(1-o); yy=yc+18*(1-eout(u))-50*o
        w=tt[1].shape[1]; x=TX0+w/2
        blit(img,tt,x,yy,1.,alpha=a,clipx=TX0+(w+20)*eout(u*1.2))
        blit(img,mt,TX1-mt[1].shape[1]/2,yy,1.,alpha=a*min(1,seg(t,1.0+i*.09,1.4+i*.09)))
        if i in (0,9):
            ly=int(yc-(TS[i][3]*TSC*1.32+6)/2-6); img[ly:ly+1,TX0:int(lerp(TX0,TX1,eout(u)))]=img[ly:ly+1,TX0:int(lerp(TX0,TX1,eout(u)))]*(1-.5*a)+np.float32([70,70,70])*.5*a
    # ---- B color (camera push on the green ramp during the token fix)
    cin=seg(t,3.25,4.4); cout=sm(seg(t,6.15,6.65)); fix=sm(seg(t,5.35,5.85))
    push=sm(seg(t,4.45,5.0))*(1-sm(seg(t,5.95,6.4)))
    if cin>0 and cout<1:
        Z=lerp(1,1.32,push); FX,FY=lerp(960,880,push),lerp(540,ROWY(5)+40,push)
        def P(x,y): return ((x-FX)*Z+W/2,(y-FY)*Z+H/2)
        for ci,(n,hs) in enumerate(RAMPS):
            dim=1-.85*push if ci!=1 else 1
            shift=(0 if ci<=1 else 760*push)+(-200*push if ci==0 else 0)
            for j in range(len(hs)):
                u=seg(t,3.25+ci*.12+j*.035,3.65+ci*.12+j*.035)
                if u<=0: continue
                X,Y=P(COLX[ci]+shift,ROWY(j)+30*(1-eout(u))+80*cout)
                hi=(ci==1 and j in(5,6))
                blit(img,SWT[ci][j],X,Y,Z*lerp(.9,1,ob(u)),alpha=min(1,u*3)*dim*(1-cout),shadow=.3 if hi else 0,sh_off=8,sh_blur=14)
        tk=sm(seg(t,4.7,5.1))*(1-cout)
        if tk>0:
            # token chip with an alias wire to the ramp step it points at
            jy=lerp(ROWY(5),ROWY(6),fix)
            sx,sy=P(COLX[1]+SW/2+8,jy); tx,ty=P(COLX[1]+SW/2+170,ROWY(5)+40)
            m=np.zeros((H,W),np.float32);
            pts=np.array([[sx,sy],[ (sx+tx)/2,sy],[(sx+tx)/2,ty],[tx-10,ty]],np.float32)
            cv2.polylines(m,[np.int32(pts*16)],False,1.,2,cv2.LINE_AA,shift=4); a_=(m*tk)[...,None]; img[:]=img*(1-a_)+np.float32([200,200,200])*a_
            for (px,py) in ((sx,sy),):
                cv2.circle(img,(int(px),int(py)),6,(220,220,220),-1,cv2.LINE_AA)
            blit(img,TOKEN,tx+TOKEN[1].shape[1]/2*Z*.8,ty,Z*.8,alpha=tk)
            rx,ry=tx+175*Z*.8,ty+70*Z*.8
            blit(img,R_BAD,rx,ry,Z*.75,alpha=tk*(1-fix)); blit(img,R_OK,rx,ry,Z*.75,alpha=tk*fix)
            bx,by=tx+250*Z*.8,ty+170*Z*.8
            blit(img,CTA_B,bx,by,Z*.8*500/2400,alpha=tk*(1-fix),shadow=.35,sh_off=10,sh_blur=16)
            blit(img,CTAT['default'],bx,by,Z*.8*500/2400,alpha=tk*fix)
            if 0<fix<1: ring(img,*P(COLX[1],ROWY(6)),(20+180*fix)*Z,(255,238,0),3,(1-fix)*.8)
    # ---- C states: cta_primary, cta_whatsapp, nav — driven by the cursor
    sin=seg(t,6.55,7.05); sout=sm(seg(t,10.55,11.15))
    if sin>0 and t<12.0:
        ci=ob(sin)
        st='default'
        if 7.1<t<8.0: st='hover'
        if 7.45<t<7.7: st='pressed'
        if 9.62<t<10.25: st='disabled'
        prs=1-.025*math.sin(math.pi*seg(t,7.45,7.7))
        fly=sm(seg(t,10.9,11.6))     # the CTA flies into its slot on the page
        cx,cy=lerp(CTA_STAGE[0],slot_center('cta')[0],fly),lerp(CTA_STAGE[1],slot_center('cta')[1],fly)
        sc=lerp(CTA_S*ci*prs, (SLOTS['cta'][2]-SLOTS['cta'][0])*PK/2400, fly)
        land=seg(t,11.5,11.7)
        blit(img,CTAT[st],cx,cy,sc,alpha=1-land,shadow=.45*(1-fly*.6),sh_off=lerp(16,4,fly),sh_blur=lerp(26,6,fly))
        if land>0 and t<12.0: pass
        la=min(1,sin*2)*(1-sout)
        names=('Default','Hover','Pressed','Disabled'); sn={'default':'Default','hover':'Hover','pressed':'Pressed','disabled':'Disabled'}[st]
        blit(img,NAME_T['cta_primary'],CTA_STAGE[0]-430,CTA_STAGE[1]-110,1.,alpha=la)
        blit(img,STATE_T[sn],CTA_STAGE[0]+440-STATE_T[sn][1].shape[1]/2,CTA_STAGE[1]-110,1.,alpha=la)
        if 7.45<t<8.0: pu=seg(t,7.45,8.0); ring(img,1090,425,(10+70*pu),(255,255,255),3,(1-pu)*.8)
        # secondary + nav
        w2='default'
        if 8.2<t<8.9: w2='hover'
        if 8.5<t<8.7: w2='pressed'
        n2='default'
        if 9.05<t<9.6: n2='hover'
        if 9.3<t<9.48: n2='pressed'
        s2=ci*(1-sout)
        blit(img,WAT[w2],WA_STAGE[0],WA_STAGE[1],WA_S*s2,alpha=min(1,sin*2)*(1-sout),shadow=.4,sh_off=12,sh_blur=20)
        blit(img,NAVT[n2],NAV_STAGE[0],NAV_STAGE[1],NAV_S*s2,alpha=min(1,sin*2)*(1-sout),shadow=.4,sh_off=12,sh_blur=20)
        for nm,(x,y),stv in (('cta_whatsapp',WA_STAGE,w2),('nav',NAV_STAGE,n2)):
            blit(img,NAME_T[nm],x,y-110,1.,alpha=la); s_=sn_=stv.capitalize(); blit(img,STATE_T[s_],x,y+110,1.,alpha=la)
        if 8.5<t<9.0: pu=seg(t,8.5,9.0); ring(img,830,700,(10+60*pu),(255,255,255),3,(1-pu)*.8)
        if 9.3<t<9.8: pu=seg(t,9.3,9.8); ring(img,1300,700,(8+40*pu),(255,255,255),3,(1-pu)*.8)
    # ---- D icons + page elements
    iin=seg(t,9.9,10.8); iout=sm(seg(t,10.7,11.3))
    if iin>0 and iout<1:
        n=len(ICONS); x0=960-(n-1)*88/2
        for i,ic in enumerate(ICONS):
            u=seg(t,9.9+i*.045,10.3+i*.045)
            if u<=0: continue
            tx_,ty_=x0+i*88,905
            fx,fy=lerp(tx_,PC[0],iout),lerp(ty_,PC[1],iout)
            blit(img,ic,fx,fy,.62*ob(u)*(1-.7*iout),alpha=min(1,u*3)*(1-iout))
    # ---- E the page: slots on the real mobile page receive the components
    pin=seg(t,10.75,11.3); pout=sm(seg(t,13.7,14.4))
    if pin>0 and pout<1:
        s=ob(pin,1.1)*(1-.06*pout); a=min(1,pin*2)*(1-pout)
        X,Y=PC; blit(img,PHONE,X,Y,s,alpha=a,shadow=.5,sh_off=20,sh_blur=30); blit(img,PAGE_H,X,Y,s,alpha=a)
        # badge and whatsapp card fly in from the stage edges
        for k,tex,src,t0,sc0 in (('badge',BADGE,(330,300),11.45,.5),('wam',WAM,(1600,760),11.75,.42)):
            u=sm(seg(t,t0,t0+.6));
            if u<=0: continue
            dx,dy=slot_center(k); tw=(SLOTS[k][2]-SLOTS[k][0])*PK/tex[1].shape[1]
            land=seg(t,t0+.55,t0+.75)
            blit(img,tex,lerp(src[0],dx,u),lerp(src[1],dy,u),lerp(sc0,tw,u),alpha=a*(1-land)*min(1,seg(t,t0,t0+.15)*3),shadow=.4*(1-u),sh_off=12,sh_blur=20)
            if land>0:
                cx_,cy_=slot_center(k); blit(img,PIECE[k],cx_,cy_,1.,alpha=a*land)
                if land<1: ring(img,cx_,cy_,(40+160*land),(255,238,0),3,(1-land)*.6)
        land=seg(t,11.5,11.7)
        if land>0:
            cx_,cy_=slot_center('cta'); blit(img,PIECE['cta'],cx_,cy_,1.,alpha=a*land)
            if land<1: ring(img,cx_,cy_,(40+160*land),(255,238,0),3,(1-land)*.6)
    o=img+np.random.default_rng(int(t*FPS)).normal(0,1.5,(H,W))[...,None]
    # cursor on top
    if 6.7<t<10.0:
        ca=min(1,seg(t,6.7,6.95)*4,seg(t,10.0,9.75)*4) if t>9.75 else min(1,seg(t,6.7,6.95)*4)
        x,y=cur_pos(t); blit(o,CUR,x+20,y+28,1.,alpha=ca,shadow=.5,sh_off=4,sh_blur=4)
    return o
if __name__=='__main__':
    at_=os.environ.get('AT')
    if at_:
        os.makedirs(OUT,exist_ok=True)
        for tt in at_.split(','): cv2.imwrite(OUT+'/d_%s.png'%tt,frame(float(tt)).clip(0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(round(T*FPS))): p.stdin.write(frame(i/FPS).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
