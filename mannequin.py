import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.object.armature_add()
rig=bpy.context.object
rig.name='MannequinRig'
bpy.ops.object.mode_set(mode='EDIT')
bones=rig.data.edit_bones
bones.remove(bones[0])
def bone(name,head,tail,parent=None):
    b=bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=bones[parent]
bone('torso',(0,0,1),(0,0,1.65))
bone('head',(0,0,1.65),(0,0,1.95),'torso')
for side,s in [('L',1),('R',-1)]:
    bone('upper'+side,(s*.23,0,1.55),(s*.52,0,1.25),'torso')
    bone('lower'+side,(s*.52,0,1.25),(s*.65,0,.95),'upper'+side)
    bone('thigh'+side,(s*.15,0,1),(s*.17,0,.55),'torso')
    bone('shin'+side,(s*.17,0,.55),(s*.17,0,.12),'thigh'+side)
bpy.ops.object.mode_set(mode='OBJECT')
for b in rig.data.bones:
    mid=(b.head_local+b.tail_local)/2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=mid)
    o=bpy.context.object
    radius=.18 if b.name=='torso' else .12 if b.name=='head' else .075
    o.scale=(radius,radius,b.length*.58)
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=(b.tail_local-b.head_local).to_track_quat('Z','Y')
    world=o.matrix_world.copy()
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=b.name
    o.matrix_world=world
for f,a in [(1,0),(5,-1.4),(9,-1.1),(13,-1.4),(17,0)]:
    p=rig.pose.bones['upperL'];p.rotation_mode='XYZ';p.rotation_euler.z=a;p.keyframe_insert(data_path='rotation_euler',frame=f)
    p=rig.pose.bones['lowerL'];p.rotation_mode='XYZ';p.rotation_euler.z=.5*math.sin(f);p.keyframe_insert(data_path='rotation_euler',frame=f)
bpy.ops.object.camera_add(location=(0,-6,1.1))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.05))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.8;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='SINGLE'
scene.display.shading.single_color=(.9,.9,.9)
scene.render.resolution_x=256;scene.render.resolution_y=256;scene.render.resolution_percentage=100
scene.render.fps=8;scene.frame_start=1;scene.frame_end=17
scene.render.image_settings.file_format='PNG';scene.render.filepath='//output/frame'
bpy.ops.wm.save_as_mainfile(filepath=__import__('os').path.abspath('output/mannequin.blend'))
scene.render.filepath=__import__('os').path.abspath('output/frame')
bpy.ops.render.render(animation=True)
