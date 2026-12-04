"""Reviewed native Blender surface sculpt for the Step 1 anatomical foundation.
No reconstruction models, external assets, textures, or material changes.
"""
import bpy
import numpy as np
import math
import sys
import json
import hashlib
from pathlib import Path
from mathutils import Vector

OUT=Path(sys.argv[sys.argv.index("--")+1]).resolve()
OUT.mkdir(parents=True,exist_ok=False)
scene=bpy.context.scene
skin=bpy.data.objects["Hellephant_ContinuousSkin"]
assert len(skin.data.vertices)==124544 and len(skin.data.polygons)==124542
assert len([o for o in scene.objects if o.type=="MESH"])==5
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in scene.objects)
# The pinned Step 1 generator has already established a continuous closed skin.
# Subdivision creates a single denser surface; do not union rock objects or change anatomy.
bpy.ops.object.select_all(action="DESELECT")
skin.select_set(True)
bpy.context.view_layer.objects.active=skin
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
sub=skin.modifiers.new("Sculpt sampling grid","SUBSURF")
sub.subdivision_type="CATMULL_CLARK"
sub.levels=2
bpy.ops.object.modifier_apply(modifier=sub.name)
me=skin.data
N=len(me.vertices)
def coords():
    a=np.empty(N*3,dtype=np.float32);me.vertices.foreach_get("co",a)
    return a.reshape(-1,3)
p=coords()
norm=np.empty(N*3,dtype=np.float32);me.vertices.foreach_get("normal",norm);norm=norm.reshape(-1,3)
assert np.isfinite(p).all() and np.isfinite(norm).all()
def topology_digest():
    a=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get("vertex_index",a)
    b=np.empty(len(me.polygons),dtype=np.int32);me.polygons.foreach_get("loop_total",b)
    h=hashlib.sha256(a.tobytes());h.update(b.tobytes());return h.hexdigest()
before=topology_digest()
# Unscaled design coordinates: X forward, Y left, Z up.
x=p[:,0]/.95;y=p[:,1]/.85;z=p[:,2]/1.14
ay=np.abs(y)
def smooth(a,b,t):
    q=np.clip((t-a)/(b-a),0,1)
    return q*q*(3-2*q)
def bump(v,c,w):
    return np.exp(-((v-c)/w)**2)
def maxof(*args):
    return np.maximum.reduce(args)
def noise(a,b,c):
    # Continuous deterministic multi-axis warp, not a random per-vertex texture.
    return (.49*np.sin(a*3.7+b*2.9+c*4.1)+.30*np.sin(a*7.1-b*5.3+c*2.5)+.21*np.sin(a*11.3+b*8.7-c*6.1))
def groove(phase, power=5):
    return ((1+np.cos(phase))*.5)**power
