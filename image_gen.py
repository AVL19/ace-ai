import os
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path("outputs/images")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _output_path(prefix: str = "ace") -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return OUTPUT_DIR / f"{prefix}_{stamp}.png"


# --- Option A: Local GPU (Ace Main) ---
def generate_local(
    prompt: str,
    model_id: str = "stabilityai/sdxl-turbo",
    steps: int = 4,
    guidance_scale: float = 0.0,
    width: int = 512,
    height: int = 512,
) -> Path:
    import torch
    from diffusers import AutoPipelineForText2Image

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32

    pipe = AutoPipelineForText2Image.from_pretrained(
        model_id,
        torch_dtype=dtype,
        variant="fp16" if device == "cuda" else None,
    ).to(device)

    image = pipe(
        prompt=prompt,
        num_inference_steps=steps,
        guidance_scale=guidance_scale,
        width=width,
        height=height,
    ).images[0]

    out = _output_path("main")
    image.save(out)
    return out


# --- Option B: Hosted API (Ace Lite — no GPU required) ---
def generate_hf_api(
    prompt: str,
    model_id: str = "black-forest-labs/FLUX.1-schnell",
    token: str | None = None,
) -> Path:
    import requests

    api_token = token or os.environ.get("HF_TOKEN")
    if not api_token:
        raise ValueError("Set the HF_TOKEN environment variable first.")

    url = f"https://api-inference.huggingface.co/models/{model_id}"
    headers = {"Authorization": f"Bearer {api_token}"}
    resp = requests.post(url, headers=headers, json={"inputs": prompt}, timeout=120)
    resp.raise_for_status()

    out = _output_path("lite")
    out.write_bytes(resp.content)
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ACE Image Generator")
    parser.add_argument("prompt", help="Text prompt for the image")
    parser.add_argument("--mode", choices=["local", "api"], default="local")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    if args.mode == "local":
        path = generate_local(args.prompt, model_id=args.model or "stabilityai/sdxl-turbo")
    else:
        path = generate_hf_api(args.prompt, model_id=args.model or "black-forest-labs/FLUX.1-schnell")

    print(f"Saved: {path}")
