"""Capa da Home · Case Canaltech Branding (Podcast Canaltech + CT News).
Storyboard: a marca Canaltech construída à mão (linhas de construção nos vértices reais) -> uma costura de luz
divide a tela (midnight Podcast | vermelho CT News) -> a marca se duplica e gira virando os dois símbolos ->
o sistema de cada marca aparece (pattern, cores, tipo) -> o ✦ da IA desce pela costura -> as peças reais caem
no lugar -> hold -> tudo volta para a marca. 9 s, 1920x1080, 30 fps, loop sem costura.
Uso: python3 capa_home.py OUT.mp4   |   AT=0.5,2.6 python3 capa_home.py OUTDIR (stills)"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LD=HERE+'/L/'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/capa_home.mp4'
W,H,FPS,T=1920,1080,30,9.0
SS=float(os.environ.get('SS','1'))
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.5): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def ein(u): u=clamp(u); return u*u*u
def lerp(a,b,u): return a+(b-a)*u
def hexc(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
MID=hexc('0A1033'); RED=hexc('FF2A1F'); CYAN=hexc('00D6E8'); VIO=hexc('8B5CF6'); WHITE=np.float32([255,255,255])
CTB1=hexc('4DB2F7'); CTB2=hexc('2A8FE0'); CTC=hexc('3FA9F5')
RNG=np.random.default_rng(11)
GRAIN=RNG.normal(0,1.8,(H,W,1)).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def radial(cx,cy,r): return np.clip(1-np.sqrt((xx-cx)**2+(yy-cy)**2)/r,0,1)
# ---------------- backgrounds
BG_CT=(CTB2[None,None,:]+(CTB1-CTB2)[None,None,:]*(radial(960,500,1100)**1.2)[...,None])
BG_PC=MID[None,None,:]+np.float32([60,40,10])[None,None,:]*(radial(480,520,700)**2)[...,None]\
      +(VIO-MID)[None,None,:]*.22*(radial(860,120,620)**2)[...,None]
BG_CN=RED[None,None,:]*(1-.10*np.clip(np.sqrt(((xx-1440)/900)**2+((yy-560)/700)**2),0,1))[...,None]\
      +np.float32([40,60,255-255])[None,None,:]*0+np.float32([30,50,0])[None,None,:]*(radial(1440,500,520)**2)[...,None]
def loadp(n): return np.asarray(Image.open(LD+n).convert('RGBA')).astype(np.float32)
PPC=loadp('pat_pc_planet.png')[...,[2,1,0]]
PCN=loadp('pat_ctn_grid.png')[...,[2,1,0]]
# podcast pattern: planet centred in the left half, scaled 0.78
def place(src,sc,cx,cy):
    h,w=src.shape[:2]; M=np.float32([[sc,0,cx-w*sc/2],[0,sc,cy-h*sc/2]])
    return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
PAT_PC=place(PPC,.80,480,560)
PAT_CN=PCN.copy()
# ---------------- texture helpers
def pil2(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32)
    return np.ascontiguousarray(a[...,[2,1,0]]), a[...,3]/255.
def fitw(im,w): return im.resize((int(w),int(round(im.height*w/im.width))),Image.LANCZOS)
def fith(im,h): return im.resize((int(round(im.width*h/im.height)),int(h)),Image.LANCZOS)
def blit(img,tex,cx,cy,sx=1.,sy=None,alpha=1.,rot=0.,shadow=0.,sh_off=14,sh_blur=22):
    """composite texture centred at (cx,cy) with scale (sx,sy), rotation (deg, ccw) and optional soft shadow"""
    if sy is None: sy=sx
    bgr,a=tex
    if alpha<=0.004 or abs(sx)<=0.005 or sy<=0.005: return
    h,w=a.shape; ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    hw=(abs(w*sx*ca)+abs(h*sy*sa))/2+sh_blur*3+abs(sh_off)+4; hh=(abs(w*sx*sa)+abs(h*sy*ca))/2+sh_blur*3+abs(sh_off)+4
    X0,Y0,X1,Y1=int(max(0,cx-hw)),int(max(0,cy-hh)),int(min(W,cx+hw)),int(min(H,cy+hh))
    if X1<=X0 or Y1<=Y0: return
    # map: dst = R*S*(src - c_src) + (cx,cy) - (X0,Y0)
    A=np.float32([[ca*sx, sa*sy],[-sa*sx, ca*sy]])
    tvec=np.float32([cx-X0,cy-Y0])-A@np.float32([w/2,h/2])
    M=np.hstack([A,tvec[:,None]]).astype(np.float32)
    big=max(abs(sx),sy)
    fl=cv2.INTER_AREA if big<0.7 and rot==0 else cv2.INTER_LINEAR
    if big<0.7 and rot!=0:
        k=max(1,int(1/big));
        if k>1:
            bgr=cv2.resize(bgr,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA)
            M[:,:2]*=k
    size=(X1-X0,Y1-Y0)
    col=cv2.warpAffine(bgr,M,size,flags=fl,borderMode=cv2.BORDER_CONSTANT)
    al=cv2.warpAffine(a,M,size,flags=fl,borderMode=cv2.BORDER_CONSTANT)
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        s=cv2.GaussianBlur(al,(0,0),sh_blur)
        Ms=np.float32([[1,0,0],[0,1,sh_off]]); s=cv2.warpAffine(s,Ms,size)
        sa_=(s*shadow*alpha)[...,None]; reg[:]=reg*(1-sa_)
    aa=(al*alpha)[...,None]; reg[:]=reg*(1-aa)+col*aa
def stroke_line(img,p0,p1,col,width,alpha):
    if alpha<=0.004: return
    m=np.zeros((H,W),np.float32)
    cv2.line(m,(int(p0[0]*4),int(p0[1]*4)),(int(p1[0]*4),int(p1[1]*4)),1.0,int(width),cv2.LINE_AA,shift=2)
    a=(m*alpha)[...,None]; img[:]=img*(1-a)+col*a
def disk(img,cx,cy,r,col,alpha,soft=0.):
    if alpha<=0 or r<=0.3: return
    pad=int(r+soft*3+4); X0,Y0,X1,Y1=max(0,int(cx-pad)),max(0,int(cy-pad)),min(W,int(cx+pad)),min(H,int(cy+pad))
    if X1<=X0 or Y1<=Y0: return
    m=np.zeros((Y1-Y0,X1-X0),np.float32)
    cv2.circle(m,(int((cx-X0)*16),int((cy-Y0)*16)),int(r*16),1.0,-1,cv2.LINE_AA,shift=4)
    if soft>0: m=cv2.GaussianBlur(m,(0,0),soft)
    a=(m*alpha)[...,None]; img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+col*a
def ring(img,cx,cy,r,col,width,alpha,a0=0.,a1=360.):
    if alpha<=0.004 or a1<=a0: return
    m=np.zeros((H,W),np.float32)
    cv2.ellipse(m,(int(cx*16),int(cy*16)),(int(r*16),int(r*16)),-90,a0,a1,1.0,int(width),cv2.LINE_AA,shift=4)
    a=(m*alpha)[...,None]; img[:]=img*(1-a)+col*a
# ---------------- Canaltech mark (vector, from the Figma symbol 33:51638; 40 units = circle)
WS=[(23.28,0.0037),(19.23,0.0037),(19.23,0),(0,0),(0,16.59),(19.23,16.59),(19.23,4.1287),(23.28,4.1287)]; WO=(8.286,11.695)
BS=[(10.88,12.41),(10.817,7.533),(10.807,7.525),(10.807,0),(0,0),(0,8.07),(6.72,8.07)]; BO=(12.51,15.95)
S0=18.0   # px per unit at full size
def mark_tex(S=S0*2,circle=False):
    K=4; n=int(40*S*K); im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im)
    if circle: d.ellipse([0,0,n-1,n-1],fill=(0x3F,0xA9,0xF5,255))
    d.polygon([((WO[0]+x)*S*K,(WO[1]+y)*S*K) for x,y in WS],fill=(0xF2,0xF2,0xF2,255))
    d.polygon([((BO[0]+x)*S*K,(BO[1]+y)*S*K) for x,y in BS],fill=(0x1C,0x1C,0x1C,255))
    im=im.resize((n//K,n//K),Image.LANCZOS)
    return pil2(im)
MARK=mark_tex()           # 2x supersampled glyph in a 40u box; blit at scale .5 = full size
VERTS=[(WO[0]+x,WO[1]+y) for x,y in WS if not (x==19.23 and y in (0.0037,))]+[(BO[0]+x,BO[1]+y) for x,y in BS if (x,y) not in [(10.817,7.533),(10.807,7.525)]]
def u2p(u,cx,cy,S): return (cx+(u[0]-20)*S, cy+(u[1]-20)*S)
# ---------------- brand symbols & system
PCS=Image.open(LD+'pc_sym.png').convert('RGBA'); CNS=Image.open(LD+'ctn_sym.png').convert('RGBA')
SYM={'pc':pil2(fitw(PCS,600)),'ctn':pil2(fitw(CNS,800))}  # blit at .5 => 300 / 400 px wide
SYMW={'pc':300,'ctn':400}
SIDE={'pc':480,'ctn':1440}
SYM_Y=330; HEAD_Y=118; HEAD_S={'pc':.37,'ctn':.40}
SW={'pc':['3FA9F5','0A1033','00D6E8','FF4F8B','FFD02B'],'ctn':['FF2A1F','0D0D10','FFFFFF','2A2B31']}
RINGED={'pc':'0A1033','ctn':'FF2A1F'}
def font(n,s): return ImageFont.truetype('/root/.fonts/'+n,s)
def aa_tex(fn,size):
    f=font(fn,size); bb=f.getbbox('Aa'); im=Image.new('RGBA',(bb[2]+20,bb[3]+20),(0,0,0,0))
    ImageDraw.Draw(im).text((10-bb[0],10-bb[1]+bb[1]),'Aa',font=f,fill=(255,255,255,255)); return pil2(im.crop(im.getbbox()))
AA={'pc':[aa_tex('BigShouldersDisplay-900.ttf',150),aa_tex('Barlow-Bold.ttf',112)],
    'ctn':[aa_tex('BigShouldersDisplay-900.ttf',150),aa_tex('Barlow-Bold.ttf',112)]}
# ---------------- pieces (real files), with frame/border and rounded corners
def card(im,w=None,h=None,border=0,bcol=(255,255,255,255),stroke=None,r=12):
    im=fitw(im,w) if w else fith(im,h)
    b=border; c=Image.new('RGBA',(im.width+2*b,im.height+2*b),(0,0,0,0)); d=ImageDraw.Draw(c)
    if b: d.rounded_rectangle([0,0,c.width-1,c.height-1],r+b,fill=bcol)
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],r,fill=255)
    c.paste(im,(b,b),m)
    if stroke: ImageDraw.Draw(c).rounded_rectangle([b,b,c.width-1-b,c.height-1-b],r,outline=stroke,width=2)
    return pil2(c)
L=lambda n: Image.open(LD+n+'.png').convert('RGBA')
PST=(255,255,255,46)
PIECES={'pc':[  # (tex, cx, cy, rot)  order = landing order
    (card(L('pc_capa'),w=600,stroke=PST),600,425,2),
    (card(L('pc_story'),h=600,stroke=PST,r=16),262,600,-5),
    (card(L('pc_top'),w=520,stroke=PST,r=8),610,815,-1.5)],
  'ctn':[
    (card(L('ctn_yt'),w=600,border=4),1440,395,2),
    (card(L('ctn_left'),h=380,border=4,r=8),1105,700,-4),
    (card(L('ctn_right'),h=380,border=4,r=8),1775,700,4),
    (card(L('ctn_top'),w=520,border=4,r=8),1442,688,-1),
    (card(L('ctn_mob'),w=430,border=4,r=8),1442,880,1)]}
# ---------------- ✦ sparkle (approved style: curved 4-point star, cyan -> violet)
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
    colr=CYAN*(1-u)+VIO*u
    x0,y0=int(cx-S/2),int(cy-S/2)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+S),min(H,y0+S)
    if X1<=X0 or Y1<=Y0: return
    a=m[Y0-y0:Y1-y0,X0-x0:X1-x0,None]*alpha
    img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+colr[Y0-y0:Y1-y0,X0-x0:X1-x0]*a
# ---------------- timeline
TL=dict(lines=(0.15,1.05), lines_out=(0.95,1.3), seam=(1.15,1.4), flood=(1.3,2.05), split=(1.3,2.15),
        flip=(1.55,2.05), sys_in=(2.15,3.0), ai=(3.05,3.65), sys_out=(3.1,3.6), head=(3.2,3.75),
        land0=3.55, land_dt=.11, land_d=.62, hold=(4.6,7.1), coll=(7.05,7.6), head_back=(7.35,7.95),
        unflip=(7.75,8.2), merge=(7.85,8.6), recede=(7.8,8.55), circ_back=(8.35,8.75))
def scene(t):
    # --- background: CT blue; left/right floods from the seam
    fl=sm(seg(t,*TL['flood']))*(1-sm(seg(t,*TL['recede'])))
    img=BG_CT.copy()
    if fl>0:
        half=fl*960+2
        m=np.clip((half-np.abs(xx-960))/2.0+.5,0,1)   # soft-edged band growing from the seam
        left=(xx<960)[...,None]
        base=np.where(left,BG_PC,BG_CN)
        # pattern reveal (system phase) -> stays dimmer under the pieces
        pr=sm(seg(t,2.2,2.9))*(1-sm(seg(t,7.6,8.2)))
        if pr>0:
            dim=lerp(1.,.55,sm(seg(t,3.3,4.2)))
            rad_pc=np.clip((pr*1150-np.sqrt((xx-480)**2+(yy-SYM_Y)**2))/120,0,1)
            rad_cn=np.clip((pr*1150-np.sqrt((xx-1440)**2+(yy-SYM_Y)**2))/120,0,1)
            pm=np.where(left[...,0],rad_pc*dim,rad_cn*min(1,dim+.25))[...,None]
            base=base*(1-pm)+np.where(left,PAT_PC,PAT_CN)*pm
        img=img*(1-m[...,None])+base*m[...,None]
    img+=GRAIN
    # --- seam light (draws top->bottom, then stays as a hairline between the halves)
    us=sm(seg(t,*TL['seam'])); ur=1-sm(seg(t,*TL['recede']))
    if us>0 and ur>0:
        y1=us*H; a=.85*(1-.65*sm(seg(t,1.6,2.1)))*ur
        stroke_line(img,(960,0),(960,y1),WHITE,3,a)
        gl=np.zeros((H,W),np.float32); cv2.line(gl,(960,0),(960,int(y1)),1.0,10); gl=cv2.GaussianBlur(gl,(0,0),14)
        ga=(gl*.55*a)[...,None]; img[:]=img*(1-ga)+WHITE*ga
    # --- construction lines + circle guide + anchors (hand-made core)
    ul=seg(t,*TL['lines']); uo=1-sm(seg(t,*TL['lines_out']))
    if ul>0 and uo>0:
        al=.6*uo
        xs=sorted(set(round(v[0],1) for v in VERTS)); ys=sorted(set(round(v[1],1) for v in VERTS))
        for i,xv in enumerate(xs):
            u=sm(seg(ul,i*.05,.55+i*.05)); X=960+(xv-20)*S0
            stroke_line(img,(X,540-u*560),(X,540+u*560),WHITE,1.6,al)
        for i,yv in enumerate(ys):
            u=sm(seg(ul,.08+i*.05,.63+i*.05)); Y=540+(yv-20)*S0
            stroke_line(img,(960-u*1000,Y),(960+u*1000,Y),WHITE,1.6,al)
        ring(img,960,540,20*S0,WHITE,2,al*1.2,0,360*sm(seg(ul,.15,.85)))
        for i,v in enumerate(VERTS):
            ua=ob(seg(ul,.3+i*.03,.55+i*.03))
            if ua>0:
                p=u2p(v,960,540,S0); r=5*ua
                cv2.rectangle(img,(int(p[0]-r),int(p[1]-r)),(int(p[0]+r),int(p[1]+r)),(255,255,255),1,cv2.LINE_AA)
    # --- the Canaltech circle (fades as the mark splits, returns at the end)
    ca=1-sm(seg(t,1.25,1.6))+sm(seg(t,*TL['circ_back']))
    if ca>0:
        disk(img,960,560,20*S0,np.float32([0,0,0]),.10*min(1,ca),soft=26)
        disk(img,960,540,20*S0,CTC,min(1,ca))
        ring(img,960,540,20*S0-1,WHITE,2,.16*min(1,ca))
    # --- mark -> two symbols
    usp=sm(seg(t,*TL['split'])); umg=sm(seg(t,*TL['merge']))
    pos=usp*(1-umg)           # 0 = centre, 1 = sides
    ufl=seg(t,*TL['flip']); ufb=seg(t,*TL['unflip'])
    fv=ufl if t<5 else 1-ufb  # flip progress (0 mark, 1 symbol)
    uh=sm(seg(t,*TL['head']))*(1-sm(seg(t,*TL['head_back'])))
    for k in ('pc','ctn'):
        if pos<=0.001 and k=='ctn': continue
        cx=lerp(960,SIDE[k],pos); cy=lerp(540,SYM_Y,pos)
        cx=cx; cy=lerp(cy,HEAD_Y,uh)
        ang=math.pi*clamp(fv); sxm=abs(math.cos(ang))
        if fv<.5:   # still the mark, shrinking toward symbol width
            sc=lerp(.5,.5*SYMW[k]/(23.28*S0),sm(clamp(pos*1.4)))
            blit(img,MARK,cx,cy,sc*sxm,sc,shadow=.25 if pos>0 else 0,sh_off=10,sh_blur=16)
        else:
            sc=.5*lerp(1,HEAD_S[k],uh)
            blit(img,SYM[k],cx,cy,sc*sxm,sc,shadow=.35,sh_off=12,sh_blur=18)
        if 0.05<fv<0.95:   # glint on the turning edge
            g=(1-abs(math.cos(ang)))*.5
            ew=SYMW[k]/2*sxm
            stroke_line(img,(cx+ew,cy-110),(cx+ew,cy+110),WHITE,3,g*.7)
    if pos<=0.001:
        blit(img,MARK,960,540,.5)
    # --- system: swatches + type
    si=seg(t,*TL['sys_in']); so=sm(seg(t,*TL['sys_out']))
    if si>0 and so<1:
        for k in ('pc','ctn'):
            n=len(SW[k]); x0=SIDE[k]-(n-1)*38
            for i,hx in enumerate(SW[k]):
                u=ob(seg(si,i*.07,.45+i*.07)); u*=1-so
                if u<=0: continue
                col=hexc(hx); X=x0+i*76; Y=600
                disk(img,X,Y+5,28*u,np.float32([0,0,0]),.25,soft=6)
                disk(img,X,Y,28*u,col,1)
                if hx==RINGED[k] or hx=='FFFFFF': ring(img,X,Y,28*u,WHITE if hx!='FFFFFF' else hexc('D8D8D8'),2,.9)
            for j,tx in enumerate(AA[k]):
                u=ob(seg(si,.35+j*.1,.8+j*.1))*(1-so)
                if u<=0: continue
                X=SIDE[k]+(-95 if j==0 else 105); blit(img,tx,X,770+(0 if j==0 else 12),u,alpha=min(1,u*1.5))
    # --- ✦ AI runs down the seam
    ua=seg(t,*TL['ai'])
    if 0<ua<1:
        y=lerp(-80,H+80,sm(ua)); a=min(1,ua*6,(1-ua)*6)
        gl=np.zeros((H,W),np.float32); cv2.line(gl,(960,int(max(0,y-260))),(960,int(y)),1.0,6); gl=cv2.GaussianBlur(gl,(0,0),10)
        ga=(gl*.8*a)[...,None]; img[:]=img*(1-ga)+(CYAN*.5+VIO*.5)*ga
        sparkle(img,960,y,46,ua*2.4,a)
    # --- pieces land (from the header symbol) / collapse back
    uc=seg(t,*TL['coll'])
    for k in ('pc','ctn'):
        for i,(tex,px,py,rot) in enumerate(PIECES[k]):
            t0=TL['land0']+i*TL['land_dt']+(0.05 if k=='ctn' else 0)
            u=seg(t,t0,t0+TL['land_d'])
            if u<=0: continue
            c=seg(uc,i*.08,.55+i*.08)
            if c>=1: continue
            fl_=math.sin(2*math.pi*(t-4.6)/2.5+i*1.3+(k=='ctn'))*3*sm(seg(t,4.5,5.0))*(1-sm(seg(t,6.9,7.1)))
            pu=sm(u); su=ob(u,1.3)
            ec=ein(c)
            X=lerp(lerp(SIDE[k],px,pu),SIDE[k],ec); Y=lerp(lerp(HEAD_Y,py,pu),HEAD_Y,ec)+fl_
            s=lerp(lerp(.12,1,su),.12,ec); r=lerp(rot+10*(1 if i%2 else -1),rot,pu)
            blit(img,tex,X,Y,s,alpha=min(1,u*5)*(1-ec**2),rot=r,shadow=.42*min(1,u*2)*(1-ec),sh_off=lerp(30,14,pu),sh_blur=lerp(30,20,pu))
    return img
# ---------------- camera: gentle push on the hold, centred, clamped
CAM=[(0,960,540,1.0),(4.4,960,540,1.0),(7.0,960,548,1.03),(7.9,960,540,1.0),(9,960,540,1.0)]
def cam(t):
    for a,b in zip(CAM,CAM[1:]):
        if a[0]<=t<=b[0]:
            u=sm((t-a[0])/(b[0]-a[0])); return lerp(a[1],b[1],u),lerp(a[2],b[2],u),math.exp(lerp(math.log(a[3]),math.log(b[3]),u))
    return CAM[-1][1:]
def warp(img,t):
    cx,cy,z=cam(t); hw,hh=W/2/z,H/2/z; cx=min(max(cx,hw),W-hw); cy=min(max(cy,hh),H-hh)
    M=np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT),z
def render(t):
    t=t%T
    img=scene(t); o,z=warp(img,t)
    if z>1.01: bl=cv2.GaussianBlur(o,(0,0),1.0); o=o+(o-bl)*min(.3,(z-1)*6)
    return o
if __name__=='__main__':
    at_=os.environ.get('AT')
    if at_:
        os.makedirs(OUT,exist_ok=True)
        for tt in at_.split(','): cv2.imwrite(OUT+'/k_%s.png'%tt,render(float(tt)).clip(0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): p.stdin.write(render(i/FPS).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
