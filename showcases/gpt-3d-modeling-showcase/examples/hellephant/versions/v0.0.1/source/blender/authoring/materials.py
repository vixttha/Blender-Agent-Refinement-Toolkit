"""Hellephant Step 3: native Blender materials with portable packed PNG palette textures.
Reviewed asset-specific procedure; no third-party images, scripts or geometry changes.
"""
import bpy
import numpy as np
import hashlib, json, math, struct, sys, zlib
from pathlib import Path
from mathutils import Vector

OUT=Path(sys.argv[sys.argv.index("--")+1]).resolve()
OUT.mkdir(parents=True,exist_ok=False)
TEX=OUT/"textures";TEX.mkdir()
scene=bpy.context.scene
objects=sorted([o for o in scene.objects if o.type=="MESH"],key=lambda o:o.name)
assert [o.name for o in objects]==["Eye-1","Eye1","Hellephant_ContinuousSkin","Tusk-1","Tusk1"]
skin=bpy.data.objects["Hellephant_ContinuousSkin"]
assert len(skin.data.vertices)==1992674 and len(skin.data.polygons)==1992672
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in scene.objects)
def coordinates(o):
    a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",a)
    return a.reshape(-1,3)
def geometry_hash(o):
    m=o.data
    a=np.empty(len(m.loops),np.int32);m.loops.foreach_get("vertex_index",a)
    b=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get("loop_total",b)
    h=hashlib.sha256(coordinates(o).tobytes());h.update(a.tobytes());h.update(b.tobytes())
    h.update(np.asarray(o.matrix_world,dtype=np.float32).tobytes())
    return h.hexdigest()
original={o.name:geometry_hash(o) for o in objects}
def smooth(a,b,x):
    q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def mix(a,b,t):
    return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def png(path,rgb):
    # PNG sRGB RGB8, top row first. UV v=0 maps to bottom row in Blender.
    rgb=np.ascontiguousarray(np.clip(np.rint(rgb*255),0,255).astype(np.uint8))
    height,width,_=rgb.shape
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    raw=b"".join(b"\x00"+r.tobytes() for r in rgb)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,2,0,0,0))+chunk(b"sRGB",b"\x00")+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
# LUT axes: horizontal material/variation coordinate, vertical heat coordinate.
# Color and emission are ordinary glTF texture inputs, not unsupported shader nodes.
size=512
u,v=np.meshgrid(np.linspace(0,1,size,dtype=np.float32),np.linspace(1,0,size,dtype=np.float32))
palette={}
def make_palette(key,base,emission):
    files={}
    for kind,arr in [("basecolor",base),("emissive",emission)]:
        path=TEX/(key+"-"+kind+".png");png(path,arr)
        img=bpy.data.images.load(str(path),check_existing=False)
        img.name=key+"-"+kind;img.colorspace_settings.name="sRGB";img.pack()
        img.filepath="//textures/"+path.name
        files[kind]=img
    palette[key]=files
# Warm charcoal leather, broken slate/basalt, and heat at the recessed crack core.
# Use sRGB swatches; physically based dielectric (not metallic) materials.
rockmix=smooth(.38,.82,u)
skinbase=mix([.065,.043,.033],[.235,.151,.104],smooth(0,.76,u))
skinbase=mix(skinbase,[.205,.198,.184],rockmix*.85)
warm=smooth(.035,.43,v)
core=smooth(.55,.98,v)
skinbase=mix(skinbase,[.44,.061,.005],warm*.91)
skinbase=mix(skinbase,[1.0,.38,.025],core)
hot=mix([1.0,.065,.001],[1.0,.43,.022],core)
energy=smooth(.13,.98,v)
em=hot*energy[...,None]
make_palette("skin",skinbase,em)
# Stone tusks preserve their ivory-gray body; the final 20-25% becomes molten.
tuskbase=mix([.22,.18,.14],[.59,.51,.41],u)
tuskbase=mix(tuskbase,[.40,.067,.008],smooth(.04,.40,v)*.92)
tuskbase=mix(tuskbase,[1,.42,.035],smooth(.48,.98,v))
tuskem=mix([1,.09,.003],[1,.46,.025],smooth(.48,.98,v))*smooth(.18,.98,v)[...,None]
make_palette("tusk",tuskbase,tuskem)
# Natural dark eye with a small amber iris and dark central pupil.
iris=smooth(.13,.23,u)*(1-smooth(.46,.64,u))
eyebase=mix([.025,.019,.014],[.60,.29,.055],iris*(.72+.28*v))
eyeem=mix([.58,.12,.005],[1,.46,.025],v)*((iris*.32)[...,None])
make_palette("eye",eyebase,eyeem)
def material(key,name,roughness,strength):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value=roughness
    p.inputs["Metallic"].default_value=0
    p.inputs["Emission Strength"].default_value=strength
    for kind,socket in [("basecolor","Base Color"),("emissive","Emission Color")]:
        t=nodes.new("ShaderNodeTexImage");t.name=key+"-"+kind;t.label=t.name
        t.image=palette[key][kind];t.extension="EXTEND";t.interpolation="Linear"
        t.location=(-350,250 if kind=="basecolor" else -100)
        links.new(t.outputs["Color"],p.inputs[socket])
    return m
