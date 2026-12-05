import bpy,sys,json,struct
from pathlib import Path
out=Path(sys.argv[sys.argv.index("--")+1])
assert len([o for o in bpy.context.scene.objects if o.type=="MESH"])==5
assert bpy.data.objects.get("Hellephant_ContinuousSkin") is not None
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in bpy.context.scene.objects)
p=out/"hellephant-anatomy.glb"
with p.open("rb") as f:
    magic,version,total=struct.unpack("<4sII",f.read(12))
    assert magic==b"glTF" and version==2 and total==p.stat().st_size
    length,kind=struct.unpack("<I4s",f.read(8))
    assert kind==b"JSON"
    doc=json.loads(f.read(length))
    assert not doc.get("animations") and not doc.get("skins")
    assert len(doc["meshes"])==5
    assert all(doc["accessors"][prim["attributes"]["POSITION"]]["count"]>0 for m in doc["meshes"] for prim in m["primitives"])
(out/"reopen-report.json").write_text(json.dumps({"native_reopen":True,"glb_header_and_json":True,"mesh_count":len(doc["meshes"]),"animations":0,"skins":0},indent=2)+"\n")
