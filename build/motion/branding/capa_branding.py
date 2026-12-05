"""Case Canaltech Branding · abertura AAA.
Linguagem: uma bolinha que nasce do balão do Canaltech e DESENHA o próprio caminho (sem guias prévias);
o núcleo feito à mão dá cor à bolinha; a IA recebe, gira e lança; uma vira muitas e cada uma desabrocha numa peça real.
8 s, 1920x1080, 30 fps, loop sem costura."""
import sys, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
D=sys.argv[1]; OUTF=sys.argv[2] if len(sys.argv)>2 else D+'/origem_aaa.mp4'
sys.argv=[sys.argv[0],D]
import importlib.util
spec=importlib.util.spec_from_file_location('r',os.path.dirname(os.path.abspath(__file__))+'/layers_lib.py'); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
W,H,FPS,T=1920,1080,30,8.0
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(u): u=clamp(u); return u*u*u*(u*(u*6-15)+10)
def seg(t,a,b): return clamp((t-a)/(b-a))
def ob(u,s=1.6): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def lerp(a,b,u): return a+(b-a)*u
def hexc(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)  # BGR
CT=hexc('3FA9F5'); MID=hexc('0A1033'); CYAN=hexc('00D6E8'); RED=hexc('FF2A1F'); VIO=hexc('8B5CF6'); WHITE=np.float32([255,255,255])
# ---------- background: cream with soft light + grain
def make_bg():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    base=hexc('EEEAE2')
    rad=np.sqrt(((xx-W*.5)/W)**2+((yy-H*.45)/H)**2)
    img=base[None,None,:]*(1+.035*np.clip(1-rad*1.6,0,1))[...,None]*(1-.05*np.clip(rad-.35,0,1)[...,None])
    img+=np.random.default_rng(7).normal(0,1.6,img.shape).astype(np.float32)
    return img
BG=make_bg()
# ---------- textures
def pil2(t):
    a=np.asarray(t.convert('RGBA')).astype(np.float32)
    return np.ascontiguousarray(a[...,[2,1,0]]), a[...,3]/255.
def blit(img,tex,cx,cy,s=1.,alpha=1.):
    bgr,a=tex
    if alpha<=0.004 or s<=0.01: return
    if abs(s-1)>1e-3:
        w,h=max(1,int(round(bgr.shape[1]*s))),max(1,int(round(bgr.shape[0]*s)))
        it=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC
        bgr=cv2.resize(bgr,(w,h),interpolation=it); a=np.clip(cv2.resize(a,(w,h),interpolation=it),0,1)
    h,w=a.shape; x0=int(round(cx-w/2)); y0=int(round(cy-h/2))
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    aa=(a[Y0-y0:Y1-y0,X0-x0:X1-x0]*alpha)[...,None]
    img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-aa)+bgr[Y0-y0:Y1-y0,X0-x0:X1-x0]*aa
