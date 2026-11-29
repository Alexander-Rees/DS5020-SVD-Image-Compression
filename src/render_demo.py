"""Render the presentation's 24-second rank sweep. Requires the FFmpeg CLI."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from matplotlib.font_manager import FontProperties, findfont
from PIL import Image, ImageDraw, ImageFont

from methods import my_reconstruct, my_svd_power


RANKS = (1, 2, 3, 5, 20, 50)


def font(size, *, bold=False):
    """Use Arial where available, with Matplotlib's bundled sans-serif fallback."""
    weight = "bold" if bold else "normal"
    prop = FontProperties(family=["Arial", "DejaVu Sans"], weight=weight)
    return ImageFont.truetype(findfont(prop), size)


def render_frame(original, reconstruction, rank, energy, rmse, factor_bytes):
    """Draw a fixed-scale comparison and its measurements from this reconstruction."""
    pixels = np.rint(np.clip(reconstruction, 0, 1) * 255).astype("uint8")
    frame = Image.new("RGB", (1280, 560), "#0b182e")
    draw = ImageDraw.Draw(frame)
    for x, label, photo in (
        (32, "Input photograph", original),
        (482, f"Rank {rank} reconstruction", Image.fromarray(pixels)),
    ):
        draw.text((x, 24), label, font=font(28, bold=True), fill="white")
        frame.paste(photo.resize((418, 418)), (x, 80))
    for y, label, value, size, offset in (
        (79, "Retained energy", f"{energy:.2%}", 42, 37),
        (213, "Pixel RMSE", f"{rmse:.4f}", 40, 36),
        (349, "Raw factor bytes", f"{factor_bytes:,}", 40, 36),
    ):
        draw.text((935, y), label, font=font(24), fill="#d4dae6")
        draw.text((935, y + offset), value, font=font(size, bold=True), fill="white")
    draw.text((32, 518), "camera.png   /   512 × 512   /   unit-scale brightness",
              font=font(22), fill="#c6cfde")
    return frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/demo.mp4"))
    output = parser.parse_args().output
    image_path = Path(__file__).resolve().parents[1] / "data" / "camera.png"
    with Image.open(image_path) as source:
        original = source.copy()
    image = np.asarray(original, dtype=float) / 255
    weights, left, right = my_svd_power(image, max(RANKS))
    total_energy = np.sum(image ** 2)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as frames:
        for index, rank in enumerate(RANKS):
            components = (left[:, :rank], weights[:rank], right[:, :rank])
            reconstructed = my_reconstruct(*components)
            energy = np.sum(weights[:rank] ** 2) / total_energy
            rmse = np.sqrt(np.mean((image - reconstructed) ** 2))
            factor_bytes = sum(part.nbytes for part in components)
            frame = render_frame(original, reconstructed, rank, energy, rmse, factor_bytes)
            frame.save(Path(frames) / f"frame{index:02d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", "1/4",
            "-i", str(Path(frames) / "frame%02d.png"), "-vf", "fps=24",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(output),
        ], check=True)


if __name__ == "__main__":
    main()
