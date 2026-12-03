import cv2,numpy as np,glob
F=sorted(glob.glob('a_*.png'))
mx=cv2.imread('mask.png',0)>0
mx=cv2.dilate(mx.astype(np.uint8),np.ones((61,61),np.uint8))>0
im=np.mean([cv2.imread(f).astype(np.float32) for f in F[::8]],0)
H,W=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
y=yy/H; u=((xx-960)/960)**2
B=[np.ones_like(y),y,y**2,y**3,u,u*y,u*y*y,u*u,u*u*y]
A=np.stack([b[~mx] for b in B],1)
M=np.stack(B,-1)
bgm=np.zeros((H,W,3),np.float32)
for c in range(3):
    co,*_=np.linalg.lstsq(A,im[...,c][~mx],rcond=None);bgm[...,c]=M@co
r=np.abs(im-bgm)[~mx];print('residual mean/max',r.mean(),np.percentile(r,99.9))
np.save('bgm.npy',bgm);cv2.imwrite('bgm.png',bgm.clip(0,255).astype(np.uint8))
