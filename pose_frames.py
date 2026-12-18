"""Rasterise BODY-18 camera projections into pose-control frames."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

out = Path("output")
packet = json.loads((out / "joints.json").read_text())
assert packet["size"] == [256, 256] and packet["fps"] == 8 and len(packet["frames"]) == 17
edges = [(1,2),(1,5),(2,3),(3,4),(5,6),(6,7),(1,8),(8,9),(9,10),
         (1,11),(11,12),(12,13),(1,0),(0,14),(14,16),(0,15),(15,17)]
palette = [(255,0,0),(255,85,0),(255,170,0),(255,255,0),(170,255,0),(85,255,0),
           (0,255,0),(0,255,85),(0,255,170),(0,255,255),(0,170,255),(0,85,255),
           (0,0,255),(85,0,255),(170,0,255),(255,0,255),(255,0,170),(255,0,85)]
for i, joints in enumerate(packet["frames"], 1):
    assert len(joints) == 18 and all(0 < n < 256 for joint in joints for n in joint)
    im = Image.new("RGB", (256, 256))
    draw = ImageDraw.Draw(im)
    for j, (a, b) in enumerate(edges):
        draw.line([tuple(joints[a]), tuple(joints[b])], fill=tuple(round(c*.6) for c in palette[j]), width=5)
    for (x, y), color in zip(joints, palette):
        draw.ellipse((x-3,y-3,x+3,y+3), fill=color)
    im.save(out / f"pose{i:04d}.png")
