import fs from 'node:fs';import assert from 'node:assert/strict';import {Quaternion,Vector3} from 'three';
const [input,output]=process.argv.slice(2),manifest=JSON.parse(fs.readFileSync('v5/animations.json')),b=fs.readFileSync(input),n=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n),parts=[bin];let length=bin.length;
const ids=new Map(g.nodes.map((o,i)=>[o.name,i])),rest=name=>g.nodes[ids.get(name)],TAU=2*Math.PI,clamp=x=>Math.max(0,Math.min(1,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t,curve=(v,t)=>{let x=clamp(t)*(v.length-1),i=Math.min(v.length-2,Math.floor(x));return mix(v[i],v[i+1],smooth(x-i))},wave=(t,i=0)=>Math.sin(TAU*t-i),q=(axis,a)=>new Quaternion().setFromAxisAngle(new Vector3(...axis),a),X=[1,0,0],Y=[0,1,0],Z=[0,0,1];
const limbs=['front_L','front_R','rear_L','rear_R'],axial=['spine_0','spine_1','spine_2','spine_3','spine_4'],tails=['tail_0','tail_1','tail_2','tail_3','tail_4','tail_5','tail_6','tail_7'];
function acc(data,type,range=false){let a=new Float32Array(data),buf=Buffer.from(a.buffer),pad=(4-length%4)%4;if(pad){parts.push(Buffer.alloc(pad));length+=pad}let v=g.bufferViews.push({buffer:0,byteOffset:length,byteLength:buf.length})-1;parts.push(buf);length+=buf.length;let obj={bufferView:v,componentType:5126,count:a.length/(type==='SCALAR'?1:type==='VEC3'?3:4),type};if(range){obj.min=[a[0]];obj.max=[a.at(-1)]}return g.accessors.push(obj)-1}
// Stance anchors are world-relative. The root trajectory is metadata, so invert it
// before solving the portable local limb pose. Knee's fixed lateral offset is
// retained; the hip's X rotation makes the two-link solution three-dimensional.
function motion(c,t){return c.distance*(c.trajectory==='accelerate'?t*t:c.trajectory==='decelerate'?1-(1-t)*(1-t):t)}
function landTarget(c,label,t){let front=label.startsWith('front'),right=label.endsWith('_R'),group=front===right?0:1,side=right?1:-1,hipX=front?-.86:.88,footZ=side*.64;
 let nominal=new Vector3(hipX,.10,footZ),yaw=c.yaw*t,origin=new Vector3(motion(c,t),0,0),point,footYaw=0;
 if(c.stance.type==='start-stop'){let [a,b]=c.stance.swingWindows[group],s=smooth((t-a)/(b-a)),walkX=group===0?-.21:.14,start=nominal.clone(),end=nominal.clone();if(c.id==='Walk_start')end.x+=c.distance+walkX;else{start.x+=walkX;end.x+=c.distance}point=start.lerp(end,s);if(t>a&&t<b)point.y+=.065*Math.sin(Math.PI*(t-a)/(b-a))**2;
 }else{let phase=group*.5,u=(t+phase)%1,t0=t-u,duty=c.stance.duty;function anchor(at){return nominal.clone().applyAxisAngle(new Vector3(...Y),c.yaw*at).add(new Vector3(motion(c,at),0,0))}
 let a=t0+duty/2,b=a+1;point=anchor(a);footYaw=c.yaw*a;if(u>=duty){let w=(u-duty)/(1-duty),f=smooth(w);point.lerp(anchor(b),f);point.y+=(c.id==='Belly_crawl'?.035:.09)*Math.sin(Math.PI*w)**2;footYaw=mix(c.yaw*a,c.yaw*b,f)}}
 point.sub(origin).applyAxisAngle(new Vector3(...Y),-yaw);return {point,footYaw:footYaw-yaw,hipX,hipZ:side*.46,side}}
function sample(c,t){const out=new Map(),rot=(name,axis,a,absolute=false)=>{let r=rest(name);assert(r,name);let v=q(axis,a);if(!absolute)v=new Quaternion(...(r.rotation||[0,0,0,1])).multiply(v);out.set(name+':rotation',v.normalize().toArray())},translate=(name,v)=>out.set(name+':translation',v),shift=(name,x,y,z)=>translate(name,(rest(name).translation||[0,0,0]).map((v,i)=>v+[x,y,z][i]));
let id=c.id,body=0,tailAmp=.035,spineAmp=.012,head=0,jaw=0,rootRoll=0,rootLift=0,rootPitch=0,rootLateral=0,swim=0,step=0,turn=0,posture=0,env=0,land=false,attack=0;
const pulse=Math.sin(Math.PI*t)**2;
switch(id){
case 'Stalk':land=true;body=-.075;step=-c.distance;tailAmp=.055;head=.035;break;
case 'Belly_crawl':land=true;body=-.17;step=-c.distance;tailAmp=.065;head=.045;break;
case 'Backstep':land=true;step=-c.distance;tailAmp=.065;break;
case 'Turn_left':case 'Turn_right':land=true;turn=Math.sign(c.yaw)*.12;tailAmp=.10*pulse;break;
case 'Walk_start':land=true;step=.20*smooth(t);tailAmp=.045+.045*t;break;
case 'Walk_stop':land=true;step=.20*(1-smooth(t));tailAmp=.09-.045*t;break;
case 'Float_idle':swim=.45;body=.15;tailAmp=.065;spineAmp=.02;break;
case 'Swim':swim=1;body=.22;tailAmp=.16;spineAmp=.035;break;
case 'Swim_fast':swim=1;body=.22;tailAmp=.23;spineAmp=.045;break;
case 'Dive':swim=1;body=.22;rootLift=-.85*smooth(t);rootPitch=.10*pulse;tailAmp=.13;spineAmp=.03;break;
case 'Surface':swim=1;body=.22;rootLift=-.85*(1-smooth(t));rootPitch=-.10*pulse;tailAmp=.13;spineAmp=.03;break;
case 'Water_entry':swim=smooth(t);body=.22*swim;rootLift=-.25*swim;rootPitch=.07*pulse;tailAmp=.09;break;
case 'Water_exit':swim=1-smooth(t);body=.22*swim;rootLift=-.25*swim;rootPitch=-.07*pulse;tailAmp=.09;break;
case 'Lunge':body=curve([0,-.10,.08,.02,0],t);head=curve([0,-.07,.06,.02,0],t);jaw=curve([0,.20,.50,.08,0],t);tailAmp=.10*pulse;attack=.16*pulse;break;
case 'Bite_hold':jaw=curve([0,.32,.20,.20,0],t);head=.04*pulse;tailAmp=.045;break;
case 'Death_roll':rootRoll=TAU*smooth(t);rootLift=.94*(1-Math.cos(rootRoll));rootLateral=-.94*Math.sin(rootRoll);jaw=.14*pulse;tailAmp=.10*pulse;swim=.55*pulse;break;
case 'Tail_sweep':tailAmp=.22*pulse;turn=.09*pulse;break;
case 'Electric_burst':body=-.065*pulse;head=-.08*pulse;jaw=.38*pulse;tailAmp=.09*pulse;break;
case 'Lie_down':body=-.28*smooth(t);head=.055*smooth(t);tailAmp=0;break;
case 'Rest_idle':body=-.28+.003*wave(t);head=.055+.004*wave(t);tailAmp=0;spineAmp=.005;break;
case 'Rise':body=-.28*(1-smooth(t));head=.055*(1-smooth(t));tailAmp=0;break;
case 'Feed':jaw=curve([0,.28,.06,.32,0],t);head=curve([0,.09,.04,.10,0],t);tailAmp=.025;break;
case 'Hit_left':case 'Hit_right':rootRoll=(id==='Hit_left'?.055:-.055)*pulse;rootLift=.065*pulse;head=.05*pulse;tailAmp=.07*pulse;break;
case 'Death':body=-.28*smooth(t);rootRoll=.18*smooth(t);rootLift=.12*smooth(t);head=.12*smooth(t);jaw=.12*smooth(t);tailAmp=.045*(1-smooth(t));spineAmp=.008*(1-smooth(t));break;
default:throw Error(id)}
let rq=q(X,rootRoll).multiply(q(Z,rootPitch));out.set('Voltjaw_root:rotation',rq.toArray());shift('Voltjaw_root',0,rootLift,rootLateral);shift('body_pivot',0,body,0);rot('head_pivot',Z,head);rot('jaw_hinge',Z,jaw);axial.forEach((name,i)=>rot(name,Y,spineAmp*wave(t,i*.65)*(swim||.25)));
for(let i=0;i<tails.length;i++){let a=id==='Tail_sweep'?tailAmp*Math.sin(TAU*t-i*.12):tailAmp*wave(t,i*.48);rot(tails[i],Y,a)}shift('tail_0',0,body,0);for(let i of [1,3,5,7])rot('tail_intermediate_'+i,Y,swim*.035*wave(t,i*.48));
for(let label of limbs){let front=label.startsWith('front'),right=label.endsWith('_R'),sign=front?1:-1,x=0,y=.10,alpha=0,footYaw=0,down;
 if(land){let target=landTarget(c,label,t),v=target.point; x=v.x-target.hipX;let dy=v.y-(.82+body),dz=v.z-target.hipZ,z0=target.side*.18;let planar=-Math.sqrt(Math.max(1e-10,dy*dy+dz*dz-z0*z0));alpha=Math.atan2(dz,dy)-Math.atan2(z0,planar);down=-planar;footYaw=target.footYaw;}
 if(['Lie_down','Rest_idle','Rise','Death'].includes(id)){let side=right?1:-1,dy=.10-(.82+body),dz=side*(.18+.20*Math.max(0,-body/.28)),z0=side*.18,planar=-Math.sqrt(dy*dy+dz*dz-z0*z0);alpha=Math.atan2(dz,dy)-Math.atan2(z0,planar);down=-planar;}if(attack)x=-attack*(front?1:.3);if(down===undefined)down=.82+body-y;
 let cos=(x*x+down*down-2*.44*.44)/(2*.44*.44);if(land||swim===0)assert(cos<1.001&&cos> -1.001,'unreachable grounded leg '+id+' '+label+' '+t);let k=sign*Math.acos(Math.max(-1,Math.min(1,cos))),h=Math.atan2(x,down)-Math.atan2(.44*Math.sin(k),.44+.44*Math.cos(k));
 h=mix(h,front?-.70:.72,swim);k=mix(k,front?1.75:-1.75,swim);let hip=q(X,alpha).multiply(q(Z,h)),knee=q(Z,k),foot=hip.clone().multiply(knee).invert().multiply(q(Y,footYaw));out.set(label+'_hip:rotation',hip.toArray());out.set(label+'_knee:rotation',knee.toArray());out.set(label+'_ankle:rotation',foot.toArray());
}
return out}
function firstValue(a,s){let access=g.accessors[s.output],v=g.bufferViews[access.bufferView],count=access.type==='VEC4'?4:3,offset=(v.byteOffset||0)+(access.byteOffset||0);return Array.from({length:count},(_,i)=>bin.readFloatLE(offset+4*i))}
const inheritedWalk=g.animations.find(a=>a.name==='Walk'),walkFirst=new Map(inheritedWalk.channels.map(ch=>[g.nodes[ch.target.node].name+':'+ch.target.path,firstValue(inheritedWalk,inheritedWalk.samplers[ch.sampler])]));
function joinWalk(c,poses){if(!['Walk_start','Walk_stop'].includes(c.id))return;let at=c.id==='Walk_start'?1:0;for(let i=0;i<poses.length;i++){let t=i/(poses.length-1),f=smooth(at?t:1-t);for(let [key,value] of walkFirst){if(!poses[i].has(key)||limbs.some(l=>key.startsWith(l+'_')))continue;let a=poses[i].get(key);poses[i].set(key,a.length===4?new Quaternion(...a).slerp(new Quaternion(...value),f).toArray():a.map((v,k)=>mix(v,value[k],f)))}}}
for(let c of manifest.clips.filter(c=>!c.inherited)){let frames=c.frames,steps=frames,poses=Array.from({length:steps+1},(_,i)=>sample(c,i/steps));joinWalk(c,poses);let times=Array.from({length:steps+1},(_,i)=>i/24+(i===steps?1e-6:0)),input=acc(times,'SCALAR',true),anim={name:c.id,samplers:[],channels:[]};for(let key of poses[0].keys()){let [name,path]=key.split(':'),data=poses.flatMap(p=>p.get(key));assert(data.every(Number.isFinite));let sampler=anim.samplers.push({input,output:acc(data,path==='rotation'?'VEC4':'VEC3'),interpolation:'LINEAR'})-1;anim.channels.push({sampler,target:{node:ids.get(name),path}})}g.animations.push(anim)}
assert.equal(g.animations.length,33);g.asset.generator='Voltjaw v0.0.5 behavior library';g.buffers=[{byteLength:length}];let js=Buffer.from(JSON.stringify(g));js=Buffer.concat([js,Buffer.alloc((4-js.length%4)%4,32)]);let h=Buffer.alloc(20),bh=Buffer.alloc(8);h.writeUInt32LE(0x46546c67);h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4e4f534a,16);bh.writeUInt32LE(length);bh.writeUInt32LE(0x004e4942,4);fs.writeFileSync(output,Buffer.concat([h,js,bh,...parts]));console.log('ANIMATIONS '+g.animations.length);
