"""Independent native reopen and structural checks for the sculpted skin."""
import bpy, numpy as np, json, struct, sys, hashlib
from pathlib import Path
out=Path(sys.argv[sys.argv.index("--")+1])
report=json.loads((out/"sculpt-report.json").read_text())
skin=bpy.data.objects["Hellephant_ContinuousSkin"];m=skin.data
n=len(m.vertices);p=np.empty(n*3,np.float32);m.vertices.foreach_get("co",p);p=p.reshape(-1,3)
assert np.isfinite(p).all() and n==report["vertices"]
assert len(m.polygons)==report["faces"]
# Edge incidence, Euler characteristic, connectedness by vectorized label propagation.
edges=np.empty(len(m.edges)*2,np.int32);m.edges.foreach_get("vertices",edges);edges=edges.reshape(-1,2)
le=np.empty(len(m.loops),np.int32);m.loops.foreach_get("edge_index",le)
inc=np.bincount(le,minlength=len(m.edges))
assert np.all(inc==2)
areas=np.empty(len(m.polygons),np.float32);m.polygons.foreach_get("area",areas)
assert np.isfinite(areas).all() and np.min(areas)>1e-10
lv=np.empty(len(m.loops),np.int32);m.loops.foreach_get("vertex_index",lv)
lt=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get("loop_total",lt)
h=hashlib.sha256(lv.tobytes());h.update(lt.tobytes());assert h.hexdigest()==report["topology_sha256"]
def labels_for(size,e):
    # Union by root label, with full pointer compression between edge passes.
    # Unlike neighbor propagation, this joins entire trees in each pass.
    lab=np.arange(size,dtype=np.int32)
    while True:
        a=lab[e[:,0]];b=lab[e[:,1]]
        diff=a!=b
        if not np.any(diff):return lab
        np.minimum.at(lab,np.maximum(a[diff],b[diff]),np.minimum(a[diff],b[diff]))
        while True:
            compressed=lab[lab]
            if np.array_equal(compressed,lab):break
            lab=compressed
# Regression: long path (old 200-round limit), disconnected components and isolated vertex.
test=np.column_stack((np.arange(4095,dtype=np.int32),np.arange(1,4096,dtype=np.int32)))
assert len(np.unique(labels_for(4096,test)))==1
assert len(np.unique(labels_for(4097,test)))==2
assert len(np.unique(labels_for(6,np.array([[0,1],[1,2],[3,4]],dtype=np.int32))))==3
lab=labels_for(n,edges);assert len(np.unique(lab))==1
low=p[:,2]<.23
ids=np.flatnonzero(low);index=np.full(n,-1,np.int32);index[ids]=np.arange(len(ids),dtype=np.int32)
el=index[edges[np.all(low[edges],axis=1)]]
footlab=labels_for(len(ids),el);_,counts=np.unique(footlab,return_counts=True)
feet=sorted([int(v) for v in counts if v>100],reverse=True);assert len(feet)==4
assert float(p[:,2].min())>=-1e-6 and float(p[:,2].min())<.02
assert len([o for o in bpy.context.scene.objects if o.type=="MESH"])==5
assert not bpy.data.actions and not any(o.type=="ARMATURE" or o.animation_data for o in bpy.context.scene.objects)
for name in report["material_masks"]:
    a=m.attributes.get(name);assert a and a.domain=="POINT" and len(a.data)==n
    vals=np.empty(n,np.float32);a.data.foreach_get("value",vals);assert np.isfinite(vals).all()
# Inspect actual GLB binary accessors, not only JSON declarations.
g=out/"hellephant-sculpt.glb"
with g.open("rb") as f:
    magic,version,total=struct.unpack("<4sII",f.read(12));assert magic==b"glTF" and version==2 and total==g.stat().st_size
    length,kind=struct.unpack("<I4s",f.read(8));assert kind==b"JSON"
    doc=json.loads(f.read(length))
    length,kind=struct.unpack("<I4s",f.read(8));assert kind==b"BIN\x00"
    blob=f.read(length);assert len(blob)==length and not f.read(1)
assert not doc.get("animations") and not doc.get("skins") and len(doc["meshes"])==5
def accessor(i):
    a=doc["accessors"][i];v=doc["bufferViews"][a["bufferView"]]
    dt={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]]
    arity={"SCALAR":1,"VEC3":3}[a["type"]]
    dtype=np.dtype(dt);off=v.get("byteOffset",0)+a.get("byteOffset",0);stride=v.get("byteStride",arity*dtype.itemsize)
    assert off+(a["count"]-1)*stride+arity*dtype.itemsize<=v.get("byteOffset",0)+v["byteLength"]<=len(blob)
    return np.ndarray((a["count"],arity),dtype=dtype,buffer=blob,offset=off,strides=(stride,dtype.itemsize))
triangles=0
for mesh in doc["meshes"]:
 for prim in mesh["primitives"]:
    assert prim.get("mode",4)==4
    pos=accessor(prim["attributes"]["POSITION"]);normal=accessor(prim["attributes"]["NORMAL"]);idx=accessor(prim["indices"]).reshape(-1)
    assert len(pos)>0 and len(normal)==len(pos) and np.isfinite(pos).all() and np.isfinite(normal).all()
    assert len(idx)%3==0 and int(idx.max())<len(pos);triangles+=len(idx)//3
qa={"native_reopen":True,"skin_components":1,"nonmanifold_edges":0,"degenerate_faces":0,
    "near_ground_regions":feet,"min_z":float(p[:,2].min()),"finite":True,"mesh_count":5,"glb_triangles":triangles,
    "glb_accessors_and_indices":True,"masks_preserved":True,"animations":0,"armatures":0,
    "limitations":["Topology and index checks do not prove absence of geometric self-intersections.","Visual review required; no final materials or animation-ready retopology."]}
(out/"sculpt-reopen-report.json").write_text(json.dumps(qa,indent=2)+"\n")