SYM=pil2(r.sym); SYMGLOW=pil2(r.symglow)
CTL=(pil2(r.ct_lbl.img),r.ct_lbl.cx,r.ct_lbl.cy); AIL=(pil2(r.ai_lbl.img),r.ai_lbl.cx,r.ai_lbl.cy)
RING=pil2(r.ring)
g=cv2.cvtColor(RING[0].astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
RING_G=(np.dstack([g*.55+120]*3), RING[1])
WCIRC=Image.new('RGBA',(544,544)); ImageDraw.Draw(WCIRC).ellipse([0,0,543,543],fill=(255,255,255,255)); WCIRC=pil2(WCIRC.resize((136,136),Image.LANCZOS))
ROWS={'pc':300,'ctn':780}
NSW={'pc':5,'ctn':4}
CORE={}
for k,y in ROWS.items():
    lay=r.ld('core_'+k); y0=y-150
    els=[]
    logo=(420,y0+16,780,y0+162); aa=(690,y0+172,772,y0+238)
    sw=[(429+i*44,y0+193,469+i*44,y0+233) for i in range(NSW[k])]
    base=lay.copy(); d=ImageDraw.Draw(base)
    for b in [logo,aa]+sw: d.rectangle(b,fill=(255,255,255,255))
    card=r.Card(base,(400,y0,800,y0+300),24)
    CORE[k]=dict(card=(pil2(card.full),card.cx,card.cy+card.offy),
        logo=(pil2(lay.crop(logo)),(logo[0]+logo[2])/2,(logo[1]+logo[3])/2),
        aa=(pil2(lay.crop(aa)),(aa[0]+aa[2])/2,(aa[1]+aa[3])/2),
        sw=[(pil2(lay.crop(b)),(b[0]+b[2])/2,(b[1]+b[3])/2) for b in sw],
        lbl=(pil2(r.cores[k]['lbl'].img),r.cores[k]['lbl'].cx,r.cores[k]['lbl'].cy), y0=y0)
PIE={k:[(pil2(p.full),p.cx,p.cy+p.offy,(p.cx-p.img.width/2+6,p.cy)) for p in r.ids[k]['pieces']] for k in ROWS}
IDL={k:(pil2(r.ids[k]['lbl'].img),r.ids[k]['lbl'].cx,r.ids[k]['lbl'].cy) for k in ROWS}
# ---------- paths (cubic, arc-length sampled)
def cubic(p0,p1,p2,p3,n=240):
    t=np.linspace(0,1,n)[:,None]; P=np.array([p0,p1,p2,p3],np.float32)
    pts=((1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; return pts,d/d[-1]
def at(path,u):
    pts,s=path; i=np.searchsorted(s,clamp(u)); i=min(max(i,1),len(s)-1)
    f=(u-s[i-1])/max(1e-6,s[i]-s[i-1]); return pts[i-1]*(1-f)+pts[i]*f
def sub(path,u0,u1):
    pts,s=path; m=(s>=u0)&(s<=u1); p=pts[m]
    a,b=at(path,u0),at(path,u1); return np.vstack([a,p,b])
TAIL=(208,586)   # ponta do balão dentro do símbolo
PATH={}
for k,y in ROWS.items():
    PATH[k+'A']=cubic(TAIL,(300,586),(330,y),(400,y))
    PATH[k+'B']=cubic((800,y),(860,y),(850,540),(882,540))
    PATH[k+'C']=[cubic((1038,540),(1095,540),(px-110,py),(px,py)) for (_,_,_,(px,py)) in PIE[k]]
# ---------- timeline
TL={'pc':dict(emit=.35,A=(.45,1.15),hit=1.15,exit=1.42,B=(1.42,1.92),ai=1.92,col=MID,glow=CYAN),
    'ctn':dict(emit=.62,A=(.72,1.45),hit=1.45,exit=1.95,B=(1.95,2.45),ai=2.45,col=RED,glow=RED)}
for k in TL:
    tl=TL[k]; tl['throw']=tl['ai']+.14
    tl['C']=[(tl['throw']+i*.05,tl['throw']+i*.05+.42) for i in range(len(PIE[k]))]
RET=(6.15,6.6)      # peças voltam a ser bolinhas e retornam à IA
FADE=(6.55,7.15)    # linhas recolhem, IA esfria
CAM=[(0.0,880,540,1.10),(0.5,880,540,1.10),(1.6,905,540,1.09),(2.3,950,545,1.08),(3.2,950,545,1.08),
     (3.9,960,540,1.0),(6.1,960,540,1.015),(7.45,880,540,1.10),(8.0,880,540,1.10)]
def cam(t):
    for a,b in zip(CAM,CAM[1:]):
        if a[0]<=t<=b[0]:
            u=sm((t-a[0])/(b[0]-a[0]))
            return lerp(a[1],b[1],u),lerp(a[2],b[2],u),math.exp(lerp(math.log(a[3]),math.log(b[3]),u))
    return CAM[-1][1:]
# ---------- drawing primitives
def stroke(img,pts,col,width,alpha,taper=False):
    if alpha<=0.004 or len(pts)<2: return
    m=np.zeros((H,W),np.float32)
    if taper:
        n=len(pts)
        for i in range(n-1):
            w=max(1,int(round(width*(i+1)/n)))
            cv2.line(m,tuple(np.int32(pts[i]*4)),tuple(np.int32(pts[i+1]*4)),(i+1)/n,w,cv2.LINE_AA,shift=2)
    else:
        cv2.polylines(m,[np.int32(pts*4)],False,1.0,width,cv2.LINE_AA,shift=2)
    a=(m*alpha)[...,None]; img[:]=img*(1-a)+col*a
def disk_mask(cx,cy,rad,soft=0.):
    x0,y0=int(cx-rad-3*soft-4),int(cy-rad-3*soft-4); x1,y1=int(cx+rad+3*soft+5),int(cy+rad+3*soft+5)
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return None
    m=np.zeros((y1-y0,x1-x0),np.float32)
    cv2.circle(m,(int((cx-x0)*16),int((cy-y0)*16)),int(rad*16),1.0,-1,cv2.LINE_AA,shift=4)
    if soft>0: m=cv2.GaussianBlur(m,(0,0),soft)
    return x0,y0,x1,y1,m
def paint(img,dm,col,alpha):
    if dm is None or alpha<=0: return
    x0,y0,x1,y1,m=dm; a=(m*alpha)[...,None]; img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-a)+col*a
def bead(img,p,col,glow,s=1.,alpha=1.,trail=None):
    if alpha<=0 or s<=0.02: return
    if trail is not None and len(trail)>2: stroke(img,trail,glow,9,.35*alpha,taper=True); stroke(img,trail,col,4,.8*alpha,taper=True)
    paint(img,disk_mask(p[0],p[1]+3,12*s,5),np.float32([0,0,0]),.18*alpha)
    paint(img,disk_mask(p[0],p[1],26*s,9),glow,.38*alpha)
    paint(img,disk_mask(p[0],p[1],12.5*s),col,alpha)
    paint(img,disk_mask(p[0],p[1],8.5*s),WHITE,alpha)
def ring_pulse(img,p,col,u,r0=14,r1=70):
    if not 0<u<1: return
    m=np.zeros((H,W),np.float32); rr=lerp(r0,r1,sm(u))
    cv2.circle(m,(int(p[0]*4),int(p[1]*4)),int(rr*4),1.0,8,cv2.LINE_AA,shift=2)
    a=(cv2.GaussianBlur(m,(0,0),1.2)*(1-u)*.8)[...,None]; img[:]=img*(1-a)+col*a
def card_glow(img,box,col,a):
    if a<=0: return
    x0,y0,x1,y1=box; m=np.zeros((H,W),np.float32)
    cv2.rectangle(m,(x0,y0),(x1,y1),1.0,3,cv2.LINE_AA)
    m=np.maximum(m*.9,cv2.GaussianBlur(m,(0,0),10)*1.6)
    al=(np.clip(m,0,1)*a)[...,None]; img[:]=img*(1-al)+col*al
def sparkle(img,cx,cy,R,ang,act,s=1.):
    R*=s; S=int(R*2.4)|1; K=4; c=S*K/2; pts=[]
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
    colr=CYAN*(1-u)+VIO*u; grey=np.float32([175,172,170])
    colr=grey*(1-act)+colr*act
    x0,y0=int(cx-S/2),int(cy-S/2); a=m[...,None]
    img[y0:y0+S,x0:x0+S]=img[y0:y0+S,x0:x0+S]*(1-a)+colr*a
# ---------- scene
def scene(t):
    img=BG.copy()
    ret=sm(seg(t,*RET)); fade=sm(seg(t,*FADE))
    # symbol + its own pulse when emitting
    pulse=max(math.sin(math.pi*seg(t,TL[k]['emit']-.1,TL[k]['emit']+.25)) for k in TL)
    blit(img,SYMGLOW,190,552,1+.22*pulse,.5+.4*pulse)
    blit(img,SYM,190,540,1+.045*pulse)
    blit(img,CTL[0],CTL[1],CTL[2])
    # AI activation level
    act=sm(seg(t,TL['pc']['ai']-.02,TL['pc']['ai']+.3))*(1-sm(seg(t,6.7,7.2)))
    # ---- lines (drawn by the beads, retracted at the end)
    for k,tl in TL.items():
        la=1-fade
        uA=sm(seg(t,*tl['A']))
        if uA>0:
            pts=sub(PATH[k+'A'],0,uA); pts=pts[np.hypot(pts[:,0]-190,pts[:,1]-540)>116]
            stroke(img,pts,CT,3,.55*la)
        uB=sm(seg(t,*tl['B']))
        if uB>0: stroke(img,sub(PATH[k+'B'],0,uB),tl['col'] if k=='ctn' else MID,3,.5*la)
        for i,(a0,a1) in enumerate(tl['C']):
            uC=sm(seg(t,a0,a1))
            if uC<=0: continue
            end=uC*(1-ret)  # recolhe junto com a bolinha de volta
            if end>0.003: stroke(img,sub(PATH[k+'C'][i],0,end),tl['col'] if k=='ctn' else MID,2,.42*(1-.7*sm(seg(t,a1+.1,a1+.6))))
    # ---- core cards (hop when hit)
    for k,tl in TL.items():
        c=CORE[k]; p=seg(t,tl['hit'],tl['hit']+.5)
        hop=math.sin(math.pi*p)*(1-p*.35) if 0<p<1 else 0
        dy=-12*hop; s=1+.03*hop
        (tex,cx,cy)=c['card']; blit(img,tex,cx,cy+dy,s)
        ccx,ccy=400+200,c['y0']+150
        def rel(x,y,extra=0): return ccx+(x-ccx)*s, ccy+(y-ccy)*s+dy+extra
        ql=seg(t,tl['hit']+.02,tl['hit']+.32); lb=-8*math.sin(math.pi*ql) if 0<ql<1 else 0
        tx,x,y=c['logo']; X,Y=rel(x,y,lb); blit(img,tx,X,Y,s)
        for i,(tx,x,y) in enumerate(c['sw']):
            q=seg(t,tl['hit']+.08+i*.045,tl['hit']+.08+i*.045+.3); b=-14*math.sin(math.pi*q) if 0<q<1 else 0
            sc=1+.18*math.sin(math.pi*q) if 0<q<1 else 1
            X,Y=rel(x,y,b); blit(img,tx,X,Y,s*sc)
        q=seg(t,tl['hit']+.3,tl['hit']+.62); sa=1+.12*math.sin(math.pi*q) if 0<q<1 else 1
        tx,x,y=c['aa']; X,Y=rel(x,y); blit(img,tx,X,Y,s*sa)
        blit(img,c['lbl'][0],c['lbl'][1],c['lbl'][2])
        g=math.sin(math.pi*seg(t,tl['hit']-.02,tl['hit']+.55))
        if g>0: card_glow(img,(400,c['y0']+int(dy),800,c['y0']+300+int(dy)),tl['glow'] if k=='ctn' else CYAN,.55*g)
    # ---- AI node
    hitv=0; ang=0; sq=1
    for k,tl in TL.items():
        h=tl['ai']
        a1=seg(t,h,h+.12); a2=seg(t,h+.12,h+.55)
        ang+= -math.radians(14)*math.sin(math.pi*a1)*(a2==0) + (math.pi/2)*ob(a2,1.9)*(a2>0)
        sq*= (1-.12*math.sin(math.pi*a1)) if 0<a1<1 else 1
        sq*= (1+.14*math.sin(math.pi*a2)) if 0<a2<1 else 1
        hitv=max(hitv,math.sin(math.pi*seg(t,h,h+.5)))
    # loop-back absorb
    ab=seg(t,RET[1]-.05,RET[1]+.35); sq*= (1-.1*math.sin(math.pi*ab)) if 0<ab<1 else 1
    rs=1+.07*hitv+.05*(math.sin(math.pi*ab) if 0<ab<1 else 0)
    if act>0: paint(img,disk_mask(960,540,92*rs,22),VIO,.22*act*(.6+.4*hitv))
    blit(img,RING_G,960,540,rs,1-act); blit(img,RING,960,540,rs,act)
    blit(img,WCIRC,960,540,rs)
    sparkle(img,960,540,32,ang,act,sq*rs)
    blit(img,AIL[0],AIL[1],AIL[2])
    # ---- pieces (bloom from beads, collapse back)
    for k,tl in TL.items():
        lab=sm(seg(t,tl['C'][0][1],tl['C'][0][1]+.3))*(1-sm(seg(t,RET[0]-.1,RET[0]+.15)))
        if lab>0: blit(img,IDL[k][0],IDL[k][1],IDL[k][2]+(1-lab)*10,1,lab)
        for i,((tex,cx,cy,_),(a0,a1)) in enumerate(zip(PIE[k],tl['C'])):
            b=seg(t,a1-.02,a1+.4)
            if b<=0: continue
            s=lerp(.06,1,ob(b,1.5))*lerp(1,.06,ret)
            al=min(1,b*5)*(1-sm(seg(t,RET[0]+.12,RET[0]+.3)))
            blit(img,tex,cx,cy,s,al)
    # ---- beads
    for k,tl in TL.items():
        col=tl['col'] if k=='ctn' else MID; glow=tl['glow']
        # emerge from balloon
        e=seg(t,tl['emit'],tl['A'][0]+.02)
        if 0<e<1: bead(img,TAIL,WHITE,CT,ob(e,2.2))
        uA=seg(t,*tl['A'])
        if 0<uA<1:
            u=sm(uA); p=at(PATH[k+'A'],u); tr=sub(PATH[k+'A'],max(0,u-.16),u)
            bead(img,p,WHITE*0+CT*0+WHITE,CT,1,min(1,(1-uA)*12),tr)
        ring_pulse(img,(400,ROWS[k]),CT,seg(t,tl['hit'],tl['hit']+.35))
        uB=seg(t,*tl['B'])
        if 0<uB<1:
            u=sm(uB); p=at(PATH[k+'B'],u); tr=sub(PATH[k+'B'],max(0,u-.25),u)
            bead(img,p,col,glow,ob(min(1,uB*6),2) if uB<.17 else 1,min(1,(1-uB)*12),tr)
        ring_pulse(img,(882,540),glow,seg(t,tl['ai'],tl['ai']+.35),20,90)
        for i,(a0,a1) in enumerate(tl['C']):
            uC=seg(t,a0,a1)
            if 0<uC<1:
                u=sm(uC); path=PATH[k+'C'][i]; p=at(path,u); tr=sub(path,max(0,u-.2),u)
                bead(img,p,col,glow,.85,min(1,uC*10,(1-uC)*8),tr)
            # return trip
            if 0<ret<1:
                u=1-ret; path=PATH[k+'C'][i]; p=at(path,u)
                bead(img,p,col,glow,.85*min(1,ret*4),min(1,(1-ret)*6))
    return img
def warp(img,t):
    cx,cy,z=cam(t); hw,hh=W/2/z,H/2/z
    cx=min(max(cx,hw),W-hw); cy=min(max(cy,hh),H-hh)
    M=np.float32([[z,0,W/2-z*cx],[0,z,H/2-z*cy]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT),z
def render(t):
    img=scene(t)
    # shutter ~0.3 frame only while the camera moves
    c0,c1=cam(t-.15/FPS),cam(t+.15/FPS)
    moving=abs(c0[0]-c1[0])+abs(c0[1]-c1[1])+abs(c0[2]-c1[2])*900>1.2
    if moving:
        acc=None
        for s in (-.15,0,.15):
            o,z=warp(img,t+s/FPS); acc=o if acc is None else acc+o
        o=acc/3
    else: o,z=warp(img,t)
    if z>1.03:
        bl=cv2.GaussianBlur(o,(0,0),1.0); o=o+(o-bl)*min(.3,(z-1)*2.5)
    return o
if __name__=='__main__':
    at_=os.environ.get('AT')
    if at_:
        for tt in at_.split(','): cv2.imwrite(D+'/aaa_%s.png'%tt,render(float(tt)).clip(0,255).astype(np.uint8))
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',OUTF],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): p.stdin.write(render(i/FPS).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUTF)
