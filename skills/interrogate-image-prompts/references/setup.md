# Setup

Use an isolated Python environment for this skill. It installs `clip-interrogator==0.6.0` from [pharmapsychotic/clip-interrogator](https://github.com/pharmapsychotic/clip-interrogator), which is MIT licensed.

## Install Dependencies

Ask for confirmation before installing packages. Setup uses the network:

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/interrogate-image-prompts"
bash "$SKILL_DIR/scripts/setup.sh"
```

The setup script selects Python `3.10`, `3.11`, or `3.12`, creates `.venv` inside the installed skill directory, and installs the pinned package.

## Mainland China Mirrors

Override the package index when installing:

```bash
PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
  bash "$SKILL_DIR/scripts/setup.sh"
```

Override the Hugging Face endpoint during inference:

```bash
HF_ENDPOINT=https://hf-mirror.com \
  "$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" image.png
```

## Models And Cache

The default cache directory is `~/.cache/clip-interrogator`. First inference downloads model weights and precomputed embeddings. The default BLIP large caption model is about `1.9 GB`; additional CLIP weights and embedding caches are also downloaded.

Use `--caption-model blip-base --low-vram` to reduce memory pressure. Use `--no-download-cache` only when downloaded embedding caches are unavailable and local preprocessing is acceptable.

## macOS Notes

The wrapper selects `mps` automatically on supported Apple Silicon systems. If a PyTorch operation fails on MPS, retry with:

```bash
"$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" image.png --device cpu
```

CPU inference works but can be slow.
