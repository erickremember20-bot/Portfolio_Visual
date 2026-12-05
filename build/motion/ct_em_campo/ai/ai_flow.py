"""CT em Campo · fluxo de IA — "Revelação".
Roteiro (12 s, loop):
  0.0  conversa da campanha vazia (interface genérica, sem marca de terceiros)
  0.4  o logo CT em Campo entra como anexo (+2 referências: a geração real usou 3 imagens)
  0.9  o prompt REAL da geração fa9ada73 (Higgsfield, 12/08/2026) é digitado
  3.5  enviar: a mensagem sobe, a chamada MCP generate_image acende com o anel ciano→violeta
  4.1  um feixe leva o pedido até a tela de geração; a câmera vai junto
  4.6  a imagem nasce como pontos com as cores dela e a lâmina de luz revela a foto final
  5.9  a câmera abre: as outras 5 imagens da campanha se revelam (as 6 reais da página Projeto do Figma)
  7.7  as imagens viram fila; cada uma ganha o layout da peça de feed real em volta dela (resultado no mundo)
 10.5  a câmera volta para a conversa, que se limpa: o primeiro quadro de novo
Uso: python3 ai_flow.py OUT.mp4  |  AT=1.0,5.0 python3 ai_flow.py OUTDIR"""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); LP=HERE+'/../L/'; AL=HERE+'/L/'
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/ai_flow.mp4'
W,H,FPS,T=1920,1080,30,12.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.3): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def eout(u): u=clamp(u); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
FI='/usr/share/fonts/opentype/inter/Inter-%s.otf'; FM='/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
def F(st,sz): return ImageFont.truetype(FI%st,sz)
# ------------------------------------------------------------------ camera (world -> screen)
# keys: (t, cx, cy, zoom); log-zoom interpolation with smootherstep, holds between keys
CAM=[(0.0,-720,0,1.18),(0.7,-720,0,1.18),(1.6,-720,20,1.24),(3.3,-720,20,1.24),(3.9,-720,0,1.18),
     (5.05,250,-205,1.7),(5.8,250,-205,1.7),(6.7,900,0,.86),(7.6,900,0,.86),(8.5,900,30,.80),(10.3,900,30,.84),
     (11.35,-720,0,1.18),(12.0,-720,0,1.18)]
def cam(t):
    for i in range(len(CAM)-1):
        a,b=CAM[i],CAM[i+1]
        if a[0]<=t<=b[0]:
            u=sm((t-a[0])/(b[0]-a[0]))
            return lerp(a[1],b[1],u),lerp(a[2],b[2],u),math.exp(lerp(math.log(a[3]),math.log(b[3]),u))
    return CAM[-1][1:]
def M_of(c):
    cx,cy,z=c; return np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
# ------------------------------------------------------------------ world background: campaign green, pitch stripes, grain
WX0,WY0,WWD,WHT=-2300,-1400,5600,2800
def build_bg():
    yy,xx=np.mgrid[0:WHT,0:WWD].astype(np.float32); xx+=WX0; yy+=WY0
    img=np.empty((WHT,WWD,3),np.float32); img[:]=np.float32([16,40,9])
    img[((np.floor((xx+4000)/180)).astype(int)%2==0)]*=1.07
    for (kx,ky,r,c) in [(-720,-120,1100,(26,64,20)),(900,-80,1500,(24,60,18)),(250,-205,700,(10,40,34))]:
        g=np.exp(-(((xx-kx)/r)**2+((yy-ky)/(r*.62))**2)); img+=g[...,None]*np.float32(c)
    return np.clip(img,0,255).astype(np.uint8)