mats={"skin":material("skin","Hellephant | charcoal basalt and lava",.82,1.8),
      "tusk":material("tusk","Hellephant | stone tusks and molten tips",.68,1.55),
      "eye":material("eye","Hellephant | natural amber iris",.29,.8)}
def attr(name):
    a=skin.data.attributes[name];assert a.domain=="POINT"
    f=np.empty(len(skin.data.vertices),np.float32);a.data.foreach_get("value",f);return f
def uv_assign(o,a,b,key):
    assert len(a)==len(b)==len(o.data.vertices)
    assert np.isfinite(a).all() and np.isfinite(b).all()
    # One UV per vertex expanded over loops. Clamp at texel centers to avoid edge bleed.
    uv=np.stack([a,b],axis=1).astype(np.float32)
    uv=np.clip(uv,0,1)*(1-1/size)+.5/size
    m=o.data
    idx=np.empty(len(m.loops),np.int32);m.loops.foreach_get("vertex_index",idx)
    for old in list(m.uv_layers):m.uv_layers.remove(old)
    layer=m.uv_layers.new(name="Hellephant material lookup")
    layer.data.foreach_set("uv",np.ascontiguousarray(uv[idx]).reshape(-1))
    m.materials.clear();m.materials.append(mats[key]);m.update()
    return {"heat_min":float(b.min()),"heat_max":float(b.max()),"heat_over_0_5":float(np.mean(b>.5)),
            "material_coordinate_min":float(a.min()),"material_coordinate_max":float(a.max())}
# Use the exact sculpt attributes: no independently placed glowing lines.
p=coordinates(skin);x,y,z=p.T
rock=np.clip(attr("bart_rock_mask"),0,1)
fiss=np.clip(attr("bart_fissure_mask"),0,1)
# Smooth seeded lattice noise avoids the first candidate's diagonal repetitive tint.
def value_noise(p,frequency,seed):
    q=p*frequency; cell=np.floor(q).astype(np.int32)
    f=q-cell; f=f*f*(3-2*f)
    a=np.zeros(len(p),np.float32)
    for i in (0,1):
      for j in (0,1):
       for k in (0,1):
        c=cell+np.array([i,j,k],np.int32)
        h=(c[:,0].astype(np.int64)*73856093 ^ c[:,1].astype(np.int64)*19349663 ^ c[:,2].astype(np.int64)*83492791 ^ seed)&0xffffffff
        h=((h^(h>>16))*0x45d9f3b)&0xffffffff
        h=((h^(h>>16))*0x45d9f3b)&0xffffffff
        sample=((h^(h>>16))&0xffff).astype(np.float32)/32767.5-1
        a+=sample*(f[:,0] if i else 1-f[:,0])*(f[:,1] if j else 1-f[:,1])*(f[:,2] if k else 1-f[:,2])
    return a
