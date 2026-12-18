"""Reopen and verify the exact Blender file before conditioning."""
import bpy
from mathutils import Vector

s = bpy.context.scene
r = bpy.data.objects["MannequinRig"]
assert r.type == "ARMATURE" and len(r.data.bones) == 10
assert r.animation_data and r.animation_data.action
assert s.frame_start == 1 and s.frame_end == 17
wrists = []
for frame in (1, 5, 8, 11, 14, 17):
    s.frame_set(frame)
    bpy.context.view_layer.update()
    for b in r.pose.bones:
        o = bpy.data.objects["Body " + b.name]
        assert o.parent == r and o.parent_type == "BONE" and o.parent_bone == b.name
        midpoint = r.matrix_world @ ((b.head + b.tail) / 2)
        assert (o.matrix_world.translation - midpoint).length < .002
    wrists.append(r.matrix_world @ r.pose.bones["lowerL"].tail)
assert wrists[1].z - wrists[0].z > .55
assert abs(wrists[2].x - wrists[1].x) > .08
assert (wrists[0] - wrists[-1]).length < .01
print("Reopened rig: bone-parented geometry tracks the raise/wave/return.")