BGW=build_bg()
def bg_screen(c):
    cx,cy,z=c; M=np.float32([[z,0,W/2-(cx-WX0)*z],[0,z,H/2-(cy-WY0)*z]])
    return cv2.warpAffine(BGW,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
VIG=None
def vignette():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    return (1-.42*np.clip(np.sqrt(((xx-W/2)/(W*.68))**2+((yy-H/2)/(H*.72))**2),0,1))[...,None]
VIG=vignette()
# ------------------------------------------------------------------ world-space blitting of RGBA layers (premultiplied float)
def to_layer(im):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); al=a[...,3:4]/255.
    return np.ascontiguousarray(a[...,[2,1,0]]*al), np.ascontiguousarray(al[...,0])
def wblit(img,lay,wx,wy,ww,c,alpha=1.,shadow=0.,rot=0.,clip=None):
    """draw layer centred at world (wx,wy) with world width ww"""
    col,a=lay
    if alpha<=.003: return
    h,w=a.shape; cx,cy,z=c; s=ww/w*z
    sx=W/2+(wx-cx)*z; sy=H/2+(wy-cy)*z
    if s<.75:
        k=max(1,int(.75/s))
        if k>1:
            nw,nh=max(1,w//k),max(1,h//k); col=cv2.resize(col,(nw,nh),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA); s*=w/nw; h,w=a.shape
    hw=math.hypot(w,h)*s/2+(80*z if shadow else 4)
    X0,Y0,X1,Y1=int(max(0,sx-hw)),int(max(0,sy-hw)),int(min(W,sx+hw)),int(min(H,sy+hw))
    if X1<=X0 or Y1<=Y0: return
    R=cv2.getRotationMatrix2D((w/2,h/2),rot,s); R[0,2]+=sx-X0-w/2; R[1,2]+=sy-Y0-h/2
    size=(X1-X0,Y1-Y0)
    cc=cv2.warpAffine(col,R,size,flags=cv2.INTER_LINEAR); aa=cv2.warpAffine(a,R,size,flags=cv2.INTER_LINEAR)
    if clip is not None: aa*=clip[Y0:Y1,X0:X1]; cc*=clip[Y0:Y1,X0:X1,None]
    reg=img[Y0:Y1,X0:X1]
    if shadow>0:
        sb=max(1.,26*z); sh=cv2.GaussianBlur(aa,(0,0),sb); sh=cv2.warpAffine(sh,np.float32([[1,0,0],[0,1,18*z]]),size)
        reg*=(1-sh*shadow*alpha)[...,None]
    reg[:]=reg*(1-(aa*alpha)[...,None])+cc*alpha
def rrect_mask(w,h,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return m
# ------------------------------------------------------------------ assets
KVN=['kv1_bola','kv4_camisa','kv5_album_confete','kv2_relogio','kv6_arquibancada','kv3_album']
FEED={'kv1_bola':'feed1','kv4_camisa':'feed2','kv5_album_confete':'feed3','kv2_relogio':'feed5','kv6_arquibancada':'feed6'}
KV={n:Image.open(AL+n+'.jpg').convert('RGB') for n in KVN}
LOGO=Image.open(LP+'logo.png').convert('RGBA')
# real prompt of generation fa9ada73 (Higgsfield history, 12/08/2026), verbatim
PROMPT=('Troque a bola de futebol americana por essa de futebol, e troque a bandeira dos estados unidos por uma verde '
        'com esse logo "CT EM CAMPO" na bandeira, a bandeira deve ter textura de tecido e curvas suaves\n'
        'Mantenha o mesmo enquadramento, iluminação e composição\n'
        'Iluminação profissional de estúdio como capa de revista')
# ------------------------------------------------------------------ chat panel (rendered at 2x world units)
PX,PY,PWD,PHT=-720,0,860,780      # world centre and size
SS=2
fT=F('SemiBold',22*SS); fS=F('Regular',16*SS); fP=F('Regular',19*SS); fM=ImageFont.truetype(FM,15*SS); fB=F('Medium',16*SS)
C_PANEL=(17,20,18); C_LINE=(48,54,50); C_TXT=(236,240,236); C_MUT=(150,158,152); C_BUB=(30,52,36)
def wrap(text,font,maxw):
    d=ImageDraw.Draw(Image.new('L',(1,1))); lines=[]
    for para in text.split('\n'):
        cur=''
        for w_ in para.split(' '):
            tst=(cur+' '+w_).strip()
            if d.textlength(tst,font=font)<=maxw: cur=tst
            else: lines.append(cur); cur=w_
        lines.append(cur)
    return lines
LH_=27*SS; TXT_W=(PWD-120)*SS
ALL_LINES=wrap(PROMPT,fP,TXT_W)
def typed_lines(n):
    """first n characters, laid out with the final wrapping (no reflow jitter)"""
    out=[]; k=n
    for ln in ALL_LINES:
        if k<=0: break
        out.append(ln[:k]); k-=len(ln)+1
    return out
LOGO_CHIP=None
def chip_logo():
    c=Image.new('RGBA',(150*SS,76*SS),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,c.width-1,c.height-1],12*SS,fill=(14,58,30,255),outline=(70,110,80,255),width=SS)
    l=LOGO.copy(); l.thumbnail((128*SS,60*SS),Image.LANCZOS); c.alpha_composite(l,((c.width-l.width)//2,(c.height-l.height)//2)); return c
LOGO_CHIP=chip_logo()
def chip_more():
    c=Image.new('RGBA',(150*SS,76*SS),(0,0,0,0)); d=ImageDraw.Draw(c)
    d.rounded_rectangle([0,0,c.width-1,c.height-1],12*SS,fill=(26,30,28,255),outline=(70,78,72,255),width=SS)
    # two stacked image glyphs
    for k,(ox,oy) in enumerate([(30,18),(40,26)]):
        x0,y0=ox*SS,oy*SS; d.rounded_rectangle([x0,y0,x0+34*SS,y0+26*SS],4*SS,fill=(26,30,28,255),outline=(160,168,162,255),width=2*SS)
    d.polygon([(44*SS,48*SS),(54*SS,36*SS),(64*SS,48*SS)],fill=(160,168,162,255))
    d.text((84*SS,22*SS),'+2',font=F('SemiBold',22*SS),fill=C_TXT)
    return c
MORE_CHIP=chip_more()
def chat_panel(t):
    """returns PIL RGBA of the panel at time t"""
    im=Image.new('RGBA',(PWD*SS,PHT*SS),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,im.width-1,im.height-1],28*SS,fill=C_PANEL+(255,),outline=C_LINE+(255,),width=SS)
    # header
    d.ellipse([28*SS,24*SS,64*SS,60*SS],fill=(14,58,30));
    l=LOGO.crop((0,0,502,502)); l=l.resize((30*SS,30*SS),Image.LANCZOS); im.alpha_composite(l,(31*SS,27*SS))
    d.text((80*SS,22*SS),'Campanha CT em Campo',font=fT,fill=C_TXT)
    d.text((80*SS,50*SS),'briefing, assets e prompts da campanha',font=fS,fill=C_MUT)
    d.line([0,84*SS,im.width,84*SS],fill=C_LINE,width=SS)
    clear=1-sm(seg(t,10.75,11.35))          # end of loop: the conversation clears
    sent=sm(seg(t,3.45,3.95))
    # ---------------- composer (bottom)
    nchar=int(len(PROMPT)*clamp((t-0.95)/2.4)) if t<3.45 else 0
    lines=typed_lines(nchar) if sent<1 else []
    att_in=[ob(seg(t,0.35,0.75)),ob(seg(t,0.5,0.9))]
    comp_h=(96+max(1,len(ALL_LINES))*27+22)*SS
    cy0=im.height-comp_h-24*SS
    d.rounded_rectangle([24*SS,cy0,im.width-24*SS,im.height-24*SS],20*SS,fill=(24,28,26),outline=(62,70,64),width=SS)
    lay=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
    a_comp=1-sent
    if a_comp>0 and t<10.5:
        for i,(chip,u) in enumerate(zip([LOGO_CHIP,MORE_CHIP],att_in)):
            if u<=0: continue
            cw,ch=int(chip.width*u),int(chip.height*u)
            if cw<4 or ch<4: continue
            cc=chip.resize((cw,ch),Image.LANCZOS); x=(44+i*166)*SS+(chip.width-cw)//2; y=cy0+18*SS+(chip.height-ch)//2
            lay.alpha_composite(cc,(x,y))
        ty=cy0+108*SS
        for i,ln in enumerate(lines): dl.text((46*SS,ty+i*LH_),ln,font=fP,fill=C_TXT)
        if 0.95<=t<3.45 and (int(t*2.4)%2==0 or t<3.35):
            if lines: lx=46*SS+dl.textlength(lines[-1],font=fP); ly=ty+(len(lines)-1)*LH_
            else: lx=46*SS; ly=ty
            dl.rectangle([lx+3*SS,ly+4*SS,lx+5*SS,ly+24*SS],fill=(120,230,140))
        A=np.asarray(lay).copy(); A[...,3]=(A[...,3]*a_comp).astype(np.uint8); im.alpha_composite(Image.fromarray(A))
    # send button with AI ring when firing
    bx,by=im.width-72*SS,im.height-72*SS
    ready=sm(seg(t,3.2,3.4))*(1-sm(seg(t,3.9,4.3)))
    d.ellipse([bx-24*SS,by-24*SS,bx+24*SS,by+24*SS],fill=tuple(int(lerp(a_,b_,ready)) for a_,b_ in zip((44,50,46),(46,180,80))))
    d.polygon([(bx-8*SS,by-11*SS),(bx+12*SS,by),(bx-8*SS,by+11*SS),(bx-4*SS,by)],fill=(236,240,236))
    # ---------------- sent message bubble + tool call
    if sent>0 and clear>0:
        lay=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
        bw=im.width-48*SS; bh=(96+len(ALL_LINES)*27+18)*SS
        by0=lerp(cy0,104*SS,eout(seg(t,3.45,3.95)))
        bx0=im.width-24*SS-bw
        dl.rounded_rectangle([bx0,by0,bx0+bw,by0+bh],20*SS,fill=C_BUB)
        lay.alpha_composite(LOGO_CHIP,(int(bx0+20*SS),int(by0+16*SS))); lay.alpha_composite(MORE_CHIP,(int(bx0+186*SS),int(by0+16*SS)))
        for i,ln in enumerate(ALL_LINES): dl.text((bx0+22*SS,by0+104*SS+i*LH_),ln,font=fP,fill=C_TXT)
        # tool call row
        tu=sm(seg(t,3.85,4.15))
        if tu>0:
            ry=by0+bh+22*SS; rx=24*SS
            dl.rounded_rectangle([rx,ry,rx+520*SS,ry+64*SS],14*SS,fill=(22,26,24),outline=(62,70,64),width=SS)
            dl.text((rx+60*SS,ry+12*SS),'MCP · higgsfield · generate_image',font=fM,fill=C_TXT)
            ndone=sum(1 for n_ in KVN if t>=REV[n_][1]); done=ndone==6
            st='6 gerações · 16:9' if done else ('gerando'+'.'*(1+int(t*3)%3) if ndone==0 else 'geração %d de 6'%ndone)
            dl.text((rx+60*SS,ry+36*SS),st,font=fS,fill=(120,230,140) if done else C_MUT)
            # status glyph: AI ring while running, check when done
            gx,gy=rx+32*SS,ry+32*SS
            if not done:
                ring=Image.new('RGBA',(40*SS,40*SS),(0,0,0,0)); rd=ImageDraw.Draw(ring)
                ang=t*360
                for k in range(36):
                    u=k/36; col=(int(lerp(60,150,u)),int(lerp(220,90,u)),int(lerp(255,255,u)),int(255*(.25+.75*u)))
                    rd.arc([4*SS,4*SS,36*SS,36*SS],ang+u*300,ang+u*300+10,fill=col,width=4*SS)
                lay.alpha_composite(ring,(int(gx-20*SS),int(gy-20*SS)))
            else:
                dl.ellipse([gx-14*SS,gy-14*SS,gx+14*SS,gy+14*SS],fill=(30,120,60))
                dl.line([(gx-7*SS,gy),(gx-2*SS,gy+6*SS),(gx+8*SS,gy-6*SS)],fill=(236,240,236),width=3*SS)
            A=np.asarray(lay).copy(); A[...,3]=(A[...,3]*tu).astype(np.uint8); lay2=Image.fromarray(A)
        else: lay2=lay
        A=np.asarray(lay2).copy(); A[...,3]=(A[...,3]*min(1,sent*1.5)*clear).astype(np.uint8)
        im.alpha_composite(Image.fromarray(A))
    return im
def tool_row_world(t):
    """world position of the tool-call status glyph (beam origin)"""
    bh=(96+len(ALL_LINES)*27+18); ry=104+bh+22
    return PX-PWD/2+24+32, PY-PHT/2+ry+32
# ------------------------------------------------------------------ generation grid
CW,CH=640,360; GAP=40
GRID={}
for i,n in enumerate(KVN):
    r,c=divmod(i,3); GRID[n]=(900+(c-1)*(CW+GAP), (r-.5)*(CH+GAP))
REV={'kv1_bola':(4.85,5.8)}
for i,n in enumerate(KVN[1:]): a=5.95+i*.26; REV[n]=(a,a+.95)
CARD_RES=1280
class Card:
    def __init__(s,name):
        im=KV[name].resize((CARD_RES,CARD_RES*9//16),Image.LANCZOS); s.h=CARD_RES*9//16
        s.rgb=np.asarray(im)[...,::-1].astype(np.float32)
        cs=16; gw,gh=CARD_RES//cs,s.h//cs
        small=cv2.resize(cv2.GaussianBlur(s.rgb,(0,0),9),(gw,gh),interpolation=cv2.INTER_AREA)
        s.grid=cv2.resize(small,(CARD_RES,s.h),interpolation=cv2.INTER_NEAREST)
        yy,xx=np.mgrid[0:s.h,0:CARD_RES]; dx=(xx%cs)-cs/2+.5; dy=(yy%cs)-cs/2+.5
        s.dot=np.clip(5.2-np.sqrt(dx*dx+dy*dy),0,1).astype(np.float32)
        rng=np.random.default_rng(abs(hash(name))%999); s.ph=cv2.resize(rng.random((gh,gw)).astype(np.float32),(CARD_RES,s.h),interpolation=cv2.INTER_NEAREST)
        s.cx=cv2.resize(((np.arange(gw)/gw)[None,:]*np.ones((gh,1))).astype(np.float32),(CARD_RES,s.h),interpolation=cv2.INTER_NEAREST)
        s.xs=np.linspace(0,1,CARD_RES,dtype=np.float32)[None,:]
        s.mask=np.asarray(rrect_mask(CARD_RES,s.h,22)).astype(np.float32)/255.
    def render(s,t,r0,r1):
        """dots appear, run, then a light blade reveals the image left->right"""
        base=np.empty_like(s.rgb); base[:]=np.float32([30,34,30])
        dots_in=sm(seg(t,r0-.55,r0+.05))
        run=.45+.55*(.5+.5*np.sin(t*9-s.cx*14+s.ph*6.28))
        dots=s.grid*1.15*run[...,None]*s.dot[...,None]*dots_in
        out=base*(1-s.dot[...,None]*dots_in*.9)+dots
        bl=lerp(-.08,1.08,sm(seg(t,r0,r1)))
        w=.06; rev=np.clip((bl-s.xs)/w,0,1)
        out=out*(1-rev[...,None])+s.rgb*rev[...,None]
        # blade glow (cyan -> violet along y)
        if 0<seg(t,r0,r1)<1:
            g=np.exp(-((s.xs-bl)/.012)**2)
            ycol=np.linspace(0,1,s.h,dtype=np.float32)[:,None,None]
            col=(1-ycol)*np.float32([255,230,90])+ycol*np.float32([255,110,170])
            out=out+g[...,None]*col*.9
        out=np.clip(out,0,255)
        a=s.mask
        return np.ascontiguousarray(out*a[...,None]),a
CARDS={n:Card(n) for n in KVN}
# feed pieces: KV sits 1171x659 at (-50,136) inside the 1080x1350 piece (measured by template match)
FEEDL={}
for n,f in FEED.items():
    im=Image.open(LP+f+'.png').convert('RGBA'); FEEDL[n]=im
PIECE_W=400; KS=PIECE_W/1080        # world scale of the piece
ROW={n:(900+(i-2)*(PIECE_W+36),30) for i,n in enumerate(['kv1_bola','kv4_camisa','kv5_album_confete','kv2_relogio','kv6_arquibancada'])}
BAND=(136,136+659)
def piece_layer(n,u):
    """piece revealed around its image band; u=0 only the band, u=1 full piece"""
    im=FEEDL[n]; a=np.asarray(im).astype(np.float32); al=a[...,3]/255.
    y0=lerp(BAND[0],0,eout(u)); y1=lerp(BAND[1],1350,eout(u))
    yy=np.arange(1350,dtype=np.float32)[:,None]
    m=np.clip(yy-y0+1,0,1)*np.clip(y1-yy+1,0,1)
    al=al*m
    m2=np.asarray(rrect_mask(1080,1350,30)).astype(np.float32)/255.; al*=m2
    return np.ascontiguousarray(a[...,[2,1,0]]*al[...,None]),np.ascontiguousarray(al)
# ------------------------------------------------------------------ sparkles ✦ (drawn, AI symbol)
def sparkle(img,x,y,r,alpha,col=(255,240,210)):
    if alpha<=0 or r<1: return
    pts=[]
    for k in range(8):
        ang=k*math.pi/4; rr=r if k%2==0 else r*.22
        pts.append((x+rr*math.cos(ang),y+rr*math.sin(ang)))
    lay=np.zeros_like(img); cv2.fillPoly(lay,[np.int32(np.round(np.array(pts)*8))],col,cv2.LINE_AA,shift=3)
    glow=cv2.GaussianBlur(lay,(0,0),r*.6)
    np.add(img,(lay*.9+glow*.8)*alpha,out=img)
# ------------------------------------------------------------------ frame
_cache={}
def frame_world(t,c):
    img=bg_screen(c)
    z=c[2]
    # chat panel
    p=chat_panel(t)
    wblit(img,to_layer(p),PX,PY,PWD,c,1.,shadow=.55)
    # beam from tool call to the first card (4.05 -> 4.75)
    bu=seg(t,4.0,4.85)
    if 0<bu<1 or (4.85<=t<5.05):
        x0,y0=tool_row_world(t); x1,y1=GRID['kv1_bola']
        lay=np.zeros_like(img)
        e=eout(bu); tail=max(0,e-.35)
        pts=[]
        for k in range(40):
            u=lerp(tail,e,k/39); bx=lerp(x0,x1,u); by=lerp(y0,y1,u)-math.sin(u*math.pi)*220
            pts.append((W/2+(bx-c[0])*z,H/2+(by-c[1])*z))
        for k in range(39):
            u=k/39; col=(255*(1-u)+250*u,220*(1-u)+120*u,90*(1-u)+190*u)
            cv2.line(lay,tuple(np.int32(pts[k])),tuple(np.int32(pts[k+1])),col,max(2,int(5*z*(.3+.7*u))),cv2.LINE_AA)
        fade=1-sm(seg(t,4.85,5.05))
        img+=(cv2.GaussianBlur(lay,(0,0),6*z)*1.4+lay*.9)*fade
        sparkle(img,*pts[-1],22*z,fade)
    # generation cards
    for n in KVN:
        r0,r1=REV[n]; app=ob(seg(t,r0-.75,r0-.3),1.2)
        gone=sm(seg(t,10.35,10.95))
        if app<=0 or gone>=1: continue
        col,a=CARDS[n].render(t,r0,r1)
        gx,gy=GRID[n]
        if n in ROW:
            rx,ry=ROW[n]; k_=list(ROW).index(n); move=sm(seg(t,7.7+k_*.08,8.6+k_*.08))
            # KV band inside the piece: centre and width in world
            kw=1171*KS; kcx=rx-PIECE_W/2+(-50+1171/2)*KS; kcy=ry-1350*KS/2+(136+659/2)*KS
            wx=lerp(gx,kcx,move); wy=lerp(gy,kcy,move)-math.sin(move*math.pi)*60; ww=lerp(CW,kw,move)
            lift=math.sin(move*math.pi)
            pu=sm(seg(t,8.6+k_*.08,9.4+k_*.08))
            if pu>0:
                pl=piece_layer(n,pu)
                wblit(img,pl,rx,ry,PIECE_W,c,(1-gone),shadow=.5*pu)
            wblit(img,(col,a),wx,wy,ww,c,(1-gone)*(1-sm(seg(pu,.0,.35))) if pu>0 else (1-gone),shadow=.45+.25*lift)
        else:
            # kv3 (sixth image) keeps its place and dissolves into sparkles when the row forms
            fade=1-sm(seg(t,7.75,8.35))
            wblit(img,(col,a),gx,gy,CW*app,c,fade,shadow=.45)
            if 7.7<t<8.6:
                u=seg(t,7.75,8.5)
                for k in range(6):
                    ang=k*1.05+1.3; rr=lerp(40,260,u)
                    sparkle(img,W/2+(gx+math.cos(ang)*rr-c[0])*z,H/2+(gy+math.sin(ang)*rr*.6-c[1])*z,14*z*(1-u),1-u)
    # sparkles riding the blade of the hero card
    for n in KVN:
        r0,r1=REV[n]; u=seg(t,r0,r1)
        if 0<u<1:
            gx,gy=GRID[n]; bl=lerp(-.08,1.08,sm(u))
            bx=gx-CW/2+bl*CW
            for k,(fy,ph) in enumerate([(-.32,0),(.05,.4),(.36,.8)]):
                s_=.5+.5*math.sin(t*14+ph*6)
                sparkle(img,W/2+(bx-c[0])*z,H/2+(gy+fy*CH-c[1])*z,(10+8*s_)*z,.8)
    return img
def render(t):
    c=cam(t)
    img=frame_world(t,c)
    # camera motion blur: shutter ~0.3 frame, screen-space warps (only when the camera moves)
    c2=cam(max(0,t-.3/FPS))
    M1=M_of(c); M2=M_of(c2)
    A1=np.vstack([M1,[0,0,1]]); A2=np.vstack([M2,[0,0,1]]); D=(A2@np.linalg.inv(A1))[:2]
    mv=abs(D[0,2])+abs(D[1,2])+abs(D[0,0]-1)*W
    if mv>1.2:
        acc=np.zeros_like(img); N=9
        for k in range(N):
            u=k/(N-1); Mk=np.float32([[lerp(1,D[0,0],u),0,lerp(0,D[0,2],u)],[0,lerp(1,D[1,1],u),lerp(0,D[1,2],u)]])
            acc+=cv2.warpAffine(img,Mk,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        img=acc/N
    img*=VIG
    rng=np.random.default_rng(int(t*FPS)%(int(T*FPS)))
    img+=rng.normal(0,3.2,(H,W,1)).astype(np.float32)
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    AT=os.environ.get('AT')
    if AT:
        os.makedirs(OUT,exist_ok=True)
        for s in AT.split(','): cv2.imwrite(OUT+'/f_%05.2f.png'%float(s),render(float(s)))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)):
        p.stdin.write(render(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
