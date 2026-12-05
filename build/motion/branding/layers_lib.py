import sys, os, math
from PIL import Image, ImageDraw, ImageFilter
D=sys.argv[1]; import os.path as _p; L=_p.dirname(_p.abspath(__file__))+'/layers/'; OUT=D+'/frames/'
W,H,FPS,T=1920,1080,30,10.0
BG=(238,234,226)
def ld(n): return Image.open(L+n+'.png').convert('RGBA')
def clamp(x): return max(0.,min(1.,x))
def sstep(x): x=clamp(x); return x*x*x*(x*(x*6-15)+10)
def outback(x,s=1.7): x=clamp(x); x-=1; return x*x*((s+1)*x+s)+1
def prog(t,a,b): return clamp((t-a)/(b-a)) if b>a else float(t>=a)
def rmask(w,h,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return m
def crop(im,box,r=None):
    c=im.crop(box)
    if r is not None:
        a=c.getchannel('A'); m=rmask(c.width,c.height,r); c.putalpha(Image.composite(a,Image.new('L',c.size,0),m))
    return c
def shadow_img(w,h,r,blur,alpha):
    pad=blur*3; s=Image.new('RGBA',(w+pad*2,h+pad*2),(0,0,0,0)); ImageDraw.Draw(s).rounded_rectangle([pad,pad,pad+w,pad+h],r,fill=(0,0,0,alpha)); return s.filter(ImageFilter.GaussianBlur(blur)),pad
def paste(fr,im,cx,cy,scale=1.,alpha=1.,dy=0):
    if alpha<=0.003 or scale<=0.01: return
    if abs(scale-1)>1e-3: im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.BICUBIC)
    if alpha<1: a=im.getchannel('A').point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    fr.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2+dy)))
