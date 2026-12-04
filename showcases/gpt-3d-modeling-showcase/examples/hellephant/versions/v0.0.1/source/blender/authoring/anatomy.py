"""Asset-specific Blender authoring proposal. Run only after source review."""
import bpy
import bmesh
import math
import sys
import json
from pathlib import Path
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--")+1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 768
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Neutral studio")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.34,.34,.34,1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .55

def material(name, color, roughness=.65):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color,1)
    p.inputs["Roughness"].default_value = roughness
    return m

clay=material("Neutral clay", (.37,.32,.27))
ivory=material("Neutral tusk clay", (.65,.60,.51))
eye=material("Eye study", (.09,.075,.065), .3)

def mesh(name, verts, faces, mat=clay):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    obj=bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return obj

def loft(name, sections, mat=clay, n=48):
    # each section: center, radius along local transverse u, radius along v.
    # all paths are in XZ or nearly parallel to XZ; Y remains a stable transverse axis.
    centers=[Vector(s[0]) for s in sections]
    verts=[]; faces=[]
    for i,(center,ru,rv) in enumerate(sections):
        tangent=(centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]).normalized()
        u=Vector((0,1,0))
        u=(u-tangent*u.dot(tangent)).normalized()
        v=tangent.cross(u).normalized()
        for j in range(n):
            a=2*math.pi*j/n
            verts.append(tuple(centers[i]+u*(ru*math.cos(a))+v*(rv*math.sin(a))))
    for i in range(len(sections)-1):
        for j in range(n):
            k=(j+1)%n
            faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    faces += [tuple(reversed(range(n))),tuple(range((len(sections)-1)*n,len(sections)*n))]
    return mesh(name,verts,faces,mat)

def ellipsoid(name, center, radii, mat=clay):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=center)
    o=bpy.context.object; o.name=name
    o.scale=radii
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

# X forward, Y elephant left, Z up. Approximately 3.2 m shoulder height.
body=[loft("Torso",[
    ((-2.08,0,2.10),.19,.23),((-1.93,0,2.15),.62,.65),
    ((-1.45,0,2.11),.85,.91),((-.75,0,2.10),.99,1.05),
    ((.05,0,2.15),1.02,1.08),((.66,0,2.24),.90,1.03),
    ((1.13,0,2.35),.72,.89),((1.55,0,2.53),.63,.71)
])]
body.append(loft("Neck and head",[
    ((.70,0,2.44),.69,.76),((1.14,0,2.65),.71,.77),
    ((1.57,0,2.79),.69,.72),((1.94,0,2.79),.60,.66),
    ((2.23,0,2.63),.48,.52),((2.40,0,2.44),.37,.36)
]))
for side in (-1,1):
    for front in (True,False):
        # continuous cross-section profiles; no joint spheres.
        x= .79 if front else -1.40
        y=side*.68
        if front:
            rings=[(2.72,x-.12,.46,.62),(2.28,x,.43,.54),(1.84,x+.05,.34,.38),
                (1.44,x+.01,.28,.30),(1.05,x-.03,.25,.27),(.55,x-.01,.25,.26),
                (.23,x+.04,.30,.33),(.08,x+.10,.32,.39),(.035,x+.10,.31,.37)]
        else:
            rings=[(2.47,x+.06,.47,.61),(2.05,x+.12,.41,.48),(1.60,x+.24,.32,.38),
                (1.20,x+.16,.26,.30),(.80,x-.11,.22,.26),(.43,x-.08,.24,.26),
                (.20,x+.03,.29,.32),(.08,x+.09,.31,.36),(.035,x+.09,.30,.35)]
        body.append(loft(("Fore" if front else "Hind")+str(side),
            [((xx,y if z<1.85 else side*.59,z),ru,rv) for z,xx,ru,rv in rings]))
# Trunk flows continuously from forehead/muzzle; curled tip remains open from legs.
body.append(loft("Trunk",[
    ((2.15,0,2.72),.43,.42),((2.40,0,2.40),.36,.37),
    ((2.59,0,2.07),.29,.30),((2.65,0,1.72),.24,.25),
    ((2.69,0,1.35),.20,.21),((2.73,0,.99),.17,.18),
    ((2.84,0,.75),.14,.15),((3.04,0,.70),.12,.13),
    ((3.20,0,.82),.105,.11),((3.22,0,1.00),.09,.09),
    ((3.13,0,1.09),.075,.075)
]))
body.append(loft("Tail",[
    ((-1.87,0,2.43),.13,.14),((-2.14,0,2.12),.105,.11),
    ((-2.27,0,1.73),.072,.08),((-2.31,0,1.30),.055,.06),
    ((-2.30,0,1.04),.07,.075),((-2.29,0,.83),.043,.055)
],n=24))