tau=2*math.pi
n=noise(x,y,z)
# Regional controls preserve delicate ear rims, orbital contours, trunk curl and tail.
ear=smooth(.82,1.18,ay)*smooth(1.8,2.15,z)*smooth(.42,.8,x)*(1-smooth(1.5,1.85,x))
trunk=smooth(2.23,2.55,x)*(1-smooth(.30,.53,ay))
tail=(1-smooth(-2.32,-2.09,x))*(1-smooth(.15,.28,ay))
face=smooth(1.55,2.12,x)*smooth(2.15,2.65,z)
eye_guard=bump(x,2.10,.25)*bump(ay,.566,.21)*bump(z,2.91,.22)
ground=smooth(.06,.22,z)
protection=ground*(1-.9*tail)*(1-.85*eye_guard)
# Wide shoulder and hip relief, broken dorsal patches and ankle/knee patches.
shoulder=bump(x,.68,.64)*bump(z,2.30,.76)*smooth(.45,.78,ay)
hip=bump(x,-1.48,.58)*bump(z,2.27,.78)*smooth(.42,.72,ay)
back=bump(x,-.48,1.45)*smooth(2.62,3.16,z)
shin=(bump(x,.82,.39)+bump(x,-1.46,.39))*bump(z,.67,.40)*smooth(.36,.55,ay)
crown=bump(x,1.68,.49)*smooth(3.02,3.33,z)*(1-smooth(.28,.64,ay))
raw=maxof(shoulder,hip,back,.91*shin,.72*crown)
patch=smooth(.24,.60,raw+.18*n)*(1-.94*ear)*(1-.98*trunk)*(1-.92*tail)*(1-.97*eye_guard)*ground
# Regionally directed skin wrinkles. Rounded ridges with narrow depressions;
# broad folds at neck, upper limbs, knees, ankles, trunk and ears.
# Vary orientation, spacing and amplitude by anatomy and local patch, not global stripes.
warp=1.9*np.sin(5.1*x+4.3*y)+1.1*np.sin(9.0*y-3.2*z)+.65*np.sin(12*x+8*z)
body_phase=tau*(z/.14 + .85*x + .29*np.sin(5*x+2*z)+.23*np.sin(7*y)) + warp
leg_phase=tau*(z/.105 + .18*np.sin(7*x)+.12*np.sin(9*y))+ .55*warp
broken=smooth(-.65,.45,noise(2.2*x,2.2*y,2.2*z))
body_weight=.23+.77*broken
leg_weight=.35+.65*smooth(-.6,.5,noise(1.7*x,1.7*y,1.7*z))
leg=(1-smooth(1.50,2.05,z))*smooth(.31,.53,ay)*(1-trunk)*(1-tail)
wr_body=.0045*body_weight*(.26*np.sin(body_phase)-.74*groove(body_phase+1.5,7))
wr_leg=.008*leg_weight*(.31*np.sin(leg_phase)-.75*groove(leg_phase+1.5,6))
# Rings follow the trunk's curved centerline, including its tip.
path=np.array([[2.31,2.70],[2.55,2.39],[2.66,2.03],[2.72,1.65],[2.75,1.26],[2.78,.88],[2.86,.60],[3.05,.49],[3.23,.59],[3.29,.79],[3.22,.91]],dtype=np.float32)
dist=np.full(N,np.inf,dtype=np.float32);arc=np.zeros(N,dtype=np.float32);cum=0.0
for a,b in zip(path[:-1],path[1:]):
    d=b-a;length=float(np.linalg.norm(d))
    t=np.clip(((x-a[0])*d[0]+(z-a[1])*d[1])/(length*length),0,1)
    dd=(x-a[0]-t*d[0])**2+(z-a[1]-t*d[1])**2
    take=dd<dist;arc[take]=cum+t[take]*length;dist[take]=dd[take];cum+=length
trphase=tau*(arc/.092+.17*np.sin(11*y)+.15*n+.10*np.sin(12*arc))
wr_trunk=.007*(.40*np.sin(trphase)-.68*groove(trphase+1.2,5))
earphase=tau*(np.arctan2(z-2.80,np.maximum(ay-.38,.08))/.43+.12*n)
wr_ear=.003*(.35*np.sin(earphase)-.55*groove(earphase+1.4,6))
wr=wr_body*(1-leg)+wr_leg*leg
wr=wr*(1-trunk)+wr_trunk*trunk
wr=wr*(1-ear)+wr_ear*ear
# Cross-hatched shallow creases plus anatomically placed larger folds.
cross=.0028*(.4*np.sin(tau*(x/.088+y/.14+z/.18)+2.8*n)-.60*groove(tau*(x/.12-y/.13)+2*n,6))
fold_weight=maxof(.8*bump(z,.35,.20)*leg,.8*bump(z,1.24,.35)*leg,
                 bump(x,1.14,.40)*bump(z,2.20,.62),.7*ear)
