"""Reopen native effects project and check evaluated curves, materials and animated action timeline."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
src=sys.argv[sys.argv.index("--")+1];bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
scene=bpy.context.scene;arm=next(o for o in scene.objects if o.type=="ARMATURE")
fx=json.loads(Path("v5/effects.json").read_text())
manifest=json.loads(Path("v5/animations.json").read_text())
fx.update(profiles={c["id"]:c["energy"] for c in manifest["clips"]},frames={c["id"]:c["frames"] for c in manifest["clips"]},activation={c["id"]:c["effects"] for c in manifest["clips"]})
report=json.loads(Path("output/native-effects-audit.json").read_text())
assert len(arm.data.bones)==82 and len(arm.animation_data.nla_tracks[0].strips)==33
assert set(fx["profiles"])<=set(a.name for a in bpy.data.actions)
def center(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return sum((ev.matrix_world@Vector(p) for p in ev.bound_box),Vector())/8
rows=[]
for w in report["witnesses"]:
    scene.frame_set(w["frame"]);bpy.context.view_layer.update();active=0;err=0;triangles=0
    for i,s in enumerate(fx["arcs"]):
        c=bpy.data.curves["VJ_arc_%02d"%i]
        if c.bevel_depth>1e-6:
            active+=1;p=c.splines[0].points
            obj=bpy.data.objects[c.name].evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=obj.to_mesh();mesh.calc_loop_triangles();triangles+=len(mesh.loop_triangles);obj.to_mesh_clear()
            assert len(c.splines)==2
            assert (Vector(c.splines[1].points[0].co[:3])-Vector(p[fx["segments"]//2].co[:3])).length<.0001
            err=max(err,(Vector(p[0].co[:3])-center(bpy.data.objects[s["a"]])).length,(Vector(p[-1].co[:3])-center(bpy.data.objects[s["b"]])).length)
    assert active==w["activeArcs"],(w,active)
    assert err<.0001,(w,err)
    assert triangles<=20000
    rows.append({"clip":w["clip"],"frame":w["frame"],"active":active,"anchorError":err,"effectTriangles":triangles})
assert max(r["active"] for r in rows)>0
assert bpy.data.lights["Voltjaw local discharge"].animation_data
nodes=[n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"]
assert any(n.inputs["Normal"].is_linked for n in nodes)
assert any(n.inputs["Roughness"].is_linked for n in nodes)
assert any(n.inputs["Metallic"].is_linked for n in nodes)
assert any(n.inputs["Emission Color"].is_linked for n in nodes)
Path("output/native-effects-reopen.json").write_text(json.dumps(rows,indent=2))
print("NATIVE_FX_REOPEN",json.dumps({"samples":len(rows),"maxAnchorError":max(r["anchorError"] for r in rows),"maxEffectTriangles":max(r["effectTriangles"] for r in rows)}))