class Card:
    def __init__(s,img,box,r,sh=(18,34)):
        s.img=crop(img,box,r); s.cx=(box[0]+box[2])/2; s.cy=(box[1]+box[3])/2
        sh_i,pad=shadow_img(s.img.width,s.img.height,r,sh[1]//2,sh[0]*255//100)
        comp=Image.new('RGBA',(sh_i.width,sh_i.height+12),(0,0,0,0)); comp.alpha_composite(sh_i,(0,12)); comp.alpha_composite(s.img,(pad,pad)); s.full=comp
        s.offy=6
    def draw(s,fr,p,pop=0.86):
        if p<=0: return
        sc=pop+(1-pop)*outback(p); paste(fr,s.full,s.cx,s.cy+s.offy,sc,sstep(min(1,p*1.6)),dy=(1-sstep(p))*24)
class Text:
    def __init__(s,img,box): s.img=img.crop(box); s.cx=(box[0]+box[2])/2; s.cy=(box[1]+box[3])/2
    def draw(s,fr,p): 
        if p>0: paste(fr,s.img,s.cx,s.cy,1,sstep(p),dy=(1-sstep(p))*12)
# ---- layers
ct=ld('ct'); ai=ld('ai')
sym=crop(ct,(80,430,300,650)); _m=Image.new('L',(880,880),0); ImageDraw.Draw(_m).ellipse([4,4,875,875],fill=255); sym.putalpha(_m.resize((220,220),Image.LANCZOS)); 
symglow=Image.new('RGBA',(520,520),(0,0,0,0)); ImageDraw.Draw(symglow).ellipse([150,150,370,370],fill=(63,169,245,130)); symglow=symglow.filter(ImageFilter.GaussianBlur(40))
ct_lbl=Text(ct,(60,665,320,745))
ring=crop(ai,(870,450,1050,630)); ai_lbl=Text(ai,(820,630,1100,705))
rows={'pc':300,'ctn':780}
cores={}
for k,y in rows.items():
    lay=ld('core_'+k); y0=y-150
    els={'logo':lay.crop((420,y0+16,780,y0+162)),'sw':lay.crop((424,y0+186,660,y0+272)),'aa':lay.crop((560,y0+168,776,y0+272))}
    base=lay.copy(); d=ImageDraw.Draw(base)
    for b in [(420,y0+16,780,y0+162),(424,y0+186,660,y0+272),(560,y0+168,776,y0+272)]: d.rectangle(b,fill=(255,255,255,255))
    card=Card(base,(400,y0,800,y0+300),24)
    cores[k]=dict(card=card,lbl=Text(lay,(395,y0-44,700,y0-12)),els=els,y0=y0)
P={'pc':[(1150,180,192,240),(1358,180,135,240),(1509,160,300,169),(1509,341,300,98)],
   'ctn':[(1150,660,260,146),(1150,818,260,61),(1426,680,80,200),(1516,680,80,200),(1612,680,230,75)]}
ids={}
for k,y in rows.items():
    lay=ld('id_'+k); ids[k]=dict(lbl=Text(lay,(1145,y-195,1500,y-158)),pieces=[Card(lay,(x,yy,x+w,yy+h),8,(16,22)) for x,yy,w,h in P[k]])
# ---- paths
def bez(p0,p3,t):
    p1=(p0[0]+(p3[0]-p0[0])*.5,p0[1]); p2=(p1[0],p3[1]); u=1-t
    return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def samples(p0,p3,n=600):
    pts=[bez(p0,p3,i/n) for i in range(n+1)]; acc=[0]
    for i in range(1,len(pts)): acc.append(acc[-1]+math.dist(pts[i],pts[i-1]))
    return pts,acc
def seg(p0,p3):
    pts,acc=samples(p0,p3); tot=acc[-1]; dots=[]; nxt=18
    for i,a in enumerate(acc):
        if a>=nxt: dots.append((pts[i],a/tot)); nxt+=18
    def at(u):
        target=u*tot; import bisect; i=min(len(acc)-1,bisect.bisect_left(acc,target)); return pts[i]
    return dots,at
S={}
for k,y in rows.items():
    S[k]=[seg((300,540),(400,y)),seg((800,y),(882,540)),seg((1038,540),(1150,y))]
# ---- timeline (seconds)
TL={'pc':dict(a=(0.5,1.2),card=1.1,logo=1.35,sw=1.6,aa=1.9,b=(2.2,2.75),c=(3.2,3.8),lbl=3.65,pcs=3.75),
    'ctn':dict(a=(2.0,2.7),card=2.6,logo=2.85,sw=3.1,aa=3.4,b=(3.7,4.25),c=(4.7,5.3),lbl=5.15,pcs=5.25)}
AI_IN=(1.9,2.4); HITS=[2.75,4.25]; FADE=(8.5,9.5)
def star(fr,cx,cy,R,ang,glow=0.):
    K=4; sz=int(R*2.6); big=Image.new('L',(sz*K,sz*K),0); c=sz*K/2
    pts=[]
    tips=[(0,-1),(1,0),(0,1),(-1,0)]; ctrl=[(0.1,-0.1),(0.1,0.1),(-0.1,0.1),(-0.1,-0.1)]
    def rot(x,y): return (c+R*K*(x*math.cos(ang)-y*math.sin(ang)), c+R*K*(x*math.sin(ang)+y*math.cos(ang)))
    for i in range(4):
        p0=tips[i]; p2=tips[(i+1)%4]; q=ctrl[i]
        for j in range(40):
            u=j/40; x=(1-u)**2*p0[0]+2*(1-u)*u*q[0]+u*u*p2[0]; y=(1-u)**2*p0[1]+2*(1-u)*u*q[1]+u*u*p2[1]; pts.append(rot(x,y))
    ImageDraw.Draw(big).polygon(pts,fill=255); m=big.resize((sz,sz),Image.LANCZOS)
    g=Image.new('RGBA',(sz,sz)); gd=ImageDraw.Draw(g)
    for x in range(sz):
        u=x/(sz-1); col=(int(0*(1-u)+139*u),int(214*(1-u)+92*u),int(232*(1-u)+246*u),255); gd.line([(x,0),(x,sz)],fill=col)
    g.putalpha(m)
    if glow>0:
        gl=Image.new('RGBA',(sz,sz),(139,92,246,0)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*glow))); paste(fr,gl,cx,cy,1.4)
    paste(fr,g,cx,cy)
def dot(fr,p,a=1.):
    s,pad=shadow_img(26,26,13,6,int(90*a)); fr.alpha_composite(s,(round(p[0]-13-pad),round(p[1]-13-pad+3)))
    d=Image.new('RGBA',(26*4,26*4)); ImageDraw.Draw(d).ellipse([0,0,26*4-1,26*4-1],fill=(255,255,255,int(255*a))); d=d.resize((26,26),Image.LANCZOS); fr.alpha_composite(d,(round(p[0]-13),round(p[1]-13)))
def trail_draw(fr,dots,u,a):
    d=ImageDraw.Draw(fr)
    col=tuple(int(BG[i]+(c-BG[i])*a) for i,c in enumerate((181,171,160)))
    for (p,f) in dots:
        if f<=u: d.ellipse([p[0]-3,p[1]-3,p[0]+3,p[1]+3],fill=col+(255,))
