"""Reopen the saved authored native control project; check actual ankle and mesh response."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
src=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
arm=next(o for o in bpy.context.scene.objects if o.type=="ARMATURE")
assert len(arm.data.bones)==82
actions=sorted(a.name for a in bpy.data.actions)
assert actions==sorted(c["id"] for c in json.loads(Path("v5/animations.json").read_text())["clips"]), actions
if arm.animation_data:
    arm.animation_data.action=None
    for t in arm.animation_data.nla_tracks:t.mute=True
for p in arm.pose.bones:p.matrix_basis.identity()
bpy.context.view_layer.update()
def center(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs=ev.data.vertices
    return sum((ev.matrix_world@v.co for v in vs),Vector())/len(vs)
checks=[]
for label in ["front_L","front_R","rear_L","rear_R"]:
    p=arm.pose.bones[label+"_knee"];ankle=arm.pose.bones[label+"_ankle"];target=arm.pose.bones["CTRL_"+label+"_foot"]
    copies=[arm.pose.bones[label+"_"+suffix].constraints.get("Voltjaw opt-in foot IK") for suffix in ["hip","knee"]]
    assert all(c and c.influence==0 and c.type=="COPY_TRANSFORMS" for c in copies) and not target.bone.use_deform
    c=arm.pose.bones["MCH_"+label+"_knee"].constraints.get("Voltjaw anatomical IK")
    assert c and c.chain_count==2
    foot=bpy.data.objects.get(label+"_foot")
    assert foot is not None,label
    for copy in copies:copy.influence=1
    bpy.context.view_layer.update()
    before=ankle.head.copy();meshBefore=center(foot)
    target.location.x+=.04;bpy.context.view_layer.update()
    after=ankle.head.copy();meshAfter=center(foot)
    row={"limb":label,"ankle_motion":(after-before).length,"foot_mesh_motion":(meshAfter-meshBefore).length,"ankle_to_target":(after-target.head).length}
    checks.append(row)
    assert row["ankle_motion"]>.005 and row["foot_mesh_motion"]>.005, checks
    assert row["ankle_to_target"]<.08,checks
    for copy in copies:copy.influence=0
    target.location.x=0;bpy.context.view_layer.update()
Path("output/native-reopen-audit.json").write_text(json.dumps({"actions":actions,"bones":len(arm.data.bones),"checks":checks},indent=2))
print("NATIVE_REOPEN",json.dumps(checks))
