import {Asset} from './gltf.mjs';
import {TAU,quat,align,ellipsoid,sweep,tube,blade,add,sub,mul} from './geometry.mjs';
const A=new Asset(),g=A.g,tex=A.texture();
const skin=A.mat('Charcoal reptile scales',[.095,.106,.125],.10,.76,undefined,tex),armor=A.mat('Osteoderm slate',[.065,.083,.108],.22,.57),belly=A.mat('Ventral scutes',[.29,.22,.13],.04,.81),gold=A.mat('Bioelectric gold',[1,.36,.012],.30,.33,[1,.28,.008]),ivory=A.mat('Conductive ivory',[.75,.60,.37],.35,.41),dark=A.mat('Pupil / nostril',[.008,.006,.004],0,.53),mouth=A.mat('Oral tissue',[.065,.015,.019],0,.68),eye=A.mat('Amber iris',[1,.65,.08],.15,.24,[1,.39,.02]);
const root=A.node('Voltjaw_root',null),body=A.node('body_pivot',root,[0,.94,0]);
const shared={};function ell(n,p,t,s,m,r){let key='ell'+m;if(shared[key]===undefined)shared[key]=A.mesh(key,ellipsoid(1,1,1,12,8),m);return A.node(n,p,t,shared[key],s,r)}
function shape(n,p,t,geo,m,r){return A.node(n,p,t,A.mesh(n,geo,m),undefined,r)}
function link(n,p,points,radii,m,rad=8){return shape(n,p,[0,0,0],tube(points,radii,rad),m)}
const bodyS=[[-1.53,.04,0,.22,.28],[-1.23,.04,0,.43,.47],[-.83,.10,0,.58,.67],[-.35,.08,0,.61,.71],[.18,.02,0,.56,.68],[.64,.015,0,.48,.59],[1.04,.02,0,.49,.55],[1.36,.00,0,.36,.42],[1.55,-.035,0,.28,.31]];
const torso=shape('continuous_torso',body,[0,0,0],sweep(bodyS,40,.035,4),skin);
const chest=shape('continuous_ventral_surface',body,[0,0,0],sweep([[-1.19,-.27,0,.12,.30],[-.75,-.37,0,.16,.47],[-.18,-.38,0,.20,.49],[.45,-.35,0,.17,.44],[1.05,-.28,0,.09,.34]],24,.015,4),belly);
for(let i=0;i<13;i++){let x=-1.08+i*.17;ell('ventral_scute_'+i,body,[x,-.40+.035*Math.abs(i-6),0],[.11,.067,.37-.013*Math.abs(i-6)],belly)}
const head=A.node('head_pivot',body,[-1.27,.04,0]);
shape('muscular_neck',head,[0,0,0],sweep([[-.64,.05,0,.31,.32],[-.34,.045,0,.38,.42],[0,0,0,.42,.46],[.22,-.015,0,.32,.34]],32,.035,4),skin);
shape('crocodilian_skull',head,[0,0,0],sweep([[-1.99,.015,0,.09,.20],[-1.83,.04,0,.14,.30],[-1.54,.055,0,.15,.34],[-1.19,.075,0,.16,.36],[-.90,.12,0,.23,.39],[-.64,.17,0,.34,.43],[-.38,.15,0,.38,.44],[-.16,.08,0,.29,.32]],32,.035,4),skin);
shape('upper_palate',head,[0,0,0],sweep([[-1.96,-.083,0,.025,.18],[-1.7,-.10,0,.055,.26],[-1.2,-.10,0,.055,.31],[-.74,-.10,0,.07,.34],[-.40,-.12,0,.065,.27]],24,0,3),mouth);
const jaw=A.node('jaw_hinge',head,[-.34,-.18,0]);
shape('sculpted_lower_jaw',jaw,[0,0,0],sweep([[-1.61,-.10,0,.065,.18],[-1.48,-.09,0,.11,.26],[-1.05,-.075,0,.13,.30],[-.62,-.06,0,.15,.31],[-.22,-.015,0,.17,.31],[.05,.01,0,.12,.23]],32,.025,4),skin);
shape('lower_oral_cavity',jaw,[0,0,0],sweep([[-1.58,-.025,0,.025,.15],[-1.21,.035,0,.04,.24],[-.72,.052,0,.045,.26],[-.21,.065,0,.055,.22]],24,0,3),mouth);
shape('tongue',jaw,[0,0,0],sweep([[-1.35,.047,0,.017,.09],[-1.02,.075,0,.045,.16],[-.62,.08,0,.045,.18],[-.28,.062,0,.04,.16]],18,0,3),mouth);
const toothM=[];for(let i=0;i<4;i++)toothM.push(A.mesh('curved_fang_'+i,tube([[0,0,0],[-.008,.06,0],[-.027,.13,0],[-.06,.19,0]],[.041,.035,.020,.003],9),ivory));
for(let side of [-1,1]){for(let i=0;i<11;i++){let x=-.61-i*.118,z=side*(.32-.009*i),h=.90+.44*Math.sin(i*1.74)**2;A.node('upper_tooth_'+side+'_'+i,head,[x,-.119,z],toothM[i%4],[1,h,1],quat(Math.PI));let lx=x+.34+.056;A.node('lower_tooth_'+side+'_'+i,jaw,[lx,.047,z-side*.095],toothM[i%4],[.84,.58+.18*Math.cos(i)**2,.84])}
 for(let i=0;i<2;i++){let x=-.47-i*.31,y=.31-i*.068,z=side*(.405-i*.035);ell('socket_'+side+'_'+i,head,[x,y,z],[.19,.135,.081],armor);ell('eye_'+side+'_'+i,head,[x-.018,y,z+side*.052],[.115,.075,.055],eye);ell('pupil_'+side+'_'+i,head,[x-.038,y,z+side*.10],[.022,.064,.013],dark);ell('brow_'+side+'_'+i,head,[x+.015,y+.096,z+side*.024],[.21,.07,.085],skin,quat(-.16))}
 ell('nostril_'+side,head,[-1.83,.145,side*.15],[.075,.025,.065],dark)
 for(let i=0;i<8;i++)ell('snout_scute_'+side+'_'+i,head,[-.87-i*.132,.16-.009*i,side*(.30-.007*i)],[.087,.037,.072],armor,quat(-.11))
}
const legs=[],L1=.44,L2=.44,hipY=.82,sole=.10;
const solve=(x,y,sign)=>{let down=hipY-y,d2=x*x+down*down,c=Math.max(-1,Math.min(1,(d2-L1*L1-L2*L2)/(2*L1*L2))),b=sign*Math.acos(c),a=Math.atan2(x,down)-Math.atan2(L2*Math.sin(b),L1+L2*Math.cos(b));return [a,b,-a-b]};
const legUpper=tube([[0,.03,0],[0,-.12,.06],[0,-.30,.12],[0,-.44,.18]],[.25,.295,.20,.115],16),legLower=tube([[0,0,0],[.018,-.13,0],[0,-.30,0],[0,-.44,0]],[.13,.16,.12,.087],16);
const footMesh=A.mesh('webbed reptile foot',sweep([[-.36,-.015,0,.044,.16],[-.23,-.008,0,.082,.22],[-.08,0,0,.10,.23],[.12,.014,0,.085,.15]],24,.015,3),skin),clawMesh=A.mesh('curved claw',tube([[0,0,0],[-.07,.005,0],[-.13,-.015,0],[-.17,-.045,0]],[.052,.045,.027,.003],8),ivory);
for(let front of [true,false])for(let side of [-1,1]){let label=(front?'front':'rear')+(side<0?'_L':'_R'),sign=front?1:-1,rest=solve(0,sole,sign),a=A.node(label+'_hip',body,[front?-.86:.88,-.12,side*.46],undefined,undefined,quat(rest[0]));ell(label+'_girdle',body,[front?-.89:.89,-.075,side*.53],[front?.45:.40,.36,.29],skin,quat(front?.12:-.14));
 // mirrored upper geometry keeps lateral swell on each side
 let upper=side===1?legUpper:tube([[0,.03,0],[0,-.12,-.06],[0,-.30,-.12],[0,-.44,-.18]],[.25,.295,.20,.115],16);
 shape(label+'_upper',a,[0,0,0],upper,skin);let b=A.node(label+'_knee',a,[0,-L1,side*.18],undefined,undefined,quat(rest[1]));ell(label+'_joint',b,[0,0,0],[.15,.15,.14],skin);shape(label+'_shin',b,[0,0,0],legLower,skin);let f=A.node(label+'_ankle',b,[0,-L2,0],undefined,undefined,quat(rest[2]));A.node(label+'_foot',f,[0,0,0],footMesh);
 for(let i=0;i<4;i++){let z=(i-1.5)*.109,x=-.28-.035*(1-Math.abs(i-1.5)/1.5);ell(label+'_toe'+i,f,[x,-.035,z],[.15,.055,.058],skin,quat((i-1.5)*.025,[0,1,0]));A.node(label+'_claw'+i,f,[x-.10,-.035,z],clawMesh);ell(label+'_scute'+i,b,[.08,-.07-i*.085,side*.11],[.067,.05,.045],armor)}
 legs.push({a,b,f,side,front,sign,rest})}