fold_phase=tau*(z/.23+.22*np.sin(4.3*x)+.12*np.sin(5*y))
folds=.012*fold_weight*(.45*np.sin(fold_phase)-.60*groove(fold_phase+1.5))
# Voronoi-like fractured rock: distance to the nearest cell boundary.
# Chunked 27-neighbor search in smoothly warped 3D space. Shared boundaries are
# actual recessed geometry, not painted lines; no disconnected plates.
def fracture(q,scale,seed):
    q=q/scale
    count=len(q)
    d1=np.full(count,np.inf,np.float32);d2=d1.copy()
    v1=np.zeros((count,3),np.float32);v2=v1.copy()
    cell=np.floor(q).astype(np.int32)
    for i in (-1,0,1):
      for j in (-1,0,1):
       for k in (-1,0,1):
        c=cell+np.array([i,j,k],np.int32)
        h=(c[:,0].astype(np.int64)*73856093 ^ c[:,1].astype(np.int64)*19349663 ^ c[:,2].astype(np.int64)*83492791 ^ seed)&0xffffffff
        def unit(a):
            a=(a^(a>>16))*0x45d9f3b & 0xffffffff
            a=(a^(a>>16))*0x45d9f3b & 0xffffffff
            return ((a^(a>>16))&0xffff).astype(np.float32)/65535
        jitter=np.stack([unit(h),unit(h^0x5bd1e995),unit(h^0x27d4eb2d)],axis=1)
        vec=c.astype(np.float32)+.22+.56*jitter-q
        d=np.sum(vec*vec,axis=1)
        first=d<d1
        second=(~first)&(d<d2)
        v2[first]=v1[first];d2[first]=d1[first]
        v2[second]=vec[second];d2[second]=d[second]
        v1[first]=vec[first];d1[first]=d[first]
    return np.maximum(0,(d2-d1)/(2*np.maximum(np.linalg.norm(v2-v1,axis=1),.05)))*scale, v1
boundary=np.empty(N,np.float32);fine=np.empty(N,np.float32);facet=np.empty(N,np.float32)
for start in range(0,N,60000):
    end=min(N,start+60000)
    u=np.stack([x[start:end],y[start:end],z[start:end]],axis=1).astype(np.float32)
    u[:,0]+=.075*noise(u[:,0],u[:,1],u[:,2]);u[:,1]+=.057*np.sin(5*u[:,2]+3*u[:,0]);u[:,2]+=.047*np.sin(5*u[:,0]-4*u[:,1])
    b,vec=fracture(u,.38,481)
    f,_=fracture(u,.61,719)
    boundary[start:end]=b;fine[start:end]=f
    facet[start:end]=np.clip(.5+.38*vec[:,0]-.22*vec[:,2],.15,.90)
# Basalt rises gradually at patch margins; broad broken slab faces, angled relief.
# A continuous chamfered shoulder gives a genuinely recessed fissure.
slab=smooth(.018,.078,boundary)
rock=patch*(.018+.060*facet)*slab
rock+=patch*.012*(np.sin(31*x+19*y+24*z)+.44*np.sin(57*x-37*y+13*z))*slab
main_crack=np.exp(-(boundary/.018)**2)
secondary_crack=np.exp(-(fine/.016)**2)
# Strongest fissures at plates and limbs; light branches through exposed skin.
crack_strength=(.22+.78*maxof(patch,.56*leg,.35*trunk))*(1-.73*ear)*(1-.65*face)*(1-.92*eye_guard)*protection
fissure=np.maximum(main_crack*patch,secondary_crack*(1-.68*patch))
# Recess below base surface, not just gaps between raised plate tops.
depth=.016*main_crack*patch+.008*secondary_crack*crack_strength
delta=protection*(wr*(1-.83*patch)+cross*(1-.82*patch)+folds*(1-.70*patch)+rock-depth)
# Thin anatomy needs conservative displacement to avoid folding through itself.
cap=.070*(1-.87*ear)*(1-.85*tail)*(1-.58*trunk)*(1-.92*eye_guard)
delta=np.clip(delta,-np.minimum(cap*.65,.035),cap).astype(np.float32)
new=p+norm*delta[:,None]
# Preserve contact and the unmodified baseline floor.
plant=p[:,2]<.045
new[plant]=p[plant]
new[:,2]=np.maximum(0,new[:,2])
assert np.isfinite(new).all()
me.vertices.foreach_set("co",new.reshape(-1));me.update()
assert topology_digest()==before
# Attributes are future material masks; no emission or colored lava in this step.
for name,values in [("bart_rock_mask",patch),("bart_fissure_mask",np.clip(fissure*crack_strength,0,1)),
                    ("bart_wrinkle_relief",wr),("bart_sculpt_offset_m",delta)]:
    a=me.attributes.new(name,"FLOAT","POINT");a.data.foreach_set("value",values.astype(np.float32))
