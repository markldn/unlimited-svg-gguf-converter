"""Make a symlink copy of a Hugging Face checkpoint whose config.json lists
DeepseekOCRForCausalLM first, so llama.cpp's DeepSeek-OCR converter path runs.

usage: swap_arch_config.py SRC_DIR DST_DIR
The original SRC_DIR is not modified. Weights and other files are symlinked.
Symlink the weights only after the download has finished.
"""
import json, os, sys

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for name in os.listdir(src):
    if name == "config.json":
        continue
    os.symlink(os.path.join(os.path.abspath(src), name), os.path.join(dst, name))
cfg = json.load(open(os.path.join(src, "config.json")))
archs = cfg.get("architectures", [])
if "DeepseekOCRForCausalLM" in archs:
    archs.remove("DeepseekOCRForCausalLM")
cfg["architectures"] = ["DeepseekOCRForCausalLM"] + archs
json.dump(cfg, open(os.path.join(dst, "config.json"), "w"), indent=2)
print("architectures:", cfg["architectures"])
