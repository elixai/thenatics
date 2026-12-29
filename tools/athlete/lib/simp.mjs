import {MeshoptSimplifier as S} from 'meshoptimizer'; import fs from 'fs';
await S.ready; const j=JSON.parse(fs.readFileSync('simp_in.json')); const out={};
for(const k in j){const p=new Float32Array(j[k].v.flat()), f=new Uint32Array(j[k].f.flat()); const [r,e]=S.simplify(f,p,3,Math.floor(j[k].target)*3,1,['LockBorder'].filter(()=>j[k].lock)); out[k]=Array.from(r); console.log(k,f.length/3,'->',r.length/3,'err',e.toFixed(4))}
fs.writeFileSync('simp_out.json',JSON.stringify(out));