broad=value_noise(p,4.2,817)
grain=.60*value_noise(p,35,119)+.40*value_noise(p,95,299)
tone=np.clip(.29+.40*rock+.24*broad+.23*grain,0,1)
# Narrow the intensely hot core and retain thinner red edges; limit oversized bright junctions.
heat=smooth(.11,.85,fiss)*smooth(.045,.20,z)
heat*=.75+.25*smooth(-.65,.65,broad)
# Add small irregular variations within the existing fissure mask only.
heat*=.88+.12*smooth(-.5,.5,grain)
stats={skin.name:uv_assign(skin,tone,heat,"skin")}
assert .005<stats[skin.name]["heat_over_0_5"]<.15
for o in objects:
    if o==skin:continue
    q=coordinates(o)
    if o.name.startswith("Tusk"):
        # Tusk mesh is in object-local design space; use transformed world Z to locate distal tips.
        world=np.asarray(o.matrix_world,dtype=np.float32)
        p=q@world[:3,:3].T+world[:3,3]
        x,y,z=p.T
        end=(z.max()-z)/max(float(z.max()-z.min()),1e-6)
        veins=(.5+.5*np.sin(42*x+35*y+34*z+1.6*np.sin(15*x-12*z)))**9
        heat=np.clip(smooth(.80,.99,end)+.18*veins*smooth(.48,.88,end),0,1)
        tone=np.clip(.54+.16*np.sin(33*z+9*y)+.12*np.sin(71*x-21*z),0,1)
        stats[o.name]=uv_assign(o,tone,heat,"tusk")
        assert stats[o.name]["heat_max"]>.8 and stats[o.name]["heat_over_0_5"]<.40
    else:
        # Iris centered on the outward-forward normal of each pre-existing eye.
        q=q-q.mean(axis=0);r=q/np.maximum(np.max(np.abs(q),axis=0),1e-6)
        r=r/np.maximum(np.linalg.norm(r,axis=1)[:,None],1e-6)
        side=-1 if o.name=="Eye-1" else 1
        aim=np.array([.55,side*.83,.05],np.float32);aim/=np.linalg.norm(aim)
        radial=np.arccos(np.clip(r@aim,-1,1))/.86
        a=np.clip(radial,0,1)
        b=np.clip(.58+.20*np.sin(19*np.arctan2(r[:,2],r[:,0])),0,1)
        stats[o.name]=uv_assign(o,a,b,"eye")
# Geometry and placement must stay byte-identical to the loaded sculpt.
assert original=={o.name:geometry_hash(o) for o in objects}
assert len([o for o in scene.objects if o.type=="MESH"])==5
# glTF-compatible texture references and emissive strength. No native-only bump or shader effects.
bpy.ops.object.select_all(action="DESELECT")
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=skin
bpy.ops.export_scene.gltf(filepath=str(OUT/"hellephant-materials.glb"),export_format="GLB",use_selection=True,
    export_animations=False,export_texcoords=True,export_normals=True,export_materials="EXPORT",export_image_format="AUTO")
# Same eight recorded views and existing studio lighting for an honest comparison.
scene.cycles.samples=24
scene.render.resolution_x=1024;scene.render.resolution_y=1024
cam=scene.camera
target=(.50,0,1.95)
views={"hero":((10,-7,3.3),target,6.3),"front":((12,0,1.95),target,6.3),
 "left":((.50,12,1.95),target,6.3),"rear":((-12,0,1.95),target,6.3),
 "right":((.50,-12,1.95),target,6.3),
 "detail-shoulder":((4,-8,4.2),(.55,-.55,2.72),2.7),
 "detail-head":((8,-4,4.4),(1.96,0,2.85),2.7),
 "detail-leg":((4,-8,2.0),(.70,-.55,.83),2.0)}
def position(loc,tgt,scale):
    cam.location=loc;cam.data.ortho_scale=scale
    cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat("-Z","Y").to_euler()
for name,(loc,tgt,scale) in views.items():
    position(loc,tgt,scale);scene.render.filepath=str(OUT/(name+".png"))
    bpy.ops.render.render(write_still=True)
position(*views["hero"]);scene.render.filepath="//hero.png"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"hellephant-materials.blend"),compress=True)
report={"blender":bpy.app.version_string,"step2_source":"6c53f8726b78ed18aae316aa2f491049b3a59f2b",
 "geometry_sha256":original,"material_stats":stats,"geometry_unchanged":True,
 "textures":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(TEX.glob("*.png"))},
 "materials":{k:{"name":m.name,"roughness":float(m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value),
 "emissive_strength":float(m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value)} for k,m in mats.items()},
 "texture_size":[size,size],"texture_method":"packed UV-indexed RGB palette maps, not a conventional surface atlas",
 "cameras":{k:{"location":list(v[0]),"target":list(v[1]),"ortho_scale":v[2]} for k,v in views.items()},
 "limitations":["No new geometry, normal-map bake, microdisplacement, decimation, rig or final viewer.",
 "Palette UV coordinates encode material variation and heat, not a nonoverlapping unwrap."]}
(OUT/"materials-report.json").write_text(json.dumps(report,indent=2)+"\n")
