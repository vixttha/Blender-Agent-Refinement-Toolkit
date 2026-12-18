import json, urllib.request, shutil, pathlib
model='Wan-AI/Wan2.1-VACE-1.3B-diffusers'
url='https://huggingface.co/api/models/'+model+'/tree/ec4d2cb062b548996b179d493fdd05340de702a1?recursive=true&expand=false'
with urllib.request.urlopen(url,timeout=60) as response:
    files=json.load(response)
weights=[x for x in files if x.get('type')=='file' and x['path'].endswith('.safetensors')]
required=sum(x.get('size',0) for x in weights)
free=shutil.disk_usage('.').free
report={'model':model,'weight_bytes_listed':required,'disk_free_bytes':free,'status':'INFERENCE_NOT_RUN','note':'Metadata gate only; CPU inference and motion adherence not established. Listing may include alternate weight variants.'}
pathlib.Path('output/preflight.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
if not weights or required+2*1024**3>free:
    raise SystemExit('Model storage feasibility not established')
