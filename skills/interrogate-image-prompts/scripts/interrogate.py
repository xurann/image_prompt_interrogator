#!/usr/bin/env python3
"""Generate approximate text-to-image prompts with CLIP Interrogator."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import os
import sys
from pathlib import Path
from typing import Callable, Iterable

DEFAULT_HF_ENDPOINT = "https://huggingface.co"
SUPPORTED_EXTENSIONS = {".bmp", ".jpeg", ".jpg", ".png", ".webp"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reverse-engineer approximate text-to-image prompts from images."
    )
    parser.add_argument("source", nargs="?", help="Image path, image URL, or folder path")
    parser.add_argument(
        "--mode",
        choices=("best", "classic", "fast", "negative"),
        default="best",
        help="Interrogation strategy (default: best)",
    )
    parser.add_argument("--output", help="CSV output path for folder mode")
    parser.add_argument("--clip-model", default="ViT-L-14/openai")
    parser.add_argument("--caption-model", default="blip-large")
    parser.add_argument(
        "--device",
        choices=("auto", "cpu", "cuda", "mps"),
        default="auto",
        help="Compute device (default: auto)",
    )
    parser.add_argument("--cache-path", default="~/.cache/clip-interrogator")
    parser.add_argument("--hf-endpoint", default=os.environ.get("HF_ENDPOINT", DEFAULT_HF_ENDPOINT))
    parser.add_argument("--low-vram", action="store_true")
    parser.add_argument("--no-download-cache", action="store_true")
    parser.add_argument("--min-flavors", type=int, default=8)
    parser.add_argument("--max-flavors", type=int, default=32)
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether required Python packages are installed, without loading models",
    )
    return parser


def check_dependencies() -> bool:
    modules = {
        "clip_interrogator": "clip-interrogator==0.6.0",
        "PIL": "Pillow",
        "torch": "torch",
    }
    missing = [package for module, package in modules.items() if importlib.util.find_spec(module) is None]
    if missing:
        print("Missing dependencies: " + ", ".join(missing), file=sys.stderr)
        print("Run scripts/setup.sh after confirming network access.", file=sys.stderr)
        return False
    print("CLIP Interrogator runtime is ready.")
    return True


def load_runtime(hf_endpoint: str):
    endpoint = hf_endpoint.rstrip("/")
    os.environ["HF_ENDPOINT"] = endpoint
    try:
        import requests
        import torch
        from PIL import Image
        from clip_interrogator import Config, Interrogator
        import clip_interrogator.clip_interrogator as upstream
    except ImportError as exc:
        raise SystemExit(
            f"Missing runtime dependency: {exc}. Run scripts/setup.sh after confirming network access."
        ) from exc

    upstream.CACHE_URL_BASE = f"{endpoint}/pharmapsychotic/ci-preprocess/resolve/main/"
    return requests, torch, Image, Config, Interrogator


def select_device(torch, requested: str):
    if requested != "auto":
        return torch.device(requested)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def open_image(source: str, requests, Image):
    if source.startswith(("http://", "https://")):
        response = requests.get(source, stream=True, timeout=30)
        response.raise_for_status()
        return Image.open(response.raw).convert("RGB")
    return Image.open(source).convert("RGB")


def create_inference(ci, mode: str, min_flavors: int, max_flavors: int) -> Callable:
    if mode == "classic":
        return lambda image: ci.interrogate_classic(image, max_flavors=max_flavors)
    if mode == "fast":
        return lambda image: ci.interrogate_fast(image, max_flavors=max_flavors)
    if mode == "negative":
        return lambda image: ci.interrogate_negative(image, max_flavors=max_flavors)
    return lambda image: ci.interrogate(
        image,
        min_flavors=min_flavors,
        max_flavors=max_flavors,
    )


def image_files(folder: Path) -> Iterable[Path]:
    return sorted(
        path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def write_csv(output_path: Path, rows: list[tuple[str, str]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("image", "prompt"))
        writer.writerows(rows)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.check:
        return 0 if check_dependencies() else 1
    if not args.source:
        parser.error("source is required unless --check is used")

    requests, torch, Image, Config, Interrogator = load_runtime(args.hf_endpoint)
    config = Config(
        cache_path=os.path.expanduser(args.cache_path),
        caption_model_name=args.caption_model,
        clip_model_name=args.clip_model,
        device=select_device(torch, args.device),
        download_cache=not args.no_download_cache,
        quiet=args.quiet,
    )
    if args.low_vram:
        config.apply_low_vram_defaults()
    ci = Interrogator(config)
    infer = create_inference(ci, args.mode, args.min_flavors, args.max_flavors)

    source = args.source
    if source.startswith(("http://", "https://")):
        print(infer(open_image(source, requests, Image)))
        return 0

    path = Path(source).expanduser().resolve()
    if path.is_file():
        print(infer(open_image(str(path), requests, Image)))
        return 0
    if not path.is_dir():
        raise SystemExit(f"Source does not exist: {path}")

    rows = [(image.name, infer(open_image(str(image), requests, Image))) for image in image_files(path)]
    if not rows:
        raise SystemExit(f"No supported images found in: {path}")
    output_path = Path(args.output).expanduser().resolve() if args.output else path / "prompts.csv"
    write_csv(output_path, rows)
    print(f"Generated {len(rows)} prompts: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
