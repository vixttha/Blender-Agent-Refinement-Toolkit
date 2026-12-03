"""Reviewed asset-only authoring; separate native effects timeline, never executed through BART."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector
src,dst=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
scene=bpy.context.scene
arm=next(o for o in scene.objects if o.type=="ARMATURE")
assert len(arm.data.bones)==82
fx=json.loads(Path("v5/effects.json").read_text())
manifest=json.loads(Path("v5/animations.json").read_text())
fx.update(profiles={c["id"]:c["energy"] for c in manifest["clips"]},frames={c["id"]:c["frames"] for c in manifest["clips"]},activation={c["id"]:c["effects"] for c in manifest["clips"]})
actions={a.name:a for a in bpy.data.actions}
assert set(fx["profiles"])<=set(actions)
ad=arm.animation_data
ad.action=None
for a in actions.values():a.use_fake_user=True
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
track=ad.nla_tracks.new();track.name="Voltjaw 33-clip effects showcase"
schedule=[];start=1
for name,frames in fx["frames"].items():
    a=actions[name];s=track.strips.new(name,start,a)
    if hasattr(s,"action_slot") and not s.action_slot and len(a.slots):s.action_slot=a.slots[0]
    s.extrapolation="NOTHING";s.blend_type="REPLACE";s.frame_end=start+frames
    schedule.append({"clip":name,"start":start,"end":start+frames})
    scene.timeline_markers.new(name,frame=start);start+=frames+2
scene.frame_start=1;scene.frame_end=schedule[-1]["end"];scene.render.fps=24
collection=bpy.data.collections.new("VOLTJAW | Bioelectric effects");scene.collection.children.link(collection)
def link(o):collection.objects.link(o);return o
arc_mat=bpy.data.materials.new("Electrical arc core");arc_mat.use_nodes=True
nt=arc_mat.node_tree;nt.nodes.clear();e=nt.nodes.new("ShaderNodeEmission");e.inputs[0].default_value=(1,.52,.045,1);e.inputs[1].default_value=5;out=nt.nodes.new("ShaderNodeOutputMaterial");nt.links.new(e.outputs[0],out.inputs[0])
arcs=[]
for i,s in enumerate(fx["arcs"]):
    a=bpy.data.objects.get(s["a"]);b=bpy.data.objects.get(s["b"]);assert a and b,s
    c=bpy.data.curves.new("VJ_arc_%02d"%i,"CURVE");c.dimensions="3D";c.resolution_u=1;c.bevel_resolution=0;c.bevel_depth=.008
    sp=c.splines.new("POLY");sp.points.add(fx["segments"]);branch=c.splines.new("POLY");branch.points.add(fx["branchSegments"]);c.materials.append(arc_mat);o=link(bpy.data.objects.new(c.name,c));arcs.append((s,a,b,c,sp,branch))
light=bpy.data.lights.new("Voltjaw local discharge","POINT");light.color=(1,.47,.07);light.energy=0;light.shadow_soft_size=.3;lo=link(bpy.data.objects.new(light.name,light))
energy_nodes=[]
for mat in bpy.data.materials:
    if mat.use_nodes and ("Bioelectric" in mat.name or "Amber iris" in mat.name):
        for node in mat.node_tree.nodes:
            if node.type=="BSDF_PRINCIPLED":energy_nodes.append(node.inputs["Emission Strength"])
assert len(energy_nodes)>=3,len(energy_nodes)
def center(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return sum((ev.matrix_world@Vector(p) for p in ev.bound_box),Vector())/8
def gltf(v):return Vector((v.x,v.z,-v.y))
def native(v):return Vector((v.x,-v.z,v.y))
def energy(name,t):
    x=max(0,min(1,t))*4;i=min(3,int(x));p=fx["profiles"][name];return p[i]+(p[i+1]-p[i])*(x-i)
witness=[]
for entry in schedule:
    name,begin,end=entry["clip"],entry["start"],entry["end"]
    for frame in range(begin,end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        t=(frame-begin)/(end-begin);v=energy(name,t)
        for socket in energy_nodes:
            socket.default_value=3*v if name=="Death" else .18+2.6*v;socket.keyframe_insert(data_path="default_value",frame=frame)
        target=bpy.data.objects.get("fork_blade_1" if "tail" in fx["activation"][name] and "jaw" not in fx["activation"][name] else "upper_tooth_1_5")
        lo.location=center(target);lo.keyframe_insert(data_path="location",frame=frame)
        light.energy=40*v;light.keyframe_insert(data_path="energy",frame=frame)
        active=0;err=0
        centers={}
        def cached(o):
            if o.name not in centers:centers[o.name]=center(o)
            return centers[o.name]
        for i,(s,a,b,c,sp,branch) in enumerate(arcs):
            kind=s["kind"];vis=v>=s["threshold"] and (kind in fx['activation'][name])
            c.bevel_depth=.008+v*.004 if vis else 0;c.keyframe_insert(data_path="bevel_depth",frame=frame)
            if not vis:continue
            startp,endp=gltf(cached(a)),gltf(cached(b));d=endp-startp;length=d.length;dir=d.normalized()
            ref=Vector((0,0,1)) if abs(dir.y)>.9 else Vector((0,1,0))
            u=ref.cross(dir).normalized();w=dir.cross(u).normalized()
            for k,p in enumerate(sp.points):
                q=k/fx["segments"];amp=math.sin(math.pi*q)*length*.16
                # Non-flashing default: static phase, moving rig-relative endpoints.
                point=native(startp+d*q+u*(amp*math.sin(k*2.3+i*1.7))+w*(amp*math.cos(k*1.9+i*.8)))
                p.co=(*point,1);p.keyframe_insert(data_path="co",frame=frame)
            mid=gltf(Vector(sp.points[fx["segments"]//2].co[:3]));sign=1 if i%2==0 else -1
            for j,p in enumerate(branch.points):
                q=j/fx["branchSegments"]
                point=native(mid+u*(length*fx["branchLength"]*q*sign)+dir*(length*.13*q)+w*(length*.09*math.sin(math.pi*q)*math.cos(j*2.1)))
                p.co=(*point,1);p.radius=.55;p.keyframe_insert(data_path="co",frame=frame)
            if vis:
                active+=1;err=max(err,(Vector(sp.points[0].co[:3])-cached(a)).length,(Vector(sp.points[-1].co[:3])-cached(b)).length)
        if frame in (begin,(begin+end)//2,end):witness.append({"clip":name,"frame":frame,"energy":v,"activeArcs":active,"anchorError":err})
    # Zero effects in the inter-clip gap to avoid stale arcs.
    if entry!=schedule[-1]:
        for _,_,_,c,_,_ in arcs:
            c.bevel_depth=0;c.keyframe_insert(data_path="bevel_depth",frame=end+1)
assert max(w["anchorError"] for w in witness)<.0001
# Native authored effect timeline has the original rig and action library.
scene["Voltjaw effects"]="Use timeline markers for the seven synchronized clips; separate static PBR GLB is the portable fallback."
scene.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dst).resolve()))
Path("output/native-effects-audit.json").write_text(json.dumps({"schedule":schedule,"witnesses":witness,"arcs":len(arcs),"emissionSockets":len(energy_nodes),"bones":len(arm.data.bones)},indent=2))
print("NATIVE_FX",json.dumps({"arcs":len(arcs),"schedule":schedule,"peak":max(w["activeArcs"] for w in witness),"maxAnchorError":max(w["anchorError"] for w in witness)}))
