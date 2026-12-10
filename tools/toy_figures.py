"""Draw the Watchtower Net figures used by the book and the slides.

    .venv/bin/python tools/toy_figures.py

Writes book/figures/toy/embeddings.{svg,png}. Numbers come from gpt2_from_scratch/toy.py.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gpt2_from_scratch import toy  # noqa: E402

OUT = ROOT / "book" / "figures" / "toy"
OUT.mkdir(parents=True, exist_ok=True)

# Same role colours as the course map: blue = learned weights (the embedding table is learned).
BLUE, GREY, ORANGE = "#2B6CB0", "#6B7280", "#E8731A"


def embeddings():
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    circle = plt.Circle((0, 0), 5 ** 0.5, fill=False, ls=":", color=GREY, lw=1)
    ax.add_patch(circle)
    for word, (x, y) in toy.EMBED.items():
        ax.annotate("", xy=(x, y), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.6))
        ax.text(x * 1.18, y * 1.18, f"{word}\n[{x}, {y}]", ha="center", va="center", fontsize=10)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.axvline(0, color=GREY, lw=0.6)
    ax.set_xlim(-3.3, 3.3)
    ax.set_ylim(-3.3, 3.3)
    ax.set_aspect("equal")
    ax.set_xlabel("dimension 1  (threat)")
    ax.set_ylabel("dimension 2  (place)")
    ax.set_title("WT-GPT token embeddings (C = 2), all of length $\\sqrt{5}$", fontsize=11)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(OUT / f"embeddings.{ext}", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    embeddings()
    print(f"wrote {OUT.relative_to(ROOT)}/embeddings.svg and .png")
