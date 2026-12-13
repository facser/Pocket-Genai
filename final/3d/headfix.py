# 哥布林頭頂（原圖看不到）被貼成灰藍色：把頭部範圍內偏藍/灰的貼圖像素改成臉部的綠色皮膚
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
obj, tex, out = sys.argv[1:4]
V=[];T=[];F=[]
for l in open(obj,encoding='utf-8'):
    if l.startswith('v '): V.append(list(map(float,l.split()[1:4])))
    elif l.startswith('vt '): T.append(list(map(float,l.split()[1:3])))
    elif l.startswith('f '): F.append([tuple(int(x)-1 for x in t.split('/')[:2]) for t in l.split()[1:]])
V=np.array(V);T=np.array(T)
im=Image.open(tex).convert('RGB'); W,H=im.size; A=np.asarray(im).astype(float)
ymax,ymin=V[:,1].max(),V[:,1].min(); h=ymax-ymin
mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
for f in F:
    vs=[V[a] for a,_ in f]
    if min(p[1] for p in vs) > ymax-0.20*h:     # 頭部（含耳朵）
        d.polygon([(T[b][0]*W,(1-T[b][1])*H) for _,b in f],fill=255)
M=np.asarray(mask.filter(ImageFilter.MaxFilter(5)))>0
r,g,b=A[...,0],A[...,1],A[...,2]
mx=A.max(-1); mn=A.min(-1); sat=(mx-mn)/(mx+1e-6)
bad=M&(((b>=g-4)&(b>=r-10))|(sat<0.12))
skin=M&(g>r)&(g>b+8)&(sat>0.18)
print('head px',M.sum(),'bad',bad.sum(),'skin',skin.sum())
ref=np.median(A[skin],axis=0); print('skin ref',ref.round())
lum=A[bad].mean(-1,keepdims=True); refl=ref.mean()
A2=A.copy(); A2[bad]=np.clip(ref*(0.55+0.45*lum/refl),0,255)
o=Image.fromarray(A2.astype(np.uint8))
# 邊界柔化
soft=Image.fromarray((bad*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
o=Image.composite(o,im,soft); o.save(out,quality=92); print('saved',out)
