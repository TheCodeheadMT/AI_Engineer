"""Render the figures a lesson deck needs into slides/assets/.

    .venv/bin/python tools/slides/prepare_assets.py L22

  map_full.png      the whole course map (title slides)
  map_LNN.png       the lesson's zoomed view, as in the chapter
  map_LNN_panel.png the same view without its header (slides supply their own title)
  embeddings.png    the Watchtower Net embedding table (copied from book/figures/toy)
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "book" / "figures" / "gpt2_map"
OUT = ROOT / "slides" / "assets"
RENDER = Path(__file__).with_name("render_svg.sh")


def render(svg: Path, png: Path, scale: int):
    if png.exists() and png.stat().st_mtime > svg.stat().st_mtime:
        return
    subprocess.run([str(RENDER), str(svg), str(png), str(scale)], check=True)


def crop_header(src: Path, dst: Path):
    """Cut the lesson header (title, focus line, thumbnail) off a zoomed view.

    The header ends at a full-width light-grey divider line; find it and crop just below.
    """
    im = Image.open(src).convert("RGB")
    w, h = im.size
    grey = im.convert("L").load()
    for y in range(int(h * 0.04), int(h * 0.25)):
        row = [grey[x, y] for x in range(0, w, 8)]
        if sum(200 < v < 240 for v in row) > 0.8 * len(row):
            im.crop((0, y + 8, w, h)).save(dst)
            return
    raise SystemExit(f"no header divider found in {src}")


def main(lesson: str):
    OUT.mkdir(parents=True, exist_ok=True)
    render(MAPS / "gpt2_map.svg", OUT / "map_full.png", 2)
    view = OUT / f"map_{lesson}.png"
    render(MAPS / f"{lesson}.svg", view, 3)
    crop_header(view, OUT / f"map_{lesson}_panel.png")
    shutil.copy(ROOT / "book" / "figures" / "toy" / "embeddings.png", OUT / "embeddings.png")
    print(f"assets ready in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "L22")
