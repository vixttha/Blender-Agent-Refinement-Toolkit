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
scene.cycles.samples = 24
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
    # Interpolate the authored sections before meshing, including the two radii.
    # Clamped Catmull-Rom avoids visible ring-to-ring facets.
    def cat(a,b,c,d,t):
        return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
    points=[(*c,ru,rv) for c,ru,rv in sections]
    refined=[]
    for i in range(len(points)-1):
        a,b,c,d=(points[max(0,i-1)],points[i],points[i+1],points[min(len(points)-1,i+2)])
        for j in range(6):
            q=[cat(a[k],b[k],c[k],d[k],j/6) for k in range(5)]
            refined.append((tuple(q[:3]),max(.006,q[3]),max(.006,q[4])))
    refined.append(sections[-1])
    sections=refined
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

# X forward, Y elephant left, Z up. Adult proportions, approximately 3.8 m shoulder height after final scaling.
body=[loft("Torso",[
    ((-2.20,0,2.25),.04,.06),((-2.10,0,2.23),.39,.49),
    ((-1.83,0,2.20),.69,.79),((-1.40,0,2.16),.91,.94),
    ((-.75,0,2.20),.98,.98),((.05,0,2.24),.99,1.09),
    ((.66,0,2.34),.94,1.14),((1.13,0,2.39),.77,.90),
    ((1.55,0,2.53),.46,.52)
])]
body.append(loft("Neck and head",[
    ((.70,0,2.44),.48,.54),((1.14,0,2.66),.70,.76),
    ((1.53,0,2.85),.71,.73),((1.88,0,2.88),.65,.68),
    ((2.17,0,2.77),.55,.60),((2.36,0,2.51),.43,.46),
    ((2.48,0,2.38),.27,.28)
]))
for side in (-1,1):
    for front in (True,False):
        # continuous cross-section profiles; no joint spheres.
        x=.77 if front else -1.49
        # Upper rings terminate within the torso, not on its exterior.
        # A gradual medial-to-lateral path gives the shoulder/hip real mass.
        if front:
            rings=[(3.00,x-.12,.30,.10,.16),(2.72,x-.07,.43,.30,.43),
                (2.37,x,.57,.42,.52),(1.98,x+.02,.65,.37,.43),
                (1.56,x+.04,.68,.34,.38),(1.10,x+.01,.69,.32,.34),
                (.60,x+.01,.69,.32,.34),(.27,x+.06,.70,.34,.36),
                (.10,x+.09,.70,.37,.40),(.025,x+.09,.70,.35,.38)]
        else:
            rings=[(2.85,x+.10,.31,.11,.18),(2.56,x+.10,.45,.31,.44),
                (2.20,x+.12,.58,.43,.53),(1.79,x+.18,.65,.36,.43),
                (1.40,x+.13,.69,.34,.37),(1.04,x-.01,.70,.30,.33),
                (.68,x-.08,.70,.30,.32),(.31,x-.03,.70,.31,.34),
                (.10,x+.03,.70,.35,.38),(.025,x+.03,.70,.33,.36)]
        body.append(loft(("Fore" if front else "Hind")+str(side),
            [((xx,side*yy,z),ru,rv) for z,xx,yy,ru,rv in rings]))
    # Cheek and brow volumes are fused into the head, never visible as separate spheres.
    body.append(ellipsoid("Cheek"+str(side),(1.96,side*.36,2.55),(.43,.32,.45)))
    body.append(ellipsoid("Brow"+str(side),(2.02,side*.45,2.96),(.26,.21,.19)))
# Trunk flows continuously from forehead/muzzle; curled tip remains open from legs.
body.append(loft("Trunk",[
    ((2.03,0,2.95),.27,.29),((2.31,0,2.70),.44,.44),
    ((2.55,0,2.39),.37,.39),((2.66,0,2.03),.31,.33),
    ((2.72,0,1.65),.26,.28),((2.75,0,1.26),.22,.23),
    ((2.78,0,.88),.18,.19),((2.86,0,.60),.15,.16),
    ((3.05,0,.49),.135,.14),((3.23,0,.59),.115,.12),
    ((3.29,0,.79),.095,.10),((3.22,0,.91),.075,.08)
]))
body.append(loft("Tail",[
    ((-1.87,0,2.43),.13,.14),((-2.14,0,2.12),.105,.11),
    ((-2.27,0,1.73),.072,.08),((-2.31,0,1.30),.055,.06),
    ((-2.30,0,1.04),.07,.075),((-2.29,0,.83),.043,.055)
],n=24))

