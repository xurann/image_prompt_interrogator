---
name: interrogate-image-prompts
description: Use CLIP Interrogator to reverse-engineer approximate text-to-image prompts from local images, image URLs, or folders of images. Trigger when the user asks to analyze an image for a Stable Diffusion-style prompt, extract likely visual style terms, generate positive or negative prompts, compare best/classic/fast interrogation modes, or batch-export prompts to CSV.
---

# Interrogate Image Prompts

Use the bundled wrapper around `pharmapsychotic/clip-interrogator`. Treat generated prompts as similarity-based approximations, not the source image's original prompt or a factual artist identification.

## Workflow

1. Set the installed skill path:

   ```bash
   SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/interrogate-image-prompts"
   ```

2. Check the isolated runtime:

   ```bash
   "$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" --check
   ```

3. If `.venv` is missing or incomplete, read [references/setup.md](references/setup.md). Ask for confirmation before running `scripts/setup.sh` because installation uses the network. First inference also downloads several gigabytes of model files.

4. Select a mode:

   - `best`: generate several candidates and select the closest prompt. Use by default.
   - `classic`: return a readable caption plus medium, artist-like influence, movement, and style modifiers.
   - `fast`: prioritize similarity and speed over readability.
   - `negative`: generate a negative prompt containing dissimilar or undesirable terms.

5. Run the wrapper and return the generated prompt with the selected mode. For batch processing, report the generated CSV path.

## Commands

Analyze one image:

```bash
"$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" /absolute/path/image.png
```

Analyze an image URL:

```bash
"$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" "https://example.com/image.jpg"
```

Generate a negative prompt:

```bash
"$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" /absolute/path/image.png --mode negative
```

Batch-export prompts:

```bash
"$SKILL_DIR/.venv/bin/python" "$SKILL_DIR/scripts/interrogate.py" /absolute/path/images --output /absolute/path/prompts.csv
```

Use `--help` for model, device, cache, low-memory, and Hugging Face endpoint options.

## Guardrails

- Do not claim that a generated prompt is the source image's original prompt.
- Do not claim that an artist attribution is factual. Describe it as an inferred style influence.
- Ask before installing Python packages or downloading model weights.
- Keep private image URLs out of summaries.
- Prefer `--device mps` on Apple Silicon when supported. Retry with `--device cpu` if the MPS backend fails.

## Resources

- `scripts/setup.sh`: create the isolated Python runtime.
- `scripts/interrogate.py`: run local-image, URL, and batch interrogation.
- [references/setup.md](references/setup.md): installation options, mirrors, model cache details, and troubleshooting.
