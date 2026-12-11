"""Draw the Watchtower Net figures used by the book and the slides.

    .venv/bin/python tools/toy_figures.py

Writes book/figures/toy/embeddings.{svg,png} and projection.{svg,png} (L02, Example 2.4). Numbers come from gpt2_from_scratch/toy.py.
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


def projection():
    """L02, Example 2.4: north = (its part along contact) + (a part at right angles to contact)."""
    a, u = toy.vec("north"), toy.vec("contact")
    p = toy.project("north", "contact")
    fig, ax = plt.subplots(figsize=(5.2, 4.4))

    def arrow(to, start=(0, 0), color=BLUE, ls="-"):
        ax.annotate("", xy=to, xytext=start,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8, ls=ls))

    arrow(u, color=GREY)
    arrow(a)
    arrow(p, color=ORANGE)
    arrow(a, start=p, color=ORANGE, ls="--")
    # right-angle mark at the foot of the projection
    d = [x / toy.norm(u) * 0.18 for x in u]
    n = [-d[1], d[0]]
    ax.plot([p[0] - d[0], p[0] - d[0] + n[0], p[0] + n[0]], [p[1] - d[1], p[1] - d[1] + n[1], p[1] + n[1]],
            color=GREY, lw=0.9)
    ax.text(u[0] + 0.12, u[1] - 0.05, "contact [2, 1]", fontsize=10, va="center")
    ax.text(a[0] - 0.1, a[1] + 0.18, "north [1, 2]", fontsize=10, ha="center")
    ax.text(p[0] + 0.08, p[1] - 0.32, "projection [1.6, 0.8]\n= (4/5) contact", fontsize=9.5, color=ORANGE)
    ax.text(1.35, 1.55, "remainder [-0.6, 1.2]\nat right angles", fontsize=9.5, color=ORANGE)
    ax.axhline(0, color=GREY, lw=0.6)
    ax.axvline(0, color=GREY, lw=0.6)
    ax.set_xlim(-0.4, 3.4)
    ax.set_ylim(-0.4, 2.6)
    ax.set_aspect("equal")
    ax.set_xlabel("dimension 1  (threat)")
    ax.set_ylabel("dimension 2  (place)")
    ax.set_title("Projecting north onto contact", fontsize=11)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(OUT / f"projection.{ext}", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    embeddings()
    projection()
    print(f"wrote {OUT.relative_to(ROOT)}/embeddings and projection (.svg, .png)")
