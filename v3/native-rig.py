"""Reviewed asset-only Blender control authoring, never executed through BART."""
import bpy, json, sys
from mathutils import Vector
from pathlib import Path
src,dst=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
arms=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
assert len(arms)==1, [o.name for o in arms]
arm=arms[0]; manifest=json.loads(Path("output/rig-manifest.json").read_text())
assert len(manifest["joints"])==62 and all(n in arm.data.bones for n in manifest["joints"])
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
# glTF joint orientation and Blender edit-bone direction are not interchangeable.
# Solver bones use the actual imported joint heads; offset bones preserve native
# imported deformation matrices, so existing actions require no retarget change.
for label in labels:
    h=arm.data.edit_bones[label+"_hip"];k=arm.data.edit_bones[label+"_knee"];a=arm.data.edit_bones[label+"_ankle"]
    sh=arm.data.edit_bones.new("MCH_"+label+"_hip");sh.head=h.head.copy();sh.tail=k.head.copy();sh.parent=h.parent;sh.use_deform=False
    sk=arm.data.edit_bones.new("MCH_"+label+"_knee");sk.head=k.head.copy();sk.tail=a.head.copy();sk.parent=sh;sk.use_connect=True;sk.use_deform=False
    for original,solver,suffix in [(h,sh,"hip"),(k,sk,"knee")]:
        off=arm.data.edit_bones.new("MCH_"+label+"_offset_"+suffix)
        off.head=original.head.copy();off.tail=original.tail.copy();off.roll=original.roll;off.parent=solver;off.use_deform=False
    target=arm.data.edit_bones.new("CTRL_"+label+"_foot");target.head=a.head.copy();target.tail=target.head+Vector((0,0,.18));target.use_deform=False
bpy.ops.object.mode_set(mode="POSE")
controls=[]
for label in labels:
    target=arm.pose.bones["CTRL_"+label+"_foot"]
    solver=arm.pose.bones["MCH_"+label+"_knee"];ik=solver.constraints.new("IK");ik.name="Voltjaw anatomical IK";ik.target=arm;ik.subtarget=target.name;ik.chain_count=2;ik.use_stretch=False
    for suffix in ["hip","knee"]:
        p=arm.pose.bones[label+"_"+suffix]
        c=p.constraints.new("COPY_TRANSFORMS");c.name="Voltjaw opt-in foot IK";c.target=arm;c.subtarget="MCH_"+label+"_offset_"+suffix;c.owner_space="POSE";c.target_space="POSE";c.influence=0
    bpy.context.view_layer.update()
    controls.append({"limb":label,"solver_chain_length":2,"target":target.name,"offset_copies":2})
# Save with FK action and constraints disabled. Actual target and foot-mesh
# motion are tested independently after reopening the saved file.
for p in arm.pose.bones:p.matrix_basis.identity()
bpy.ops.object.mode_set(mode="OBJECT")
if animation:animation.action=saved_action
for t,m in zip(tracks,mute):t.mute=m
bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
arm.show_in_front=True
arm["Voltjaw rig"]="FK clips: both opt-in COPY_TRANSFORMS influences 0. Manual IK: set hip and knee influences to 1; move CTRL foot."
arm["deformation_joint_count"]=62
mods=[o for o in bpy.context.scene.objects if o.type=="MESH" and any(m.type=="ARMATURE" and m.object==arm for m in o.modifiers)]
assert len(mods)>=35, len(mods)
assert len(arm.data.bones)==82,len(arm.data.bones)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dst).resolve()))
Path("output/native-rig-audit.json").write_text(json.dumps({"blender":bpy.app.version_string,"armature":arm.name,"deformation_joints":62,"all_bones":len(arm.data.bones),"weighted_mesh_objects":len(mods),"controls":controls,"ik_default_influence":0,"actions":[a.name for a in bpy.data.actions]},indent=2))
print("NATIVE_RIG",json.dumps(controls))