// Tail uses a local skin only; full creature skeletal rig is intentionally deferred.
const tails=[],tailX=[1.12,1.52,1.92,2.32,2.72,3.12,3.52,3.92],tailY=[.91,.89,.88,.89,.92,.97,1.04,1.12];let p=null;for(let i=0;i<8;i++){let t=i===0?[tailX[i],tailY[i],0]:[tailX[i]-tailX[i-1],tailY[i]-tailY[i-1],0];let id=A.node('tail_'+i,p,t);tails.push(id);if(i===0)g.scenes[0].nodes.push(id);p=id}
const tailSec=[[1.04,.91,0,.40,.39],[1.52,.89,0,.35,.34],[1.92,.88,0,.30,.29],[2.32,.89,0,.26,.25],[2.72,.92,0,.21,.20],[3.12,.97,0,.17,.16],[3.52,1.04,0,.125,.12],[3.92,1.12,0,.082,.078],[4.13,1.17,0,.045,.045]];
const tg=sweep(tailSec,28,.025,4),joints=[],weights=[];for(let i=0;i<tg.p.length;i+=3){let x=tg.p[i],k=Math.max(0,Math.min(7,Math.floor((x-tailX[0])/.4))),b=Math.min(7,k+1),t=b===k?0:Math.max(0,Math.min(1,(x-tailX[k])/.4));joints.push(1-t>1e-8?k:0,t>1e-8?b:0,0,0);weights.push(1-t,t,0,0)}
const inv=[];for(let i=0;i<8;i++)inv.push(1,0,0,0,0,1,0,0,0,0,1,0,-tailX[i],-tailY[i],0,1);
let tn=A.node('continuous_skinned_tail',null,[0,0,0],A.mesh('continuous_skinned_tail',tg,skin,{j:joints,w:weights}));g.scenes[0].nodes.push(tn);g.nodes[tn].skin=g.skins.push({name:'Tail deformation only',joints:tails,skeleton:tails[0],inverseBindMatrices:A.acc(inv,'MAT4')})-1;
for(let i=0;i<8;i++){let rad=tailSec[i+1][3];for(let side of [-1,1])ell('tail_scute_'+i+'_'+side,tails[i],[.10,rad*.71,side*rad*.58],[.14,rad*.29,rad*.27],armor);shape('tail_spike_'+i,tails[i],[.08,rad*.90,0],blade([[0,0,0],[.04,.14,0],[.17,.25-i*.015,0]],[rad*.38,rad*.26,.006],[rad*.24,rad*.13,.004]),gold)}
for(let side of [-1,1]){let fork=A.node('fork_'+side,p,[.13,.03,side*.055],undefined,undefined,quat(-side*.38,[0,1,0]));shape('fork_blade_'+side,fork,[0,0,0],blade([[0,0,0],[.27,.10,0],[.23,.24,0],[.51,.18,0],[.47,.36,0],[.78,.45,0]],[.09,.10,.06,.083,.055,.006],[.065,.058,.045,.04,.03,.004]),gold)}
// Irregular armor and branching electrical lines follow the actual continuous surface.
function surface(sections,x,theta,offset=.018){let k=Math.max(0,Math.min(sections.length-2,sections.findIndex((s,i)=>i<sections.length-1&&x>=s[0]&&x<=sections[i+1][0])));if(x>sections.at(-1)[0])k=sections.length-2;let a=sections[k],b=sections[k+1],t=Math.max(0,Math.min(1,(x-a[0])/(b[0]-a[0])));let [_,y,z,ry,rz]=a.map((v,i)=>v+(b[i]-v)*t);return [x,y+(ry+offset)*Math.cos(theta),z+(rz+offset)*Math.sin(theta)]}
for(let i=0;i<11;i++){let x=-1.20+i*.246,crest=.23+.17*Math.sin(Math.PI*i/10)+.075*Math.sin(i*2.17),h=surface(bodyS,x,0,-.018)[1];shape('dorsal_spike_'+i,body,[x,h,0],blade([[0,0,0],[.015,crest*.38,0],[.075,crest*.74,0],[.17,crest+.12,0]],[.083,.069,.035,.004],[.10,.066,.033,.003]),gold);
 for(let side of [-1,1])for(let k=0;k<3;k++){let a=side*(.36+k*.48),pt=surface(bodyS,x+(k%2)*.065,a,-.018);ell('osteoderm_'+i+'_'+side+'_'+k,body,pt,[.115,.072,.105],armor,quat(side*(Math.abs(a)-.35),[1,0,0]))}}
