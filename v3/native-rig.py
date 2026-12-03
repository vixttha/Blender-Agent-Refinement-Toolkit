"""Asset-specific Blender authoring only. Run on public GitHub runner, never through BART."""
import bpy, json, math, sys
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
src,dst=args
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
arms=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
assert len(arms)==1, [o.name for o in arms]
arm=arms[0]; manifest=json.loads(Path("output/rig-manifest.json").read_text())
assert all(n in arm.data.bones for n in manifest["joints"]), [n for n in manifest["joints"] if n not in arm.data.bones]
assert len(manifest["joints"])==62
# Preserve actions and NLA; perform control verification in isolated rest pose.
animation=arm.animation_data
saved_action=animation.action if animation else None
tracks=list(animation.nla_tracks) if animation else []
mute=[t.mute for t in tracks]
if animation: animation.action=None
for t in tracks:t.mute=True
bpy.context.view_layer.objects.active=arm
for o in bpy.context.selected_objects:o.select_set(False)
arm.select_set(True)
bpy.ops.object.mode_set(mode="POSE")
for p in arm.pose.bones:p.matrix_basis.identity()
bpy.ops.object.mode_set(mode="EDIT")
labels=["front_L","front_R","rear_L","rear_R"]
for label in labels:
    knee=arm.data.edit_bones[label+"_knee"]
    c=arm.data.edit_bones.new("CTRL_"+label+"_foot")
    c.head=knee.tail.copy();c.tail=c.head+Vector((0,0,.18));c.use_deform=False
bpy.ops.object.mode_set(mode="POSE")
controls=[]
for label in labels:
    knee=arm.pose.bones[label+"_knee"];target=arm.pose.bones["CTRL_"+label+"_foot"]
    c=knee.constraints.new("IK");c.name="Voltjaw opt-in foot IK";c.target=arm;c.subtarget=target.name;c.chain_count=2;c.use_stretch=False;c.influence=0
    bpy.context.view_layer.update();before=knee.tail.copy()
    c.influence=1;bpy.context.view_layer.update();zero=knee.tail.copy()
    target.location.x+=.04;bpy.context.view_layer.update();after=knee.tail.copy()
    movement=(after-zero).length
    error=(after-target.head).length
    controls.append({"limb":label,"movement":movement,"target_error":error,"initial_error":(zero-before).length})
    c.influence=0;target.location.x=0;bpy.context.view_layer.update()
    assert movement>.005, controls
    assert error<.08, controls
# native joint editing witness for independent eyes/toes, rest state restored
for p in arm.pose.bones:p.matrix_basis.identity()
bpy.ops.object.mode_set(mode="OBJECT")
if animation:animation.action=saved_action
for t,m in zip(tracks,mute):t.mute=m
bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
arm.show_in_front=True
arm["Voltjaw rig"]="FK animation baked; set individual IK constraint influence to 1 for manual foot control."
arm["deformation_joint_count"]=62
mods=[o for o in bpy.context.scene.objects if o.type=="MESH" and any(m.type=="ARMATURE" and m.object==arm for m in o.modifiers)]
assert len(mods)>=35, len(mods)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dst).resolve()))
Path("output/native-rig-audit.json").write_text(json.dumps({"blender":bpy.app.version_string,"armature":arm.name,"deformation_joints":62,"all_bones":len(arm.data.bones),"weighted_mesh_objects":len(mods),"controls":controls,"ik_default_influence":0,"actions":[a.name for a in bpy.data.actions]},indent=2))
print("NATIVE_RIG",json.dumps(controls))