def frame(t):
    fr=Image.new('RGBA',(W,H),BG+(255,))
    fo=1-sstep(prog(t,*FADE))  # global fade of everything but symbol
    # symbol (constant; pulse when dots leave)
    pulse=0
    for k in TL: pulse=max(pulse,math.sin(math.pi*prog(t,TL[k]['a'][0]-0.25,TL[k]['a'][0]+0.15)))
    paste(fr,symglow,190,552,1+0.25*pulse,0.55+0.45*pulse)
    paste(fr,sym,190,540,1+0.05*pulse)
    ct_lbl.draw(fr,1)
    for k in TL:
        tl=TL[k]
        for i,(dots,at) in enumerate(S[k]):
            ab=tl['a'] if i==0 else tl['b'] if i==1 else tl['c']
            u=sstep(prog(t,*ab))
            if u>0 and fo>0: trail_draw(fr,dots,u,fo)
    # AI node
    ai_p=prog(t,*AI_IN)
    if ai_p>0 and fo>0:
        hit=max([math.sin(math.pi*prog(t,h-0.05,h+0.45)) for h in HITS]+[0])
        sc=(0.6+0.4*outback(ai_p))*(1+0.08*hit)
        paste(fr,ring,960,540,sc,sstep(ai_p)*fo)
        wc=Image.new('RGBA',(400,400)); ImageDraw.Draw(wc).ellipse([0,0,399,399],fill=(255,255,255,255)); wc=wc.resize((136,136),Image.LANCZOS)
        paste(fr,wc,960,540,sc,sstep(ai_p)*fo)
        ang=sum(outback(prog(t,h,h+0.55),2.2) for h in HITS)*math.pi/2
        st=Image.new('RGBA',(W,H)); star(st,960,540,32*sc,ang,glow=0.6*hit)
        if fo<1: a=st.getchannel('A').point(lambda v:int(v*fo)); st.putalpha(a)
        fr.alpha_composite(st)
        ai_lbl.img_a=None
        if fo>0: paste(fr,ai_lbl.img,ai_lbl.cx,ai_lbl.cy,1,sstep(prog(t,2.2,2.6))*fo)
    for k in TL:
        tl=TL[k]; c=cores[k]
        cp=prog(t,tl['card'],tl['card']+0.5)
        if cp>0 and fo>0:
            layer=Image.new('RGBA',(W,H))
            c['card'].draw(layer,cp)
            y0=c['y0']
            def el(img,x,y,start,dur=0.4):
                p=prog(t,start,start+dur)
                if p>0: paste(layer,img,x+img.width/2,y+img.height/2,1,sstep(p),dy=(1-sstep(p))*14)
            if cp>=0.6:
                el(c['els']['logo'],420,y0+16,tl['logo'])
                sw=c['els']['sw']; n=5 if k=='pc' else 4
                for i in range(n):
                    piece=sw.crop((8+i*44-6,10-2,8+i*44+40,10+40)) if False else None
                p=prog(t,tl['sw'],tl['sw']+0.45)
                if p>0:
                    # reveal swatches left->right with mask
                    wv=int(sw.width*sstep(p)); part=sw.crop((0,0,max(1,wv),sw.height)); layer.alpha_composite(part,(424,y0+186))
                el(c['els']['aa'],560,y0+168,tl['aa'])
            if fo<1: layer.putalpha(layer.getchannel('A').point(lambda v:int(v*fo)))
            fr.alpha_composite(layer)
            c['lbl'].draw(fr,prog(t,tl['card'],tl['card']+0.4)*fo)
        idd=ids[k]; lp=prog(t,tl['lbl'],tl['lbl']+0.4)
        if lp>0 and fo>0:
            layer=Image.new('RGBA',(W,H)); idd['lbl'].draw(layer,lp)
            for i,pc in enumerate(idd['pieces']): pc.draw(layer,prog(t,tl['pcs']+i*0.12,tl['pcs']+i*0.12+0.5))
            if fo<1: layer.putalpha(layer.getchannel('A').point(lambda v:int(v*fo)))
            fr.alpha_composite(layer)
        # travelling dot
        for i,(dots,at) in enumerate(S[k]):
            ab=tl['a'] if i==0 else tl['b'] if i==1 else tl['c']
            p=prog(t,*ab)
            if 0<p<1: dot(fr,at(sstep(p)),min(1,p*6,(1-p)*6))
    return fr.convert('RGB')
if __name__=='__main__':
    only=[float(x) for x in sys.argv[2:]]
    if only:
        for tt in only: frame(tt).save(D+f'/test_{tt:.2f}.jpg',quality=85)
    else:
        N=int(T*FPS)
        for f in range(N): frame(f/FPS).save(OUT+f'{f:04d}.png')
