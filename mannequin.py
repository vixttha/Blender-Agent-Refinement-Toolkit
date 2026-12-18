import bpy, json, math
from pathlib import Path
from mathutils import Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.object.armature_add()
rig=bpy.context.object
rig.name='MannequinRig'
rig.show_in_front=True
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
    o.name='Body '+b.name
    bpy.context.view_layer.update()
    world=o.matrix_world.copy()
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=b.name
    bpy.context.view_layer.update()
    o.matrix_world=world
    bpy.context.view_layer.update()
    assert (o.matrix_world.translation-mid).length < .001, (o.name, o.matrix_world.translation[:], mid[:])
    for face in o.data.polygons: face.use_smooth=True
# Apply a front-plane rotation. Bone roll is not a world axis.
for frame, shoulder, elbow in [(1,0,0),(5,-105,7),(8,-105,-35),(11,-105,10),(14,-105,-35),(17,0,0)]:
    for key,angle in [('upperL',shoulder),('lowerL',elbow)]:
        b=rig.pose.bones[key]
        axis=b.bone.matrix_local.to_quaternion().inverted() @ Vector((0,1,0))
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=Quaternion(axis, math.radians(angle))
        b.keyframe_insert(data_path='rotation_quaternion',frame=frame)
bpy.ops.object.camera_add(location=(0,-6,1.05))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.05))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=2.65;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='SINGLE'
scene.display.shading.single_color=(.9,.9,.9)
scene.display.shading.background_type='WORLD'
scene.world=bpy.data.worlds.new('Guide Background')
scene.world.color=(.065,.065,.065)
scene.render.resolution_x=256;scene.render.resolution_y=256;scene.render.resolution_percentage=100
scene.render.fps=8;scene.frame_start=1;scene.frame_end=17
scene.render.image_settings.file_format='PNG'
out=Path('output').absolute()
out.mkdir(exist_ok=True)
P=rig.pose.bones
def head(b):return rig.matrix_world @ P[b].head
def tail(b):return rig.matrix_world @ P[b].tail
def project(pt):
    v=world_to_camera_view(scene,cam,pt)
    assert .03 < v.x < .97 and .03 < v.y < .97 and v.z > 0, tuple(v)
    return [round(v.x*255,3),round((1-v.y)*255,3)]
rows=[]
for i in range(1,18):
    scene.frame_set(i)
    bpy.context.view_layer.update()
    # BODY-18 convention, no invented hand/finger skeleton on the input rig.
    nose=head('head').lerp(tail('head'),.60)+Vector((0,-.10,0))
    joints=[nose,tail('torso'),head('upperR'),head('lowerR'),tail('lowerR'),
            head('upperL'),head('lowerL'),tail('lowerL'),
            head('thighR'),head('shinR'),tail('shinR'),head('thighL'),head('shinL'),tail('shinL'),
            nose+Vector((-.028,0,.037)),nose+Vector((.028,0,.037)),
            nose+Vector((-.087,.08,.029)),nose+Vector((.087,.08,.029))]
    rows.append([project(p) for p in joints])
    for b in P:
        center=bpy.data.objects['Body '+b.name].matrix_world.translation
        assert (center-(head(b.name)+tail(b.name))/2).length < .002, (i,b.name)
        o=bpy.data.objects['Body '+b.name]
        for c in o.bound_box: project(o.matrix_world @ Vector(c))
assert rows[0][7][1] > rows[0][5][1]+24
assert rows[4][7][1] < rows[4][5][1]-24
assert abs(rows[4][7][0]-rows[7][7][0]) > 8
assert rows[16][7][1] > rows[16][5][1]+24
assert max(abs(row[4][j]-rows[0][4][j]) for row in rows for j in (0,1)) < .01
(out/'joints.json').write_text(json.dumps({'frames':rows,'size':[256,256],'fps':8,'convention':'BODY-18; rig-projected; nominal face landmarks'},indent=2))
scene.frame_set(1)
scene.render.filepath='//frame'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'mannequin.blend'))
scene.render.filepath=str(out/'frame')
bpy.ops.render.render(animation=True)
