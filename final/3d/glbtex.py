# 把 baseColor 與 ORM 貼圖塞進 GLB 的第一個材質。usage: glbtex.py in.glb out.glb base.jpg [metal.jpg rough.jpg]
import sys, json, struct, io
from PIL import Image
src,dst,base=sys.argv[1:4]; metal,rough=(sys.argv[4:6]+[None,None])[:2]
b=open(src,'rb').read(); assert b[:4]==b'glTF'
jl=struct.unpack_from('<I',b,12)[0]; J=json.loads(b[20:20+jl]); o=20+jl
bl=struct.unpack_from('<I',b,o)[0]; BIN=bytearray(b[o+8:o+8+bl])
def add_img(data,mime):
    while len(BIN)%4: BIN.append(0)
    J.setdefault('bufferViews',[]).append({'buffer':0,'byteOffset':len(BIN),'byteLength':len(data)}); BIN.extend(data)
    J.setdefault('images',[]).append({'bufferView':len(J['bufferViews'])-1,'mimeType':mime})
    J.setdefault('samplers',[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}])
    J.setdefault('textures',[]).append({'sampler':0,'source':len(J['images'])-1}); return len(J['textures'])-1
tb=add_img(open(base,'rb').read(),'image/jpeg')
m=J['materials'][0]; p=m.setdefault('pbrMetallicRoughness',{})
p['baseColorTexture']={'index':tb}; p['baseColorFactor']=[1,1,1,1]
if metal and rough:
    im=Image.open(base); W,H=im.size
    r=Image.open(rough).convert('L').resize((W,H)); mt=Image.open(metal).convert('L').resize((W,H))
    orm=Image.merge('RGB',(Image.new('L',(W,H),255),r,mt)); f=io.BytesIO(); orm.save(f,'JPEG',quality=88)
    p['metallicRoughnessTexture']={'index':add_img(f.getvalue(),'image/jpeg')}; p['metallicFactor']=1; p['roughnessFactor']=1
else:
    p['metallicFactor']=0; p['roughnessFactor']=0.8
J['buffers'][0]['byteLength']=len(BIN)
js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
while len(BIN)%4: BIN.append(0)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(BIN))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(BIN),0x004E4942)+bytes(BIN)
open(dst,'wb').write(out); print('wrote',dst,len(out),'textures',len(J['textures']),'anims',[a.get('name') for a in J.get('animations',[])])
