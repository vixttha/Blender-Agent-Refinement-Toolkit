// Reviewed asset-only retargeting. No executable input to BART.
import fs from 'node:fs';import assert from 'node:assert/strict';import {Matrix4,Vector3,Quaternion,Matrix3} from 'three';
const [input,output]=process.argv.slice(2),b=fs.readFileSync(input),n=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n);
const originalNodes=structuredClone(g.nodes),originalMeshes=structuredClone(g.meshes),oldSkin=g.skins[0],parts=[bin];let length=bin.length;
const types={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
function val(id){let a=g.accessors[id],v=g.bufferViews[a.bufferView],size=a.componentType===5126?4:a.componentType===5123?2:4,num=types[a.type],start=(v.byteOffset||0)+(a.byteOffset||0),stride=v.byteStride||size*num;return Array.from({length:a.count},(_,i)=>Array.from({length:num},(_,j)=>bin[a.componentType===5126?'readFloatLE':a.componentType===5123?'readUInt16LE':'readUInt32LE'](start+i*stride+j*size)))}
function acc(data,type,ct=5126,range=false,target){let a=ct===5123?new Uint16Array(data):new Float32Array(data),buf=Buffer.from(a.buffer),pad=(4-length%4)%4;if(pad){parts.push(Buffer.alloc(pad));length+=pad}let v={buffer:0,byteOffset:length,byteLength:buf.length};if(target)v.target=target;parts.push(buf);length+=buf.length;let bv=g.bufferViews.push(v)-1,o={bufferView:bv,componentType:ct,count:a.length/types[type],type};if(range){let k=types[type];o.min=Array(k).fill(Infinity);o.max=Array(k).fill(-Infinity);a.forEach((x,i)=>{o.min[i%k]=Math.min(o.min[i%k],x);o.max[i%k]=Math.max(o.max[i%k],x)})}return g.accessors.push(o)-1}
function matrix(o){return new Matrix4().compose(new Vector3(...(o.translation||[0,0,0])),new Quaternion(...(o.rotation||[0,0,0,1])),new Vector3(...(o.scale||[1,1,1])))}
function parentMap(nodes){let m=new Map();nodes.forEach((o,i)=>o.children?.forEach(k=>m.set(k,i)));return m}
const oldParents=parentMap(originalNodes),oldWorld=originalNodes.map((_,i)=>world(i,originalNodes,oldParents));function world(i,nodes,parents){let m=matrix(nodes[i]);while(parents.has(i)){i=parents.get(i);m.premultiply(matrix(nodes[i]))}return m}
const id=name=>g.nodes.findIndex(o=>o.name===name),root=id('Voltjaw_root'),body=id('body_pivot'),head=id('head_pivot'),jaw=id('jaw_hinge'),tail=Array.from({length:8},(_,i)=>id('tail_'+i));
let joints=[root,body],soft=[],rigid=[],attachmentMap={};
function child(p,name,t){let i=g.nodes.push({name,translation:t})-1;(g.nodes[p].children??=[]).push(i);joints.push(i);return i}
function detach(k){for(let o of g.nodes)if(o.children?.includes(k))o.children=o.children.filter(x=>x!==k);g.scenes[0].nodes=g.scenes[0].nodes.filter(x=>x!==k)}
function reparent(k,p){let pm=parentMap(g.nodes),w=world(k,g.nodes,pm),pw=world(p,g.nodes,pm);let pos=new Vector3(),rot=new Quaternion(),scale=new Vector3();pw.invert().multiply(w).decompose(pos,rot,scale);detach(k);let o=g.nodes[k];o.translation=pos.toArray();o.rotation=rot.toArray();o.scale=scale.toArray();(g.nodes[p].children??=[]).push(k)}
function chain(p,names,positions){let prev=[0,0,0];return names.map((name,i)=>{let q=positions[i],c=child(p,name,q.map((x,k)=>x-prev[k]));p=c;prev=q;return c})}
// Retain original animated pivots. New axial controls are independent deformation children.
const spine=chain(body,['spine_0','spine_1','spine_2','spine_3','spine_4'],[[.95,0,0],[.48,0,0],[0,0,0],[-.48,0,0],[-.96,0,0]]);
const neck=chain(body,['neck_0','neck_1','neck_2'],[[-.83,.015,0],[-1.05,.028,0],[-1.27,.04,0]]);
reparent(head,neck[2]);joints.push(head,jaw);
// Keep tail root under common root, preserving qualified root translation tracks.
reparent(tail[0],root);for(let i=0;i<8;i++){joints.push(tail[i]);if([1,3,5,7].includes(i)){let o=g.nodes[tail[i]],mid=child(tail[i-1],'tail_intermediate_'+i,o.translation.map(x=>x*.5));reparent(tail[i],mid)}}
const forks=[id('fork_-1'),id('fork_1')];joints.push(...forks);
const eyes=new Map(),limbs=new Map();
for(let side of [-1,1])for(let k=0;k<2;k++){let name='eye_'+side+'_'+k,o=g.nodes[id(name)],j=child(head,'joint_'+name,o.translation.slice());eyes.set(name,j);for(let x of [name,'pupil_'+side+'_'+k])reparent(id(x),j)}
for(let label of ['front_L','front_R','rear_L','rear_R']){
 const hip=id(label+'_hip'),knee=id(label+'_knee'),ankle=id(label+'_ankle'),gd=g.nodes[id(label+'_girdle')],girdle=child(body,label+'_girdle_joint',gd.translation.slice());reparent(hip,girdle);joints.push(hip,knee,ankle);const toes=[];
 for(let k=0;k<4;k++){let n=g.nodes[id(label+'_toe'+k)],toe=child(ankle,label+'_toe_joint_'+k,n.translation.slice());toes.push(toe);reparent(id(label+'_claw'+k),toe)}
 limbs.set(label,{hip,knee,ankle,girdle,toes});
}
assert.equal(joints.length,62);assert.equal(new Set(joints).size,62);
const ji=new Map(joints.map((j,i)=>[j,i])),pm=parentMap(g.nodes),bind=new Map(joints.map(j=>[j,world(j,g.nodes,pm)]));
function blend(a,b,t){t=Math.max(0,Math.min(1,t));return [[a,1-t],[b,t]]}
function axial(x,arr,points){if(x<=points[0])return [[arr[0],1]];if(x>=points.at(-1))return [[arr.at(-1),1]];let i=points.findIndex((p,k)=>k&&x<=p)-1;return blend(arr[i],arr[i+1],(x-points[i])/(points[i+1]-points[i]))}
const torso=id('continuous_torso'),chest=id('continuous_ventral_surface'),tailMesh=id('continuous_skinned_tail');
function weightsFor(name,local,w,oldJ,oldW){
 if(name==='continuous_skinned_tail')return oldJ.map((k,i)=>[oldSkin.joints[k],oldW[i]]).filter(x=>x[1]>1e-7);
 if(name==='continuous_torso'||name==='continuous_ventral_surface'||name.startsWith('gold_'))return axial(w.x,[...spine].reverse(),[-.96,-.48,0,.48,.95]);
 if(name==='muscular_neck')return axial(w.x,[head,...neck.slice(0,2).reverse(),spine[4]],[-1.85,-1.05,-.83,-.65]);
 if(['crocodilian_skull','upper_palate'].includes(name))return [[head,1]];
 if(['sculpted_lower_jaw','lower_oral_cavity','tongue'].includes(name))return [[jaw,1]];
 for(let [label,l] of limbs){if(!name.startsWith(label+'_'))continue;let suffix=name.slice(label.length+1);
 if(suffix==='girdle')return blend(l.girdle,l.hip,Math.max(0,Math.min(.55,-local.y*.45+.18)));
 if(suffix==='upper')return local.y>-.15?blend(l.hip,l.girdle,(local.y+.15)/.30):blend(l.hip,l.knee,Math.max(0,(-local.y-.29)/.20)*.65);
 if(suffix==='joint'||suffix==='shin')return local.y>-.12?blend(l.knee,l.hip,Math.max(0,(local.y+.12)/.25)*.35):blend(l.knee,l.ankle,Math.max(0,(-local.y-.29)/.20)*.60);
 if(suffix==='foot')return [[l.ankle,1]];
 if(/^toe[0-3]$/.test(suffix))return blend(l.toes[Number(suffix.at(-1))],l.ankle,Math.max(0,local.x)*.35);
 }
 return null;
}
// Bake primary mesh rest vertices and normals to common skin space. Keep original UV/index/material accessors.
for(let k=0;k<originalNodes.length;k++){let o=originalNodes[k];if(o.mesh===undefined)continue;let pr=originalMeshes[o.mesh].primitives[0],pos=val(pr.attributes.POSITION),norm=val(pr.attributes.NORMAL),oj=pr.attributes.JOINTS_0!==undefined?val(pr.attributes.JOINTS_0):null,ow=pr.attributes.WEIGHTS_0!==undefined?val(pr.attributes.WEIGHTS_0):null,m=oldWorld[k],nm=new Matrix3().getNormalMatrix(m),p=[],normal=[],j=[],w=[];let isSoft=weightsFor(o.name,new Vector3(...pos[0]),new Vector3(...pos[0]).applyMatrix4(m),oj?.[0],ow?.[0])!==null;
 if(isSoft){for(let i=0;i<pos.length;i++){let local=new Vector3(...pos[i]),wp=local.clone().applyMatrix4(m),wn=new Vector3(...norm[i]).applyMatrix3(nm).normalize();p.push(...wp.toArray());normal.push(...wn.toArray());let pairs=weightsFor(o.name,local,wp,oj?.[i],ow?.[i]).filter(x=>x[1]>1e-7);let sum=pairs.reduce((s,x)=>s+x[1],0);assert(sum>0&&pairs.length<=4);for(let z=0;z<4;z++){j.push(z<pairs.length?ji.get(pairs[z][0]):0);w.push(z<pairs.length?pairs[z][1]/sum:0)}}assert(j.every(Number.isInteger),o.name);let attributes={...pr.attributes,POSITION:acc(p,'VEC3',5126,true,34962),NORMAL:acc(normal,'VEC3',5126,false,34962),JOINTS_0:acc(j,'VEC4',5123,false,34962),WEIGHTS_0:acc(w,'VEC4',5126,false,34962)};g.nodes[k].mesh=g.meshes.push({name:o.name+'_weighted',primitives:[{...pr,attributes}]})-1;detach(k);g.scenes[0].nodes.push(k);Object.assign(g.nodes[k],{translation:[0,0,0],rotation:[0,0,0,1],scale:[1,1,1],skin:0});soft.push(o.name);
 }else{let p=parentMap(g.nodes).get(k);if(o.name.startsWith('osteoderm_')||o.name.startsWith('dorsal_spike_')||o.name.startsWith('ventral_scute_')){let x=new Vector3().setFromMatrixPosition(m).x;let closest=spine.reduce((a,j)=>Math.abs(new Vector3().setFromMatrixPosition(bind.get(j)).x-x)<Math.abs(new Vector3().setFromMatrixPosition(bind.get(a)).x-x)?j:a,spine[0]);reparent(k,closest);p=closest}assert(ji.has(p),o.name+' parent '+g.nodes[p]?.name);rigid.push(o.name);attachmentMap[o.name]=g.nodes[p].name;}
}
g.skins=[{name:'Voltjaw deformation skeleton',joints,skeleton:root,inverseBindMatrices:acc(joints.flatMap(j=>bind.get(j).clone().invert().toArray()),'MAT4')}];
// Replace body scale tracks with local chest/spine translation, retaining clip timing.
for(let a of g.animations){let c=a.channels.filter(c=>c.target.node===torso||c.target.node===chest);
 a.channels=a.channels.filter(ch=>ch.target.node!==torso&&ch.target.node!==chest);
 if(a.name==='Idle'&&c.length){let input=a.samplers[c[0].sampler].input,times=val(input).flat(),duration=times.at(-1);for(let j of [spine[2],spine[3],spine[4]]){let t=g.nodes[j].translation,values=times.flatMap(x=>[t[0],t[1]+.003*Math.sin(2*Math.PI*x/duration),t[2]]),s=a.samplers.push({input,output:acc(values,'VEC3'),interpolation:'LINEAR'})-1;a.channels.push({sampler:s,target:{node:j,path:'translation'}})}}
 // Remove orphan animation samplers.
 let samplers=[];for(let ch of a.channels){samplers.push(a.samplers[ch.sampler]);ch.sampler=samplers.length-1}a.samplers=samplers;
}
// Remove unused mesh definitions (old accessors kept for immutable provenance; validator may report info).
let used=[...new Set(g.nodes.filter(o=>o.mesh!==undefined).map(o=>o.mesh))],map=new Map(used.map((x,i)=>[x,i]));g.meshes=used.map(i=>g.meshes[i]);for(let o of g.nodes){if(o.mesh!==undefined)o.mesh=map.get(o.mesh);if(o.children?.length===0)delete o.children}
g.asset.generator='Voltjaw v0.0.3 hybrid deformation skeleton';let pad=(4-length%4)%4;if(pad){parts.push(Buffer.alloc(pad));length+=pad}g.buffers=[{byteLength:length}];let js=Buffer.from(JSON.stringify(g));js=Buffer.concat([js,Buffer.alloc((4-js.length%4)%4,32)]);let h=Buffer.alloc(20),bh=Buffer.alloc(8);h.writeUInt32LE(0x46546c67);h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4e4f534a,16);bh.writeUInt32LE(length);bh.writeUInt32LE(0x004e4942,4);fs.writeFileSync(output,Buffer.concat([h,js,bh,...parts]));fs.writeFileSync('output/rig-manifest.json',JSON.stringify({joints:joints.map(j=>g.nodes[j].name),soft,rigid,attachmentMap},null,2));console.log('RIG',JSON.stringify({joints:joints.length,soft:soft.length,rigid:rigid.length}));