# Broad African-elephant ear silhouette. Closed thickened leaf with root inside head.
def ear_mesh(side):
    outline=[(1.67,.37,3.07),(1.54,.70,3.48),(1.22,1.12,3.54),
        (.92,1.56,3.40),(.79,1.83,3.13),(.76,1.91,2.85),
        (.83,1.78,2.55),(.98,1.48,2.24),(1.13,1.08,1.90),
        (1.37,.81,2.08),(1.60,.40,2.36),(1.73,.35,2.70)]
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
                pos.x+=sign*(.025+.075*(1-k*k))+.15*(1-k)-.04*math.sin(4*math.pi*k)*(1-k)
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
skin.data.remesh_voxel_size=.025
bpy.ops.object.voxel_remesh()
smooth=skin.modifiers.new("Organic transition smoothing","SMOOTH")
smooth.factor=.85; smooth.iterations=20
bpy.ops.object.modifier_apply(modifier=smooth.name)
# Local contour relaxation: soften union junctions without thinning ears/trunk.
bm=bmesh.new();bm.from_mesh(skin.data)
junction=[v for v in bm.verts if 1.35<v.co.z<2.95 and abs(v.co.y)>.31 and v.co.x<1.30]
for _ in range(25):
    bmesh.ops.smooth_vert(bm,verts=junction,factor=.55,use_axis_x=True,use_axis_y=True,use_axis_z=True)
# Ground-plane contact: only flatten the very bottom of each foot.
for v in bm.verts:
    if v.co.z<.045:v.co.z=.045
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(skin.data);bm.free();skin.data.update()
skin.location.z=-.045
for f in skin.data.polygons:f.use_smooth=True
skin.data.materials.clear();skin.data.materials.append(clay)

# Tusks and eyeballs are legitimate separate anatomical parts, not articulated joints.
for side in (-1,1):
    y=side*.38
    loft("Tusk"+str(side),[
        ((2.12,y,2.47),.18,.18),((2.34,y+side*.06,2.22),.17,.17),
        ((2.46,y+side*.11,1.90),.145,.145),((2.53,y+side*.14,1.54),.12,.12),
        ((2.66,y+side*.14,1.25),.085,.085),((2.84,y+side*.10,1.09),.045,.045),
        ((2.98,y+side*.06,1.07),.006,.006)
    ],ivory)
    ellipsoid("Eye"+str(side),(2.10,side*.566,2.91),(.102,.095,.071),eye)

# Sculpt foundation: subtle toe divisions at the front of each foot and a shallow eye surround.
# No detached nail spheres or animation-driven segments.
bm=bmesh.new();bm.from_mesh(skin.data)
for v in bm.verts:
    x,y,z=v.co
    if .075<z<.27:
        side=1 if y>=0 else -1
        for cx in (.86,-1.46):
            dy=y-side*.70
            if abs(dy)<.32 and cx+.18<x<cx+.45:
                toe_wave=.5+.5*math.cos(2*math.pi*dy/.18)
                envelope=math.sin(math.pi*(z-.075)/.195)**2
                v.co.x+=.022*toe_wave*envelope*(1-(dy/.32)**2)
    if x>1.9 and abs(y)>.38 and 2.70<z<3.12:
        # shallow orbital indentation rather than an eye stuck on an unbroken sphere
        d=((x-2.10)/.22)**2+((abs(y)-.57)/.18)**2+((z-2.955)/.16)**2
        v.co.y-=math.copysign(.039*math.exp(-2*d),y)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(skin.data);bm.free();skin.data.update()

# Use common adult proportions guided by the front, rear and both profile references.
# Keep all parts in register; ground remains exactly z=0.
for obj in list(scene.objects):
    if obj.type!='MESH':continue
    world=obj.matrix_world.copy()
    inv=world.inverted()
    for v in obj.data.vertices:
        q=world@v.co
        q.x*=.95
        q.y*=.85
        q.z*=1.14
        v.co=inv@q
    obj.data.update()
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
cam_data=bpy.data.cameras.new("Inspection");cam_data.type='ORTHO';cam_data.ortho_scale=6.3
cam=bpy.data.objects.new("Inspection",cam_data);scene.collection.objects.link(cam);scene.camera=cam
target=(.50,0,1.95)
views={"hero":(10,-7,3.3),"front":(12,0,1.95),"left":(.50,12,1.95),
       "rear":(-12,0,1.95),"right":(.50,-12,1.95)}
report["cameras"]={}
for name,loc in views.items():
    cam.location=loc;aim(cam,target)
    report["cameras"][name]={"location":list(loc),"target":list(target),"ortho_scale":6.3}
    scene.render.filepath=str(OUT/(name+".png"))
    bpy.ops.render.render(write_still=True)
cam.location=views["hero"];aim(cam,target)
scene.render.filepath="//hero.png"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"hellephant-anatomy.blend"))
report["blender"]=bpy.app.version_string
report["mesh_objects"]=[o.name for o in asset_objects]
(OUT/"anatomy-report.json").write_text(json.dumps(report,indent=2)+"\n")