for f in me.polygons:f.use_smooth=True
# Confirm no texture/material/rig changes and no separate rock meshes.
objects=[o for o in scene.objects if o.type=="MESH"]
assert len(objects)==5 and skin.data.materials[0].name=="Neutral clay"
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in scene.objects)
report={"blender":bpy.app.version_string,"step1_source":"3b6d50d2108be5a49e5ae4b97a75a5ea3076d96a",
 "vertices":N,"faces":len(me.polygons),"topology_unchanged_by_displacement":True,"topology_sha256":before,
 "rock_mask_fraction_above_half":float(np.mean(patch>.5)),"fissure_fraction_above_0_5":float(np.mean(fissure*crack_strength>.5)),
 "min_offset_m":float(delta.min()),"max_offset_m":float(delta.max()),"rms_offset_m":float(np.sqrt(np.mean(delta**2))),
 "plantar_vertices_preserved":int(plant.sum()),"finite":True,"mesh_names":[o.name for o in objects],
 "geometry_only":True,"material_masks":["bart_rock_mask","bart_fissure_mask","bart_wrinkle_relief","bart_sculpt_offset_m"]}
assert .08<report["rock_mask_fraction_above_half"]<.55,report
assert .001<report["fissure_fraction_above_0_5"]<.25,report
assert report["min_offset_m"]<-.008 and report["max_offset_m"]>.025,report
# Geometry-only clay export, no changes to Step 1 files.
bpy.ops.object.select_all(action="DESELECT")
for o in objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/"hellephant-sculpt.glb"),export_format="GLB",use_selection=True,export_animations=False)
scene.cycles.samples=24
scene.render.resolution_x=1024;scene.render.resolution_y=1024
cam=scene.camera
def aim(target):
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
target=(.50,0,1.95)
views={"hero":((10,-7,3.3),target,6.3),"front":((12,0,1.95),target,6.3),
 "left":((.50,12,1.95),target,6.3),"rear":((-12,0,1.95),target,6.3),
 "right":((.50,-12,1.95),target,6.3),
 "detail-shoulder":((4,-8,4.2),(.55,-.55,2.72),2.7),
 "detail-head":((8,-4,4.4),(1.96,0,2.85),2.7),
 "detail-leg":((4,-8,2.0),(.70,-.55,.83),2.0)}
report["cameras"]={}
for name,(loc,tgt,scale) in views.items():
    cam.location=loc;cam.data.ortho_scale=scale;aim(tgt)
    report["cameras"][name]={"location":list(loc),"target":list(tgt),"ortho_scale":scale,"resolution":[1024,1024]}
    scene.render.filepath=str(OUT/(name+".png"));bpy.ops.render.render(write_still=True)
cam.location=views["hero"][0];cam.data.ortho_scale=6.3;aim(target)
scene.render.filepath="//hero.png"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"hellephant-sculpt.blend"),compress=True)
(OUT/"sculpt-report.json").write_text(json.dumps(report,indent=2)+"\n")
