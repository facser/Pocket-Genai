# 把 GLB 內所有貼圖縮到指定尺寸並重新打包。usage: glbshrink.py in.glb out.glb 1024
import sys, json, struct, io
from PIL import Image
src,dst,size=sys.argv[1],sys.argv[2],int(sys.argv[3])
b=open(src,'rb').read(); jl=struct.unpack_from('<I',b,12)[0]; J=json.loads(b[20:20+jl]); o=20+jl
bl=struct.unpack_from('<I',b,o)[0]; BIN=b[o+8:o+8+bl]
img_views={im['bufferView'] for im in J.get('images',[])}
newbin=bytearray(); remap={}
for i,bv in enumerate(J['bufferViews']):
    data=BIN[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
    if i in img_views:
        im=Image.open(io.BytesIO(data)); mode='RGBA' if im.mode in('RGBA','LA') else 'RGB'
        im=im.convert(mode)
        if max(im.size)>size: im=im.resize((size,size*im.size[1]//im.size[0]),Image.LANCZOS)
        f=io.BytesIO(); (im.save(f,'PNG') if mode=='RGBA' else im.save(f,'JPEG',quality=88)); data=f.getvalue()
        for m in J['images']:
            if m['bufferView']==i: m['mimeType']='image/png' if mode=='RGBA' else 'image/jpeg'
    while len(newbin)%4: newbin.append(0)
    bv['byteOffset']=len(newbin); bv['byteLength']=len(data); newbin.extend(data)
while len(newbin)%4: newbin.append(0)
J['buffers'][0]['byteLength']=len(newbin)
js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
out=struct.pack('<III',0x46546C67,2,28+len(js)+len(newbin))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(newbin),0x004E4942)+bytes(newbin)
open(dst,'wb').write(out); print(dst,len(b),'->',len(out),'images',len(J.get('images',[])),[m.get('name') for m in J.get('materials',[])])