for(let side of [-1,1])for(let i=0;i<6;i++){let x=-1.14+i*.43;let pairs=[[x-.08,.51],[x+.04,.82],[x-.03,1.08],[x+.11,1.36],[x+.04,1.67],[x+.13,1.96]],points=pairs.map(([u,a])=>surface(bodyS,u,side*a,.026));link('gold_vein_'+i+'_'+side,body,points,[.012,.016,.017,.013,.013,.005],gold,7);link('gold_branch_'+i+'_'+side,body,[points[2],surface(bodyS,x-.15,side*1.28,.027),surface(bodyS,x-.21,side*1.53,.027)],[.013,.010,.005],gold,7);if(i<5)link('gold_cross_'+i+'_'+side,body,[points[3],surface(bodyS,x+.24,side*1.26,.026),surface(bodyS,x+.34,side*1.48,.026)],[.010,.008,.005],gold,7)}
const R=(id,fn,axis)=>[id,'rotation',t=>quat(fn(t),axis)],S=(id,fn)=>[id,'scale',fn],wave=(t,phase=0)=>Math.sin(TAU*t+phase),tail=(amp)=>tails.map((id,i)=>R(id,t=>amp*wave(t,i*.48),[0,1,0]));
A.clip('Idle',3,[S(torso,t=>[1,1+.025*wave(t),1+.022*wave(t)]),S(chest,t=>[1,1+.018*wave(t),1+.016*wave(t)]),R(head,t=>.022*wave(t)),...tail(.045)]);
function gait(name,d,stride,lift){const channels=[...tail(name==='Run'?.17:.10),R(head,t=>.025*wave(t))];for(let l of legs){let phase=(l.front===(l.side>0))?0:.5;const f=t=>{let u=(t+phase)%1,x,y;if(u<.60){x=-stride/2+stride*u/.60;y=sole}else{let v=(u-.60)/.40;x=stride/2-stride*v;y=sole+lift*Math.sin(Math.PI*v)**2}return solve(x,y,l.sign)};channels.push(R(l.a,t=>f(t)[0]),R(l.b,t=>f(t)[1]),R(l.f,t=>f(t)[2]))}A.clip(name,d,channels,48)}
gait('Walk',1.6,.42,.13);gait('Run',.8,.69,.23);
const key=(values,t)=>{let x=t*(values.length-1),i=Math.min(values.length-2,Math.floor(x)),f=x-i;return values[i]*(1-f)+values[i+1]*f};
const attack=(name,d,j,h,a)=>A.clip(name,d,[R(jaw,t=>key(j,t)),R(head,t=>key(h,t)),...tail(a)]);
attack('Thunderbite',1.5,[0,.27,.65,.025,0],[0,-.09,.1,.13,0],.14);attack('Roar',2.2,[0,.30,.68,.34,0],[0,-.12,-.20,-.09,0],.06);attack('Charge',2.4,[0,.10,.32,.20,0],[0,-.08,-.15,-.08,0],.12);
const bodyYaw=t=>key([0,-.06,.09,-.025,0],t);A.clip('Tail_whip',1.3,[...tails.map((id,i)=>R(id,t=>key([0,-.16,.26+i*.025,-.10,0],t)+(i===0?bodyYaw(t):0),[0,1,0])),[tails[0],'translation',t=>[tailX[0]*Math.cos(bodyYaw(t)),tailY[0],-tailX[0]*Math.sin(bodyYaw(t))]],R(body,bodyYaw,[0,1,0])]);
// Preserve historical clip order.
g.animations.sort((a,b)=>['Idle','Walk','Run','Thunderbite','Roar','Tail_whip','Charge'].indexOf(a.name)-['Idle','Walk','Run','Thunderbite','Roar','Tail_whip','Charge'].indexOf(b.name));
A.save(process.argv[2]||'voltjaw-v0.0.2.glb');console.log(JSON.stringify({nodes:g.nodes.length,meshes:g.meshes.length,clips:g.animations.map(a=>a.name)}));
