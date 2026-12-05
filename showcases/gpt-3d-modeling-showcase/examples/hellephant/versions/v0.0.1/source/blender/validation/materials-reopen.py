"""Independent Step 3 verification: native geometry identity, packed textures, glTF bytes and render roundtrip."""
import bpy,numpy as np,sys,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1])
baseline=Path(sys.argv[sys.argv.index("--")+2])
r=json.loads((out/"materials-report.json").read_text())
def meshes():return sorted([o for o in bpy.context.scene.objects if o.type=="MESH"],key=lambda o:o.name)
def digest(o):
    m=o.data
    p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get("co",p)
    idx=np.empty(len(m.loops),np.int32);m.loops.foreach_get("vertex_index",idx)
    count=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get("loop_total",count)
    assert np.isfinite(p).all()
    h=hashlib.sha256(p.reshape(-1,3).tobytes());h.update(idx.tobytes());h.update(count.tobytes())
    h.update(np.asarray(o.matrix_world,dtype=np.float32).tobytes());return h.hexdigest()
native={o.name:digest(o) for o in meshes()}
assert native==r["geometry_sha256"]
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in bpy.context.scene.objects)
for o in meshes():
    assert len(o.data.materials)==1 and len(o.data.uv_layers)==1
    p=o.data.materials[0].node_tree.nodes.get("Principled BSDF")
    for socket in ("Base Color","Emission Color"):
        node=p.inputs[socket].links[0].from_node;assert node.type=="TEX_IMAGE" and node.image.packed_file
    assert float(p.inputs["Emission Strength"].default_value)>0
for name,h in r["textures"].items():
    data=(out/"textures"/name).read_bytes();assert hashlib.sha256(data).hexdigest()==h
    img=bpy.data.images.get(name[:-4]);assert img and img.packed_file
    assert hashlib.sha256(bytes(img.packed_file.data)).hexdigest()==h
# Read the independent baseline native file, not only the authoring report.
bpy.ops.wm.open_mainfile(filepath=str(baseline),use_scripts=False)
assert {o.name:digest(o) for o in meshes()}==native
bpy.ops.wm.open_mainfile(filepath=str(out/"hellephant-materials.blend"),use_scripts=False)
# Independent GLB parser: geometry indices and embedded textures, UVs, PBR and emission.
p=out/"hellephant-materials.glb"
with p.open("rb") as f:
    magic,version,total=struct.unpack("<4sII",f.read(12));assert (magic,version,total)==(b"glTF",2,p.stat().st_size)
    length,kind=struct.unpack("<I4s",f.read(8));assert kind==b"JSON"
    d=json.loads(f.read(length));length,kind=struct.unpack("<I4s",f.read(8));assert kind==b"BIN\x00"
    blob=f.read(length);assert len(blob)==length and not f.read(1)
assert not d.get("animations") and not d.get("skins") and len(d["meshes"])==5
assert len(d["materials"])==3
def view(i):
    a=d["bufferViews"][i];start=a.get("byteOffset",0);end=start+a["byteLength"];assert 0<=start<end<=len(blob)
    return blob[start:end]
def accessor(i):
    a=d["accessors"][i];v=d["bufferViews"][a["bufferView"]]
    dtype=np.dtype({5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]])
    width={"SCALAR":1,"VEC2":2,"VEC3":3}[a["type"]];off=v.get("byteOffset",0)+a.get("byteOffset",0)
    stride=v.get("byteStride",width*dtype.itemsize)
    assert off+(a["count"]-1)*stride+width*dtype.itemsize<=v.get("byteOffset",0)+v["byteLength"]<=len(blob)
    return np.ndarray((a["count"],width),dtype=dtype,buffer=blob,offset=off,strides=(stride,dtype.itemsize))
embedded=[]
for img in d["images"]:
    assert "uri" not in img and img["mimeType"]=="image/png"
    data=view(img["bufferView"]);assert data[:8]==b"\x89PNG\r\n\x1a\n"
    embedded.append(hashlib.sha256(data).hexdigest())
assert len(embedded)==6 and set(embedded)==set(r["textures"].values()),{"embedded":embedded,"expected":r["textures"]}
materials=[]
for m in d["materials"]:
    base=m["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    em=m["emissiveTexture"]["index"]
    assert d["textures"][base]["source"]!=d["textures"][em]["source"]
    assert max(m.get("emissiveFactor",[0,0,0]))>0
    strength=m.get("extensions",{}).get("KHR_materials_emissive_strength",{}).get("emissiveStrength",1)
    materials.append({"name":m["name"],"emissive_strength":strength,
        "base_texture_sha256":embedded[d["textures"][base]["source"]],
        "emissive_texture_sha256":embedded[d["textures"][em]["source"]]})
assert max(m["emissive_strength"] for m in materials)>1
triangles=0
for mesh in d["meshes"]:
 for prim in mesh["primitives"]:
    assert prim.get("mode",4)==4
    pos=accessor(prim["attributes"]["POSITION"]);norm=accessor(prim["attributes"]["NORMAL"])
    uv=accessor(prim["attributes"]["TEXCOORD_0"]);idx=accessor(prim["indices"]).reshape(-1)
    assert len(pos)==len(norm)==len(uv) and len(pos)>0
    assert np.isfinite(pos).all() and np.isfinite(norm).all() and np.isfinite(uv).all()
    assert uv.min()>=-1e-5 and uv.max()<=1+1e-5
    assert len(idx)%3==0 and int(idx.max())<len(pos)
    assert 0<=prim["material"]<3
    triangles+=len(idx)//3
assert triangles==3996856
del blob,pos,norm,uv,idx
# Roundtrip imported GLB in the same camera and studio lighting, without original meshes.
for o in meshes():bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.import_scene.gltf(filepath=str(p))
assert len(meshes())==5 and not any(o.type=="ARMATURE" for o in bpy.context.scene.objects)
scene=bpy.context.scene
# Use the saved native hero camera and same lighting and settings.
scene.render.filepath=str(out/"roundtrip-hero.png")
bpy.ops.render.render(write_still=True)
def pixels(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
    return a.reshape(-1,4)[:,:3]
a=pixels(out/"hero.png");b=pixels(out/"roundtrip-hero.png");assert a.shape==b.shape
mae=float(np.mean(np.abs(a-b)));assert mae<.075,mae
report={"native_reopen":True,"exact_baseline_geometry":True,"packed_png_hashes":True,"embedded_png_hashes":True,
 "static":True,"mesh_count":5,"glb_triangles":triangles,"glb_materials":materials,
 "glb_uv_and_index_checks":True,"roundtrip_render":True,"roundtrip_mean_absolute_rgb_difference":mae,
 "limitations":["Roundtrip image check is not a universal renderer or game engine certification.",
 "No self-intersection, retopology or viewer qualification in Step 3."]}
(out/"materials-reopen-report.json").write_text(json.dumps(report,indent=2)+"\n")
