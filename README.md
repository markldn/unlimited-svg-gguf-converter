# Unlimited-SVG GGUF conversion fixes for llama.cpp (qr-rocm)

Two small fixes needed to convert [baidu/Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG)
to GGUF with the DeepSeek-OCR path of llama.cpp. The model is a DeepSeek-OCR derivative
(`deepseek_vl_v2`, SAM + CLIP vision, DeepSeek-V2 MoE, 12 layers).

## 1. Tokenizer hash (`tokenizer-hash-deepseek-v3.patch`)

Unlimited-SVG's tokenizer has the same pre-tokenizer regexes as DeepSeek-V3 but a different
vocabulary, so its `chkhsh` is not in `get_vocab_base_pre()`. Without this mapping the
converter stops with:

    NotImplementedError: BPE pre-tokenizer was not recognized - update get_vocab_base_pre()

The patch maps chkhsh `7f0463bbb5a33ce3e20983eff074bf0ae17c91561b5eefbc634c0d788fbad328`
to `deepseek-v3`. The patch is against `convert_hf_to_gguf.py` from the llama.cpp-qr-rocm fork.

    cd /path/to/llama.cpp-qr-rocm
    patch -p0 convert_hf_to_gguf.py < /path/to/tokenizer-hash-deepseek-v3.patch

Apply it to a copy if you want the fork untouched: the converter loads `gguf-py/` from its own
directory, so copy `convert_hf_to_gguf.py` and `gguf-py/` together.

## 2. Architecture order (`swap_arch_config.py`)

The converter only enables its DeepSeek-OCR path when `architectures[0] == "DeepseekOCRForCausalLM"`.
Unlimited-SVG's `config.json` lists `UnlimitedSVGForCausalLM` first. `swap_arch_config.py`
creates a symlink copy of the checkpoint with that order changed and leaves the original alone.

    python3 swap_arch_config.py /path/to/Unlimited-SVG /path/to/work/src
    python3 convert_hf_to_gguf.py /path/to/work/src --outfile Unlimited-SVG-Q8_0.gguf --outtype q8_0
    python3 convert_hf_to_gguf.py /path/to/work/src --mmproj --outfile mmproj-Unlimited-SVG-F16.gguf --outtype f16

Symlink the weights only after the download has finished. Symlinking while the download is still
running misses the weight file, and the export silently writes `n_tensors = 0`.

## Result

Converted GGUFs: https://huggingface.co/markldn/Unlimited-SVG-GGUF

Runtime note: with the projector offloaded to the GPU, the vision path segfaults on ROCm RDNA4.
Use `--no-mmproj-offload`.
