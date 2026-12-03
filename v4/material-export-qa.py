"""Read-only material binding and embedded PNG fidelity audit. Python stdlib only."""
import json,struct,hashlib
from pathlib import Path
def read(path):
    data=Path(path).read_bytes();n=struct.unpack_from("<I",data,12)[0];j=json.loads(data[20:20+n]);return j,data[28+n:]
def signature(path):
    j,b=read(path);out={}
    for m in j["materials"]:
        maps={}
        for k,v in {**m.get("pbrMetallicRoughness",{}),**m}.items():
            if k not in ("baseColorTexture","normalTexture","metallicRoughnessTexture","occlusionTexture","emissiveTexture"):continue
            im=j["images"][j["textures"][v["index"]]["source"]];assert "uri" not in im
            s=j["bufferViews"][im["bufferView"]];d=b[s.get("byteOffset",0):s.get("byteOffset",0)+s["byteLength"]]
            assert d[:8]==b"\x89PNG\r\n\x1a\n"
            maps[k]={"name":im.get("name"),"size":list(struct.unpack_from(">II",d,16)),"png_sha256":hashlib.sha256(d).hexdigest(),"texCoord":v.get("texCoord",0)}
        out[m["name"]]=maps
    return out
source=signature("output/voltjaw-v0.0.4.glb")
assert len(source)==9
for name in ["Charcoal reptile scales","Osteoderm slate","Ventral scutes"]:assert set(source[name])=={"baseColorTexture","metallicRoughnessTexture","occlusionTexture","normalTexture"}
for name in ["Amber iris","Bioelectric gold","Bioelectric veins"]:assert "emissiveTexture" in source[name]
for m in source.values():
    for v in m.values():assert v["size"]==[512,512] and v["texCoord"]==0
results={}
for path in ["output/roundtrip.glb","output/native-roundtrip.glb"]:
    other=signature(path);assert set(other)==set(source)
    for name,m in source.items():
        assert set(other[name])==set(m),(name,path)
        for k,v in m.items():
            assert other[name][k]["size"]==v["size"] and other[name][k]["texCoord"]==v["texCoord"]
    results[path]={"materials":len(other),"mapBindings":sum(len(m) for m in other.values()),"identicalPngBytes":sum(v["png_sha256"]==other[n][k]["png_sha256"] for n,m in source.items() for k,v in m.items())}
Path("output/material-export-audit.json").write_text(json.dumps(results,indent=2))
print("MATERIAL_EXPORT",json.dumps(results))