# Broad African-elephant ear silhouette. Closed thickened leaf with root inside head.
def ear_mesh(side):
    outline=[(1.64,.43,3.00),(1.57,.75,3.39),(1.31,1.15,3.43),
        (1.04,1.56,3.26),(.87,1.78,2.98),(.80,1.83,2.66),
        (.86,1.68,2.38),(1.01,1.36,2.10),(1.20,1.03,1.97),
        (1.43,.77,2.08),(1.65,.45,2.33),(1.73,.40,2.66)]
    # radial rings interpolate the uneven outline around a cupped center.
    center=Vector((1.30,side*1.00,2.72))
    points=[Vector((x,side*y,z)) for x,y,z in outline]
    # interpolate outline samples for a smoothly rounded edge
    dense=[]
    for i,p in enumerate(points):
        a=points[(i-1)%len(points)]; q=points[(i+1)%len(points)]; r=points[(i+2)%len(points)]
        for j in range(5):
            t=j/5
            dense.append(.5*((2*p)+(-a+q)*t+(2*a-5*p+4*q-r)*t*t+(-a+3*p-3*q+r)*t*t*t))
    n=len(dense); verts=[]; faces=[]
    for sign in (-1,1):
        for k in (.12,.40,.70,.94,1.0):
            for p in dense:
                pos=center+(p-center)*k
                pos.x+=sign*(.025+.075*(1-k*k))+.055*(1-k)
                verts.append(tuple(pos))
    for offset in (0,5*n):
        for k in range(4):
            for j in range(n):
                jj=(j+1)%n
                faces.append((offset+k*n+j,offset+k*n+jj,offset+(k+1)*n+jj,offset+(k+1)*n+j))
        faces.append(tuple(offset+j for j in range(n)))
    for j in range(n):
        jj=(j+1)%n
        faces.append((4*n+j,4*n+jj,9*n+jj,9*n+j))
    return mesh("Ear"+str(side),verts,faces)
for side in (-1,1): body.append(ear_mesh(side))

# Fuse the entire skin surface, not merely join intersecting disconnected components.
bpy.ops.object.select_all(action='DESELECT')
for o in body:o.select_set(True)
bpy.context.view_layer.objects.active=body[0]
bpy.ops.object.join()
skin=bpy.context.object; skin.name="Hellephant_ContinuousSkin"
skin.data.remesh_voxel_size=.032
bpy.ops.object.voxel_remesh()
smooth=skin.modifiers.new("Organic transition smoothing","SMOOTH")
smooth.factor=.65; smooth.iterations=7
bpy.ops.object.modifier_apply(modifier=smooth.name)
for f in skin.data.polygons:f.use_smooth=True
skin.data.materials.clear();skin.data.materials.append(clay)

# Tusks and eyeballs are legitimate separate anatomical parts, not articulated joints.
for side in (-1,1):
    y=side*.38
    loft("Tusk"+str(side),[
        ((2.15,y,2.32),.17,.17),((2.37,y+side*.04,2.05),.15,.15),
        ((2.63,y+side*.06,1.79),.12,.12),((2.93,y+side*.07,1.63),.09,.09),
        ((3.24,y+side*.06,1.62),.055,.055),((3.48,y+side*.04,1.75),.009,.009)
    ],ivory)
    ellipsoid("Eye"+str(side),(2.02,side*.505,2.82),(.115,.095,.09),eye)

def audit():
    bm=bmesh.new();bm.from_mesh(skin.data)
    todo=set(bm.verts);sizes=[]
    while todo:
        stack=[todo.pop()]; count=0
        while stack:
            v=stack.pop();count+=1
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in todo:todo.remove(w);stack.append(w)
        sizes.append(count)
    report={"skin_vertices":len(bm.verts),"skin_faces":len(bm.faces),
        "skin_components":sorted(sizes,reverse=True),
        "nonmanifold_edges":sum(not e.is_manifold for e in bm.edges),
        "degenerate_faces":sum(f.calc_area()<1e-10 for f in bm.faces),
        "finite":all(math.isfinite(c) for v in bm.verts for c in v.co),
        "minimum_z":min((skin.matrix_world@v.co).z for v in bm.verts)}
    low={v for v in bm.verts if (skin.matrix_world@v.co).z<.23};feet=[]
    while low:
        stack=[low.pop()];count=0
        while stack:
            v=stack.pop();count+=1
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in low:low.remove(w);stack.append(w)
        feet.append(count)
    report["near_ground_components"]=sorted(feet,reverse=True)
    bm.free()
    report["armatures"]=sum(o.type=='ARMATURE' for o in scene.objects)
    report["actions"]=len(bpy.data.actions)
    report["animation_objects"]=sum(o.animation_data is not None for o in scene.objects)
    assert report["finite"] and len(sizes)==1 and report["nonmanifold_edges"]==0 and report["degenerate_faces"]==0, report
    assert len([n for n in feet if n>20])==4, report
    assert not (report["armatures"] or report["actions"] or report["animation_objects"]), report
    return report

report=audit()
asset_objects=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in asset_objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/"hellephant-anatomy.glb"),export_format='GLB',use_selection=True,export_animations=False)
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=loc;aim(o,(.3,0,1.8))
area("Key",(5,-5,7),1600,5)
area("Fill",(-4,5,5),1100,5)
area("Rim",(-4,-2,6),1100,4)
cam_data=bpy.data.cameras.new("Inspection");cam_data.type='ORTHO';cam_data.ortho_scale=6.6
cam=bpy.data.objects.new("Inspection",cam_data);scene.collection.objects.link(cam);scene.camera=cam
target=(.55,0,1.7)
views={"hero":(8,-9,4.4),"front":(12,0,1.7),"left":(.55,12,1.7),
       "rear":(-12,0,1.7),"right":(.55,-12,1.7)}
report["cameras"]={}
for name,loc in views.items():
    cam.location=loc;aim(cam,target)
    report["cameras"][name]={"location":list(loc),"target":list(target),"ortho_scale":6.6}
    scene.render.filepath=str(OUT/(name+".png"))
    bpy.ops.render.render(write_still=True)
cam.location=views["hero"];aim(cam,target)
scene.render.filepath="//hero.png"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"hellephant-anatomy.blend"))
report["blender"]=bpy.app.version_string
report["mesh_objects"]=[o.name for o in asset_objects]
(OUT/"anatomy-report.json").write_text(json.dumps(report,indent=2)+"\n")
