"""Bounded, staged CPU-only inference using official Wan VACE weights."""
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time

os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import torch
from PIL import Image
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanVACEPipeline, WanVACETransformer3DModel
from transformers import AutoTokenizer, UMT5EncoderModel

MODEL = "Wan-AI/Wan2.1-VACE-1.3B-diffusers"
REV = "ec4d2cb062b548996b179d493fdd05340de702a1"
OUT = Path("output")
PROMPT = ("A realistic full-body adult human in a cobalt blue jacket and dark pants, standing on a "
          "neutral studio floor against a simple gray background. Locked-off front camera. "
          "One arm raises, waves side to side, and lowers, exactly following the body pose sequence. "
          "The other arm remains still. Natural proportions, consistent appearance.")
NEGATIVE = "mannequin, skeleton rendering, extra limbs, missing limbs, cropped frame, camera motion, flicker"
DEVICE = torch.device("cpu")
DTYPE = torch.bfloat16
STEPS = 24
SEED = 172
MAX_LENGTH = 96
torch.set_num_threads(4)
torch.set_num_interop_threads(1)
assert torch.version.cuda is None and not torch.cuda.is_available(), "Use the CPU-only PyTorch wheel"

def stamp(event, **extra):
    info = {"event": event, "device": str(DEVICE), "torch": torch.__version__,
            "elapsed_seconds": round(time.monotonic() - START, 3),
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **extra}
    print(json.dumps(info), flush=True)
    with (OUT/"inference-events.jsonl").open("a") as f:
        f.write(json.dumps(info)+"\n")

def encode():
    tok = AutoTokenizer.from_pretrained(MODEL, subfolder="tokenizer", revision=REV, trust_remote_code=False)
    enc = UMT5EncoderModel.from_pretrained(MODEL, subfolder="text_encoder", revision=REV,
                                         torch_dtype=DTYPE, low_cpu_mem_usage=True, use_safetensors=True)
    assert next(enc.parameters()).device.type == "cpu"
    enc.eval()
    stamp("text_loaded")
    inp = tok([PROMPT, NEGATIVE], padding="max_length", max_length=MAX_LENGTH, truncation=True,
              add_special_tokens=True, return_tensors="pt")
    with torch.inference_mode():
        emb = enc(inp.input_ids, inp.attention_mask).last_hidden_state
        # Diffusers Wan pads the valid encoder output with zeros.
        emb = (emb * inp.attention_mask.unsqueeze(-1)).contiguous().clone()
    assert torch.isfinite(emb).all() and emb.abs().max() > 0
    torch.save(emb, OUT / "prompt-embeddings.pt")
    stamp("text_complete")

def generate():
    cfg = {"revision": REV, "low_cpu_mem_usage": True, "use_safetensors": True}
    transformer = WanVACETransformer3DModel.from_pretrained(MODEL, subfolder="transformer",
                                                           torch_dtype=DTYPE, **cfg)
    vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder="vae", torch_dtype=torch.float32, **cfg)
    scfg = UniPCMultistepScheduler.load_config(MODEL, subfolder="scheduler", revision=REV)
    scheduler = UniPCMultistepScheduler.from_config(scfg, flow_shift=3.0)
    pipe = WanVACEPipeline(tokenizer=None, text_encoder=None, transformer=transformer,
                          vae=vae, scheduler=scheduler)
    assert all(p.device.type == "cpu" for model in [vae, transformer] for p in model.parameters())
    transformer.eval(); vae.eval()
    pipe.vae.enable_tiling()
    stamp("video_models_loaded")
    emb = torch.load(OUT / "prompt-embeddings.pt", weights_only=True, map_location="cpu")
    imgs = []
    for i in range(1, 18):
        with Image.open(OUT/f"pose{i:04d}.png") as frame:
            assert frame.size == (256, 256)
            imgs.append(frame.convert("RGB"))
    def step(_p, i, _t, kw):
        stamp("denoise", step=i+1)
        return kw
    with torch.inference_mode():
        frames = pipe(prompt_embeds=emb[0:1], negative_prompt_embeds=emb[1:2], video=imgs,
                      height=256, width=256, num_frames=17, num_inference_steps=STEPS,
                      guidance_scale=4.0, generator=torch.Generator(device=DEVICE).manual_seed(SEED),
                      output_type="pil", callback_on_step_end=step).frames[0]
    assert len(frames) == 17 and all(isinstance(f, Image.Image) and f.size == (256,256) for f in frames)
    assert len({f.tobytes() for f in frames}) > 12, "Degenerate output"
    output = OUT/"generated"
    output.mkdir(exist_ok=True)
    for i, frame in enumerate(frames,1):
        frame.save(output/f"frame{i:04d}.png")
    stamp("frames_generated", frame_count=len(frames), seed=SEED, steps=STEPS, model=MODEL, revision=REV)

if __name__ == "__main__":
    START = time.monotonic()
    OUT.mkdir(exist_ok=True)
    stage = sys.argv[1]
    stamp("start", stage=stage, cpu=platform.machine())
    try:
        {"text": encode, "video": generate}[stage]()
    except Exception as exc:
        stamp("error", stage=stage, kind=type(exc).__name__, reason=str(exc)[:1000])
        raise
