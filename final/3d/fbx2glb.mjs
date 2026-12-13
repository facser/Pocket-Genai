// Mixamo FBX -> GLB（three.js r128 FBXLoader + GLTFExporter，在 Node 跑）
// 準備：npm i three@0.128.0，並把 node_modules/three/package.json 加上 "type":"module"、main 改成 build/three.module.js
// 用法：node fbx2glb.mjs out.glb 帶皮膚的.fbx 動作1.fbx=idle 動作2.fbx=run ...
// 之後：python glbtex.py out.glb final.glb 底色.jpg 金屬度.jpg 粗糙度.jpg
import fs from 'fs';
globalThis.window = globalThis; globalThis.self = globalThis;
class FR { readAsArrayBuffer(b){ b.arrayBuffer().then(a=>{this.result=a; this.onloadend&&this.onloadend(); this.onload&&this.onload();}); }
           readAsDataURL(b){ b.arrayBuffer().then(a=>{this.result='data:application/octet-stream;base64,'+Buffer.from(a).toString('base64'); this.onloadend&&this.onloadend();}); } }
globalThis.FileReader = FR;
const THREE = await import('three');
THREE.TextureLoader.prototype.load = function(url){ const t=new THREE.Texture(); t.name=String(url).slice(0,40); return t; };
const { FBXLoader } = await import('three/examples/jsm/loaders/FBXLoader.js');
const { BufferGeometryUtils } = await import('three/examples/jsm/utils/BufferGeometryUtils.js'); const mergeVertices = BufferGeometryUtils.mergeVertices;
const { GLTFExporter } = await import('three/examples/jsm/exporters/GLTFExporter.js');
const ab = p => { const b=fs.readFileSync(p); return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength); };
// 動作名稱後加 ! 代表去掉 Hips 水平位移（原地播放），例如 attack.fbx=attack!
const [out, base, ...clips] = process.argv.slice(2);
const L = new FBXLoader();
const root = L.parse(ab(base), '');
const boneNames = new Set(); root.traverse(o=>{ if(o.isBone) boneNames.add(o.name); });
const anims = [];
for (const spec of clips) {
  const i = spec.lastIndexOf('='); const file = spec.slice(0,i), name = spec.slice(i+1);
  const o = L.parse(ab(file), '');
  const c = o.animations[0]; if (!c) { console.log('no clip in', file); continue; }
  const inplace = name.endsWith('!'); c.name = name.replace('!','');
  if (inplace) { const tr=c.tracks.find(t=>/Hips\.position$/.test(t.name)); if (tr) { const v=tr.values; for (let k=0;k<v.length;k+=3){ v[k]=v[0]; v[k+2]=v[2]; } } }
  const before=c.tracks.length;
  c.tracks = c.tracks.filter(t => boneNames.has(t.name.split('.')[0]));
  // 去掉 Hips 位移的水平分量以外不動；保持原樣
  anims.push(c);
  console.log('clip', c.name, inplace?'(in place)':'', c.duration.toFixed(2)+'s', 'tracks', c.tracks.length+'/'+before);
}
let info = { bones: boneNames.size, meshes: [] };
root.traverse(o => { if (o.isMesh) { info.meshes.push([o.name, o.isSkinnedMesh, o.geometry.attributes.position.count]);
  o.geometry.deleteAttribute('normal'); o.geometry = mergeVertices(o.geometry, 1e-4); o.geometry.computeVertexNormals(); { const uv=o.geometry.attributes.uv; for(let i=0;i<uv.count;i++) uv.setY(i,1-uv.getY(i)); }
  info.meshes.push(['merged', o.geometry.attributes.position.count]);
  o.material = new THREE.MeshStandardMaterial({ name: 'body', color: 0xffffff, metalness: 1, roughness: 1 }); } });
// FBX 原始姿勢動作（只有 1 格）不需要
root.animations = [];
const wrap = new THREE.Group(); wrap.name = 'root'; wrap.scale.setScalar(0.01); wrap.add(root);
new GLTFExporter().parse(wrap, res => { fs.writeFileSync(out, Buffer.from(res)); console.log(JSON.stringify(info), 'wrote', out, res.byteLength); },
  { binary: true, animations: anims, onlyVisible: false, embedImages: false });
