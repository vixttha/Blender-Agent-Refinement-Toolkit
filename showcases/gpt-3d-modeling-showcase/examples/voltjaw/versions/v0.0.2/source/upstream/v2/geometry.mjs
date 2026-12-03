// Deterministic geometry authoring, independent of BART's fixed worker.
export const TAU=2*Math.PI;
export const add=(a,b)=>a.map((v,i)=>v+b[i]);
export const sub=(a,b)=>a.map((v,i)=>v-b[i]);
export const mul=(a,s)=>a.map(v=>v*s);
export const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export const unit=a=>mul(a,1/(Math.hypot(...a)||1));
export const quat=(a,axis=[0,0,1])=>[...axis.map(x=>x*Math.sin(a/2)),Math.cos(a/2)];
export const align=(v)=>{const a=[0,1,0],b=unit(v),dot=b[1];if(dot<-.999999)return [1,0,0,0];const c=cross(a,b),q=[...c,1+dot];return q.map(x=>x/Math.hypot(...q))};
function finish(p,uv,idx){const n=Array.from({length:p.length},()=>[0,0,0]);for(let i=0;i<idx.length;i+=3){const [a,b,c]=idx.slice(i,i+3),v=cross(sub(p[b],p[a]),sub(p[c],p[a]));for(const k of [a,b,c])n[k]=add(n[k],v)}return {p:p.flat(),n:n.map(unit).flat(),uv:uv.flat(),idx}}
export function sweep(sections,radial=24,detail=0,axial=3){
 const rings=[];for(let k=0;k<sections.length-1;k++){let a=sections[k],b=sections[k+1];for(let h=0;h<axial;h++){let t=h/axial;rings.push(a.map((v,i)=>v+(b[i]-v)*t))}}rings.push(sections.at(-1));
 const p=[],uv=[],idx=[];for(let i=0;i<rings.length;i++){let [x,y,z,ry,rz]=rings[i];for(let j=0;j<=radial;j++){let a=TAU*(j%radial)/radial,noise=1+detail*Math.sin(a*6+i*.91)*Math.sin(a*3-i*.72);p.push([x,y+ry*Math.cos(a)*noise,z+rz*Math.sin(a)*noise]);uv.push([i/(rings.length-1),j/radial])}}
 for(let i=0;i<rings.length-1;i++)for(let j=0;j<radial;j++){let a=i*(radial+1)+j,b=a+1,c=a+radial+1,d=c+1;idx.push(a,b,c,b,d,c)}
 for(let end of [0,1]){let i=end?rings.length-1:0,[x,y,z]=rings[i],center=p.length;p.push([x,y,z]);uv.push([end,.5]);for(let j=0;j<radial;j++){let a=i*(radial+1)+j,b=a+1;if(end)idx.push(center,a,b);else idx.push(center,b,a)}}
 return finish(p,uv,idx)
}
export function ellipsoid(rx=1,ry=1,rz=1,radial=16,steps=10){let s=[];for(let i=0;i<=steps;i++){let a=Math.PI*i/steps;s.push([-rx*Math.cos(a),0,0,Math.max(.012,Math.sin(a))*ry,Math.max(.012,Math.sin(a))*rz])}return sweep(s,radial,0,1)}
export function tube(points,radii,radial=8){const p=[],uv=[],idx=[];for(let i=0;i<points.length;i++){let dir=unit(sub(points[Math.min(i+1,points.length-1)],points[Math.max(i-1,0)])),ref=Math.abs(dir[1])>.9?[0,0,1]:[0,1,0],u=unit(cross(ref,dir)),v=cross(dir,u);for(let j=0;j<=radial;j++){let a=TAU*(j%radial)/radial;p.push(add(points[i],mul(add(mul(u,Math.cos(a)),mul(v,Math.sin(a))),radii[i])));uv.push([i/(points.length-1),j/radial])}}
 for(let i=0;i<points.length-1;i++)for(let j=0;j<radial;j++){let a=i*(radial+1)+j,b=a+1,c=a+radial+1,d=c+1;idx.push(a,b,c,b,d,c)}
 for(let end of [0,1]){let i=end?points.length-1:0,center=p.length;p.push(points[i]);uv.push([end,.5]);for(let j=0;j<radial;j++){let a=i*(radial+1)+j,b=a+1;if(end)idx.push(center,a,b);else idx.push(center,b,a)}}return finish(p,uv,idx)}
// Sweep along bent centerline; flattened cross-section for irregular blade.
export function blade(points,widths,depths){const p=[],uv=[],idx=[],ring=6;for(let i=0;i<points.length;i++){const d=unit(sub(points[Math.min(i+1,points.length-1)],points[Math.max(i-1,0)])),u=unit([-d[1],d[0],0]);for(let j=0;j<=ring;j++){let a=TAU*(j%ring)/ring;p.push(add(points[i],add(mul(u,Math.cos(a)*widths[i]),[0,0,Math.sin(a)*depths[i]])));uv.push([i/(points.length-1),j/ring])}}for(let i=0;i<points.length-1;i++)for(let j=0;j<ring;j++){let a=i*(ring+1)+j,b=a+1,c=a+ring+1,d=c+1;idx.push(a,b,c,b,d,c)}for(let end of [0,1]){let i=end?points.length-1:0,k=p.length;p.push(points[i]);uv.push([end,.5]);for(let j=0;j<ring;j++){let a=i*(ring+1)+j,b=a+1;if(end)idx.push(k,a,b);else idx.push(k,b,a)}}return finish(p,uv,idx)}
