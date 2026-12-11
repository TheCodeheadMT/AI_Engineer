"""Generate the GPT-2 course map and its per-lesson zoomed views.

The course map is one figure of GPT-2 (124M) that every chapter refers back to.
It has three panels:

    A  The whole model           (tokenizer -> embeddings -> 12 blocks -> LM head)
    B  One Transformer block     (zoom of (4) in panel A)
    C  Causal self-attention     (zoom of (6) in panel B)

Every component has a fixed circled number (1)-(12), with letters for parts of
(6) and (7). Those numbers, the colours, and the notation are the same in every
chapter. Each lesson gets a cropped view of the map with its components
highlighted and everything else faded.

Usage (from the repo root):

    .venv/bin/python tools/gpt2_map.py

Writes:
    book/figures/gpt2_map/gpt2_map.svg      the full map (introduced in L01)
    book/figures/gpt2_map/LNN.svg           one zoomed view per lesson

To change what a lesson highlights, edit LESSONS at the bottom of this file and
re-run. Do not hand-edit the SVGs.
"""

from __future__ import annotations

import html
import pathlib
import re
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "book" / "figures" / "gpt2_map"
LESSON_DIR = ROOT / "book" / "lessons"

W, H = 1240, 1120

SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "'Times New Roman', Times, serif"
MONO = "Menlo, Consolas, 'DejaVu Sans Mono', monospace"

# (fill, stroke) by role. Colour encodes role, never the lesson.
STYLE = {
    "param": ("#DCEBFA", "#2B6CB0"),      # has learned weights
    "op": ("#FFFFFF", "#4A5568"),         # fixed operation, no weights
    "norm": ("#FEF3C7", "#B7791F"),       # LayerNorm (has weights, own colour)
    "data": ("#EDF2F7", "#718096"),       # a tensor
    "attn": ("#F3EEFF", "#6B46C1"),       # attention (container)
    "panel": ("#FBFAFF", "#6B46C1"),      # zoom panel
}
INK = "#1A202C"
MUTED = "#4A5568"
RESID = "#2F855A"
TRAIN = "#C53030"
GEN = "#4A5568"
HILITE = "#DD6B20"

# Human-readable name for each key, used in the per-lesson caption strip.
LABELS = {
    "input_text": "Input text",
    "tokenizer": "① Tokenizer",
    "tok_emb": "② Token embedding",
    "pos_emb": "③ Position embedding",
    "block": "④ Transformer block",
    "ln": "⑤ LayerNorm",
    "attn": "⑥ Causal self-attention",
    "qkv": "⑥a Q, K, V projection",
    "heads": "⑥b/⑥g Split & concat heads",
    "scores": "⑥c Scores",
    "mask": "⑥d Causal mask",
    "attn_softmax": "⑥e Softmax",
    "attn_values": "⑥f Weighted sum",
    "proj": "⑥h Output projection",
    "mlp": "⑦ MLP",
    "mlp_fc": "⑦a Expand",
    "gelu": "⑦b GELU",
    "mlp_proj": "⑦c Project",
    "residual": "⑧ Residual stream",
    "lm_head": "⑨ LM head",
    "softmax_out": "⑩ Softmax",
    "objective": "⑪ Loss / sampling",
    "train_loop": "⑫ Training loop",
    "gen_loop": "Generation loop",
}

# Groups that lessons can name instead of listing every key.
GROUPS = {
    "weights": ["tok_emb", "pos_emb", "qkv", "proj", "mlp_fc", "mlp_proj", "lm_head"],
    "attn_all": ["attn", "qkv", "heads", "scores", "mask", "attn_softmax", "attn_values", "proj"],
    "mlp_all": ["mlp", "mlp_fc", "gelu", "mlp_proj"],
}

# Crop rectangles (x, y, w, h) in map coordinates.
VIEWS = {
    "full": (0, 0, W, H),
    "A": (20, 60, 380, 920),
    "A_top": (20, 180, 380, 330),
    "A_bottom": (20, 700, 380, 270),
    "B": (415, 90, 390, 880),
    "C": (825, 90, 410, 880),
    "AB": (20, 60, 785, 920),
    "BC": (415, 90, 820, 880),
}


# --------------------------------------------------------------------------
# Rich text: *italic math*, `mono`, _{sub}, ^{sup}
# --------------------------------------------------------------------------

def _esc(s: str) -> str:
    return html.escape(s, quote=False)


def rich(s: str, size: float) -> str:
    out: list[str] = []
    italic = mono = False
    buf = ""

    def fam() -> str:
        if mono:
            return f' font-family="{MONO}"'
        if italic:
            return f' font-family="{SERIF}" font-style="italic"'
        return ""

    def flush() -> None:
        nonlocal buf
        if buf:
            out.append(f"<tspan{fam()}>{_esc(buf)}</tspan>")
            buf = ""

    i = 0
    while i < len(s):
        c = s[i]
        if c == "*":
            flush(); italic = not italic; i += 1
        elif c == "`":
            flush(); mono = not mono; i += 1
        elif c in "_^" and i + 1 < len(s) and s[i + 1] == "{":
            flush()
            j = s.index("}", i)
            inner = s[i + 2:j]
            dy = 0.28 * size if c == "_" else -0.38 * size
            # Scripts are upright unless italicised inside with *...*.
            out.append(f'<tspan dy="{dy:.1f}" font-size="{0.72 * size:.1f}">{rich(inner, 0.72 * size)}</tspan>'
                       f'<tspan dy="{-dy:.1f}">​</tspan>')
            i = j + 1
        else:
            buf += c; i += 1
    flush()
    return "".join(out)


# --------------------------------------------------------------------------
# Drawing registry
# --------------------------------------------------------------------------

class Map:
    def __init__(self) -> None:
        self.items: list[tuple[str, str]] = []       # (key, svg)
        self.boxes: dict[str, list[tuple]] = {}      # key -> rects to outline
        self.paths: dict[str, list[str]] = {}        # key -> path d to glow

    def add(self, key: str, svg: str) -> None:
        self.items.append((key, svg))

    # primitives ----------------------------------------------------------
    def text(self, key, x, y, s, size=14, anchor="middle", weight="normal",
             color=INK, rotate=None):
        t = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ""
        self.add(key, f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                      f'font-weight="{weight}" fill="{color}"{t}>{rich(s, size)}</text>')

    def rect(self, key, x, y, w, h, kind="op", rx=7, dash=None, sw=1.6, outline=True):
        fill, stroke = STYLE[kind]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(key, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
                      f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if outline:
            self.boxes.setdefault(key, []).append((x, y, w, h))

    def box(self, key, x, y, w, h, title, sub=None, kind="op", size=14):
        self.rect(key, x, y, w, h, kind)
        cx = x + w / 2
        if sub:
            self.text(key, cx, y + h / 2 - 3, title, size, weight="600")
            self.text(key, cx, y + h / 2 + 14, sub, size - 2, color=MUTED)
        else:
            self.text(key, cx, y + h / 2 + 5, title, size, weight="600")

    def line(self, key, pts, color=MUTED, sw=1.6, arrow=True, dash=None, glow=False):
        d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
        marker = ""
        if arrow:
            marker = {MUTED: "a-gray", RESID: "a-green", TRAIN: "a-red"}.get(color, "a-gray")
            marker = f' marker-end="url(#{marker})"'
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(key, f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"'
                      f' stroke-linejoin="round"{da}{marker}/>')
        if glow:
            self.paths.setdefault(key, []).append(d)

    def plus(self, key, x, y, r=11):
        self.add(key, f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" stroke="{RESID}" stroke-width="2.5"/>'
                      f'<path d="M {x - 6} {y} L {x + 6} {y} M {x} {y - 6} L {x} {y + 6}" '
                      f'stroke="{RESID}" stroke-width="2.5"/>')
        self.boxes.setdefault(key, []).append((x - r, y - r, 2 * r, 2 * r))

    def shape(self, key, x, y, s, anchor="start"):
        """A tensor-shape annotation, always in mono grey."""
        self.add(key, f'<text x="{x}" y="{y}" font-size="12" text-anchor="{anchor}" '
                      f'font-family="{MONO}" fill="{MUTED}">{_esc(s)}</text>')

    # rendering -----------------------------------------------------------
    def body(self, focus: set[str]) -> str:
        """Map content; if focus is non-empty, fade everything else and outline focus."""
        parts = []
        for key, svg in self.items:
            if focus and key not in focus and key != "frame":
                parts.append(f'<g opacity="0.22">{svg}</g>')
            else:
                parts.append(svg)
        for key in sorted(focus):
            for d in self.paths.get(key, []):
                parts.append(f'<path d="{d}" fill="none" stroke="{HILITE}" stroke-width="12" '
                             f'stroke-opacity="0.35" stroke-linecap="round" stroke-linejoin="round"/>')
            for x, y, w, h in self.boxes.get(key, []):
                parts.append(f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 10}" rx="10" '
                             f'fill="none" stroke="{HILITE}" stroke-width="3.5"/>')
        return "\n".join(parts)


DEFS = f"""<defs>
  <marker id="a-gray" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="{MUTED}"/></marker>
  <marker id="a-green" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="{RESID}"/></marker>
  <marker id="a-red" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="{TRAIN}"/></marker>
</defs>"""


# --------------------------------------------------------------------------
# The map itself
# --------------------------------------------------------------------------

def build() -> Map:
    m = Map()
    F = "frame"

    m.add(F, f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFFFFF"/>')
    m.text(F, 20, 36, "GPT-2 (124M): The Course Map", 24, anchor="start", weight="700")
    m.text(F, 20, 60, "Data flows bottom → top.  Every chapter zooms into one part of this figure; "
                      "the numbers ①–⑫ never change.", 14, anchor="start", color=MUTED)

    # ===================== Panel A: the whole model =====================
    m.text(F, 40, 100, "A   The whole model", 17, anchor="start", weight="700")
    cx, x0, bw = 220, 110, 220

    # Input and tokenizer
    m.text("input_text", cx, 945, "“The cat sat on the”", 15, color=INK)
    m.line("flow", [(cx, 928), (cx, 888)])
    m.box("tokenizer", x0, 845, bw, 40, "① Tokenizer (BPE)", "text → token ids", "op")

    # Embeddings
    m.line("flow", [(162, 845), (162, 808)])
    m.shape("flow", 156, 832, "ids (B, T)", anchor="end")
    m.box("tok_emb", x0, 760, 104, 46, "② Token emb.", "*W*_{te}  *V*×*C*", "param", 13)
    m.box("pos_emb", 226, 760, 104, 46, "③ Position emb.", "*W*_{pe}  1024×*C*", "param", 13)
    m.text("pos_emb", 278, 826, "positions 1…*T*", 12, color=MUTED)
    m.line("flow", [(162, 760), (210, 733)])
    m.line("flow", [(278, 760), (230, 733)])
    m.plus("residual", cx, 725)

    # Residual stream up through the stack
    m.line("residual", [(cx, 714), (cx, 684)], RESID, 6, glow=True)
    m.text("residual", cx + 10, 704, "*h*^{(0)}", 14, anchor="start")
    m.shape("residual", cx + 34, 704, "(B, T, C)")

    # Stack of blocks
    for off in (10, 5):
        m.rect("block", x0 + off, 520 - off, bw, 160, "attn", outline=False)
    m.rect("block", x0, 520, bw, 160, "attn")
    m.text("block", cx, 548, "④ Transformer block", 15, weight="700")
    m.text("block", cx, 568, "× *N* = 12 layers", 13, color=MUTED)
    m.text("block", cx, 600, "*h* ← *h* + ⑥ Attn(⑤ LN(*h*))", 13)
    m.text("block", cx, 625, "*h* ← *h* + ⑦ MLP(⑤ LN(*h*))", 13)
    m.text("block", cx, 660, "zoom → panel B", 12, color="#6B46C1")

    m.line("residual", [(cx, 515), (cx, 484)], RESID, 6, glow=True)
    m.text("residual", cx + 10, 506, "*h*^{(12)}", 14, anchor="start")
    m.shape("residual", cx + 44, 506, "(B, T, C)")

    # Head of the model
    m.box("ln", x0, 440, bw, 40, "⑤ LayerNorm  LN_{f}", None, "norm")
    m.line("flow", [(cx, 440), (cx, 413)])
    m.box("lm_head", x0, 365, bw, 46, "⑨ LM head (linear)", "*W*_{te}^{⊤}  *C*×*V*  — tied to ②", "param")
    m.line("flow", [(cx, 365), (cx, 333)])
    m.shape("flow", cx + 8, 354, "logits (B, T, V)")
    m.box("softmax_out", x0, 290, bw, 40, "⑩ Softmax", "*P*(*x*_{*t*+1} | *x*_{≤*t*})", "op")
    m.line("flow", [(cx, 290), (cx, 258)])
    m.shape("flow", cx + 8, 279, "probs (B, T, V)")
    m.rect("objective", x0, 195, bw, 60, "op")
    m.text("objective", cx, 216, "⑪ Next-token objective", 14, weight="600")
    m.text("objective", cx, 234, "train: ℒ = −log *P*(target)", 12, color=MUTED)
    m.text("objective", cx, 250, "generate: sample *x*_{*T*+1}", 12, color=MUTED)

    # Training loop (left, red) and generation loop (left, grey)
    m.line("train_loop", [(x0, 215), (52, 215), (52, 600), (x0 - 2, 600)], TRAIN, 2.2,
           dash="7 5", glow=True)
    m.text("train_loop", 44, 410, "⑫ backprop ∇ℒ → AdamW updates every blue box", 12,
           color=TRAIN, rotate=-90)
    m.line("gen_loop", [(x0, 240), (82, 240), (82, 945), (cx - 92, 945)], GEN, 1.6,
           dash="2 4", glow=True)
    m.text("gen_loop", 76, 820, "append sampled token, repeat", 12, color=GEN, rotate=-90)

    # ===================== Panel B: one block =====================
    bx, by, bw2, bh = 430, 100, 360, 860
    m.rect(F, bx, by, bw2, bh, "panel", rx=12, dash="6 4", outline=False)
    m.text(F, bx + 14, by + 26, "B   ④ Transformer block ℓ  (one of 12)", 16, anchor="start", weight="700")
    m.text(F, bx + 14, by + 50, "*h* ← *h* + Attn(LN_{1}(*h*))", 14, anchor="start")
    m.text(F, bx + 14, by + 70, "*h* ← *h* + MLP(LN_{2}(*h*))", 14, anchor="start")

    # zoom wedge A(4) -> B
    m.add("frame", f'<path d="M 330 520 L {bx} {by} L {bx} {by + bh} L 330 680 Z" '
                   f'fill="#6B46C1" fill-opacity="0.05" stroke="#6B46C1" stroke-opacity="0.35" '
                   f'stroke-dasharray="4 4"/>')

    rx_ = 500                     # residual x
    bcx, bl, bwid = 645, 545, 200  # branch centre, left, width
    m.line("residual", [(rx_, 935), (rx_, 662)], RESID, 6, glow=True)
    m.line("residual", [(rx_, 638), (rx_, 277)], RESID, 6, glow=True)
    m.line("residual", [(rx_, 253), (rx_, 205)], RESID, 6, arrow=True, glow=True)
    m.text("residual", rx_, 950, "*h*^{(ℓ−1)}", 15)
    m.shape("residual", rx_ + 28, 950, "(B, T, C)")
    m.text("residual", rx_, 195, "*h*^{(ℓ)}", 15)
    m.shape("residual", rx_ + 22, 195, "(B, T, C)")
    m.text("residual", 470, 470, "⑧ residual stream", 13, color=RESID, weight="600", rotate=-90)

    # branch 1: LN1 -> attention
    m.line("flow", [(rx_, 900), (bcx, 900), (bcx, 868)])
    m.box("ln", bl, 828, bwid, 38, "⑤ LayerNorm  LN_{1}", None, "norm")
    m.line("flow", [(bcx, 828), (bcx, 803)])
    m.rect("attn", bl, 680, bwid, 120, "attn")
    m.text("attn", bcx, 718, "⑥ Causal multi-head", 15, weight="700")
    m.text("attn", bcx, 738, "self-attention", 15, weight="700")
    m.text("attn", bcx, 762, "*H* = 12 heads, *d*_{k} = 64", 13, color=MUTED)
    m.text("attn", bcx, 786, "zoom → panel C", 12, color="#6B46C1")
    m.line("flow", [(bcx, 680), (bcx, 650), (rx_ + 14, 650)])
    m.shape("flow", bcx + 6, 668, "(B, T, C)")
    m.plus("residual", rx_, 650)

    # branch 2: LN2 -> MLP
    m.line("flow", [(rx_, 612), (bcx, 612), (bcx, 585)])
    m.box("ln", bl, 545, bwid, 38, "⑤ LayerNorm  LN_{2}", None, "norm")
    m.line("flow", [(bcx, 545), (bcx, 527)])
    m.rect("mlp", bl - 10, 300, bwid + 20, 225, "attn")
    m.text("mlp", bcx, 320, "⑦ MLP (feed-forward)", 15, weight="700")
    m.box("mlp_proj", bl + 10, 332, bwid - 20, 40, "⑦c Linear 4*C* → *C*", "*W*_{proj}", "param", 13)
    m.line("flow", [(bcx, 398), (bcx, 374)])
    m.box("gelu", bl + 10, 398, bwid - 20, 34, "⑦b GELU", None, "op", 13)
    m.line("flow", [(bcx, 458), (bcx, 434)])
    m.shape("flow", bcx + 6, 451, "(B, T, 4C)")
    m.box("mlp_fc", bl + 10, 458, bwid - 20, 40, "⑦a Linear *C* → 4*C*", "*W*_{fc}", "param", 13)
    m.line("flow", [(bcx, 525), (bcx, 500)])
    m.line("flow", [(bcx, 300), (bcx, 265), (rx_ + 14, 265)])
    m.plus("residual", rx_, 265)

    # ===================== Panel C: attention =====================
    cx0, cy0, cw, ch = 840, 100, 380, 860
    m.rect(F, cx0, cy0, cw, ch, "panel", rx=12, dash="6 4", outline=False)
    m.text(F, cx0 + 14, cy0 + 26, "C   ⑥ Causal multi-head self-attention", 16, anchor="start", weight="700")
    m.text(F, cx0 + 14, cy0 + 50, "head_{*i*} = softmax(*Q*_{*i*}*K*_{*i*}^{⊤} / √*d*_{k} + *M*) *V*_{*i*}", 14,
           anchor="start")
    m.text(F, cx0 + 14, cy0 + 70, "Attn(*X*) = Concat(head_{1}, …, head_{12}) *W*_{O}", 14, anchor="start")
    m.add("frame", f'<path d="M 745 680 L {cx0} {cy0} L {cx0} {cy0 + ch} L 745 800 Z" '
                   f'fill="#6B46C1" fill-opacity="0.05" stroke="#6B46C1" stroke-opacity="0.35" '
                   f'stroke-dasharray="4 4"/>')
    # the attention panel itself also belongs to "attn" for highlighting
    m.boxes.setdefault("attn", [])

    m.text("flow", 1030, 950, "*X* = LN_{1}(*h*)", 15)
    m.shape("flow", 1090, 950, "(B, T, C)")
    m.line("flow", [(1030, 935), (1030, 910)])
    m.box("qkv", 880, 868, 300, 40, "⑥a Linear  *W*_{Q}, *W*_{K}, *W*_{V}", "each *C*×*C*  (`c_attn`)", "param", 13)

    # Q K V tensors
    for name, x in (("Q", 900), ("K", 995), ("V", 1110)):
        m.line("flow", [(x + 35, 868), (x + 35, 830)])
        m.box("qkv", x, 792, 70, 36, f"*{name}*", None, "data", 16)
    m.shape("qkv", 1040, 852, "each (B,T,C)")

    # per-head region
    for off in (8, 4):
        m.add("heads", f'<rect x="{858 + off}" y="{418 - off}" width="336" height="350" rx="9" '
                       f'fill="none" stroke="#6B46C1" stroke-opacity="0.35" stroke-dasharray="3 3"/>')
    m.rect("heads", 858, 418, 336, 350, "attn", rx=9, dash="3 3", sw=1.2)
    m.text("heads", 868, 758, "⑥b split: *H* = 12 heads", 12, anchor="start", color="#6B46C1", weight="600")
    m.shape("heads", 1186, 758, "(B,H,T,64)", anchor="end")

    m.line("flow", [(935, 792), (935, 734)])
    m.line("flow", [(1030, 792), (1030, 734)])
    m.box("scores", 870, 694, 180, 38, "⑥c *S* = *QK*^{⊤} / √*d*_{k}", None, "op", 13)
    m.shape("scores", 1058, 718, "(B,H,T,T)")
    m.line("flow", [(960, 694), (960, 654)])
    m.box("mask", 870, 614, 180, 38, "⑥d  *S* + *M*  (causal mask)", None, "op", 13)
    # mask icon: lower triangle kept, upper triangle = -inf
    n, s, ix, iy = 5, 8, 1062, 612
    cells = []
    for r in range(n):
        for c in range(n):
            keep = c <= r
            fill = "#6B46C1" if keep else "#FFFFFF"
            cells.append(f'<rect x="{ix + c * s}" y="{iy + r * s}" width="{s}" height="{s}" '
                         f'fill="{fill}" fill-opacity="{0.75 if keep else 1}" stroke="#A0AEC0" stroke-width="0.6"/>')
    m.add("mask", "".join(cells))
    m.text("mask", ix + n * s / 2, iy + n * s + 12, "−∞ above", 10, color=MUTED)
    m.boxes["mask"].append((ix, iy, n * s, n * s))
    m.line("flow", [(960, 614), (960, 574)])
    m.box("attn_softmax", 870, 534, 180, 38, "⑥e softmax (rows) → *A*", None, "op", 13)
    m.shape("attn_softmax", 1058, 558, "(B,H,T,T)")
    m.line("flow", [(960, 534), (960, 486)])
    m.line("flow", [(1145, 792), (1145, 486)])
    m.box("attn_values", 880, 446, 300, 38, "⑥f  *Y* = *AV*", None, "op", 14)

    m.line("flow", [(1030, 446), (1030, 384)])
    m.shape("flow", 1038, 410, "(B,H,T,64)")
    m.box("heads", 880, 346, 300, 36, "⑥g concat heads", None, "op", 13)
    m.line("flow", [(1030, 346), (1030, 318)])
    m.shape("flow", 1038, 336, "(B,T,C)")
    m.box("proj", 880, 276, 300, 40, "⑥h Linear  *W*_{O}", "*C*×*C*  (`c_proj`)", "param", 13)
    m.line("flow", [(1030, 276), (1030, 222)])
    m.text("flow", 1030, 212, "to ⊕ on the residual stream ⑧", 13, color=RESID)
    m.shape("flow", 1038, 248, "(B,T,C)")

    # ===================== Legend =====================
    ly = 1000
    m.add(F, f'<line x1="20" y1="{ly - 22}" x2="{W - 20}" y2="{ly - 22}" stroke="#E2E8F0"/>')
    items = [
        ("param", "learned weights"),
        ("op", "operation, no weights"),
        ("norm", "LayerNorm"),
        ("data", "tensor"),
    ]
    x = 30
    for kind, label in items:
        f, s_ = STYLE[kind]
        m.add(F, f'<rect x="{x}" y="{ly - 12}" width="26" height="16" rx="4" fill="{f}" stroke="{s_}" stroke-width="1.6"/>')
        m.text(F, x + 34, ly + 1, label, 13, anchor="start")
        x += 46 + len(label) * 7.2
    m.add(F, f'<line x1="{x}" y1="{ly - 4}" x2="{x + 30}" y2="{ly - 4}" stroke="{RESID}" stroke-width="6"/>')
    m.text(F, x + 38, ly + 1, "⑧ residual stream", 13, anchor="start"); x += 170
    m.add(F, f'<line x1="{x}" y1="{ly - 4}" x2="{x + 30}" y2="{ly - 4}" stroke="{TRAIN}" stroke-width="2.2" stroke-dasharray="7 5"/>')
    m.text(F, x + 38, ly + 1, "⑫ training", 13, anchor="start"); x += 125
    m.add(F, f'<line x1="{x}" y1="{ly - 4}" x2="{x + 30}" y2="{ly - 4}" stroke="{GEN}" stroke-width="1.6" stroke-dasharray="2 4"/>')
    m.text(F, x + 38, ly + 1, "generation", 13, anchor="start"); x += 125
    m.add(F, f'<text x="{x}" y="{ly + 1}" font-size="12" font-family="{MONO}" fill="{MUTED}">(B, T, C)</text>')
    m.text(F, x + 76, ly + 1, "tensor shape", 13, anchor="start")

    m.text(F, 30, ly + 34,
           "*B* batch · *T* tokens (≤ 1024) · *C* = 768 · *H* = 12 heads · *d*_{k} = *C*/*H* = 64 · "
           "*V* = 50,257 · *N* = 12 layers · 124M parameters", 14, anchor="start")
    m.text(F, 30, ly + 60,
           "① ② … fixed component numbers · letters (⑥a–⑥h, ⑦a–⑦c) mark parts of a component · "
           "orange outline = this lesson's focus", 13, anchor="start", color=MUTED)
    m.text(F, 30, ly + 84,
           "Notation follows Radford et al. (2019) and the GPT-2 source code; "
           "names in code font (`c_attn`, `c_proj`) are the keys in OpenAI's checkpoint.",
           12, anchor="start", color=MUTED)
    return m


# --------------------------------------------------------------------------
# Per-lesson views
# --------------------------------------------------------------------------

# lesson -> (view, focus keys/groups, one-line "why here")
LESSONS: dict[int, tuple[str, list[str], str]] = {
    1: ("full", ["softmax_out", "objective"], "The whole model we will build. Its job: a probability distribution over the next token."),
    2: ("full", ["tok_emb", "pos_emb", "scores"], "Tokens become vectors; attention compares them with dot products."),
    3: ("full", ["weights"], "Every blue box is a matrix multiply; shapes are written beside every arrow."),
    4: ("A", ["objective", "train_loop"], "Gradients of the loss flow back through every component."),
    5: ("A_top", ["softmax_out", "objective"], "The model's output is a probability distribution; the loss is cross-entropy."),
    6: ("A", ["objective", "train_loop"], "Gradient descent is the training loop ⑫."),
    7: ("A", ["train_loop"], "Backpropagation through the computational graph of the whole model."),
    8: ("full", ["weights", "train_loop"], "PyTorch tensors and autograd: the machinery under every box."),
    9: ("full", [], "Module 1 review."),
    10: ("full", [], "GR1."),
    11: ("A_top", ["softmax_out", "objective"], "An n-gram model estimates the same next-token probability ⑩."),
    12: ("A", ["tok_emb", "lm_head", "softmax_out", "objective"], "A bigram model is embedding → LM head → softmax with nothing in between."),
    13: ("AB", ["tok_emb", "mlp_all"], "Learned embeddings ② and the MLP ⑦."),
    14: ("B", ["mlp_all"], "Activations and initialization inside the MLP ⑦."),
    15: ("B", ["ln", "residual"], "LayerNorm ⑤ and the residual stream ⑧ keep deep networks trainable."),
    16: ("A", ["objective", "train_loop"], "Training loss vs. validation loss."),
    17: ("A_bottom", ["input_text", "tokenizer"], "Byte Pair Encoding turns text into token ids."),
    18: ("AB", ["block", "attn"], "Recurrence is what attention ⑥ replaces."),
    19: ("full", [], "Module 2 review."),
    20: ("full", [], "GR2."),
    21: ("C", ["qkv", "scores", "attn_softmax", "attn_values"], "Scaled dot-product attention: queries, keys, values."),
    22: ("C", ["scores", "mask", "attn_softmax", "attn_values"], "The causal mask ⑥d stops each token seeing the future."),
    23: ("C", ["qkv", "heads", "proj"], "Splitting into 12 heads and merging them back."),
    24: ("A_bottom", ["pos_emb"], "Learned position embeddings ③."),
    25: ("B", ["block", "ln", "attn", "mlp", "residual"], "Assembling the block around the residual stream."),
    26: ("A", ["block", "ln", "lm_head", "tok_emb"], "GPT-2's choices: pre-LayerNorm, final LN_f, tied embeddings."),
    27: ("full", ["weights", "ln"], "Every box gets real weights from OpenAI's checkpoint."),
    28: ("A_top", ["softmax_out", "objective", "gen_loop"], "Decoding: turning probabilities into text."),
    29: ("A", ["train_loop"], "AdamW and the learning-rate schedule."),
    30: ("full", [], "Module 3 review."),
    31: ("full", [], "GR3."),
    32: ("A_bottom", ["input_text", "tokenizer"], "Where the training text comes from."),
    33: ("full", ["weights"], "Matrix multiplies dominate FLOPs; precision changes how they run."),
    34: ("C", ["scores", "mask", "attn_softmax", "attn_values"], "FlashAttention fuses ⑥c–⑥f into one kernel."),
    35: ("full", ["block"], "How loss scales with N layers, width C, and data."),
    36: ("full", ["train_loop", "objective"], "Pretraining our GPT-2."),
    37: ("A_top", ["softmax_out", "objective"], "Evaluating the model's predictions."),
    38: ("full", ["train_loop", "lm_head"], "Fine-tuning reuses the training loop on new data."),
    39: ("BC", ["residual", "attn_all"], "Reading attention patterns and the residual stream."),
    40: ("full", [], "Capstone workshop."),
    41: ("full", [], "Capstone presentations."),
}


def expand(keys: list[str]) -> set[str]:
    out: set[str] = set()
    for k in keys:
        out.update(GROUPS.get(k, [k]))
    return out


def lesson_title(n: int) -> str:
    for p in sorted((LESSON_DIR / f"{n:02d}").glob("*.md")):
        for line in p.read_text().splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return f"L{n:02d}"


def svg_doc(w: float, h: float, inner: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'width="{w:g}" height="{h:g}" font-family="{SANS}" role="img">\n'
            f'<title>{_esc(title)}</title>\n{DEFS}\n{inner}\n</svg>\n')


def render_full(m: Map) -> str:
    return svg_doc(W, H, m.body(set()), "GPT-2 (124M) course map")


def render_lesson(m: Map, n: int) -> str:
    view, keys, why = LESSONS[n]
    focus = expand(keys)
    vx, vy, vw, vh = VIEWS[view]
    out_w = max(vw, 640)
    head_h = 118
    title = lesson_title(n)

    head = [f'<rect x="0" y="0" width="{out_w}" height="{head_h + vh}" fill="#FFFFFF"/>']
    thumb_w = 0
    if view != "full":
        # locator thumbnail of the whole map, with the crop marked
        th = 96
        thumb_w = th * W / H
        tx = out_w - thumb_w - 12
        head.append(f'<svg x="{tx:.1f}" y="10" width="{thumb_w:.1f}" height="{th}" viewBox="0 0 {W} {H}">'
                    f'{m.body(set())}'
                    f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{HILITE}" fill-opacity="0.12" '
                    f'stroke="{HILITE}" stroke-width="14"/></svg>')
        head.append(f'<rect x="{tx:.1f}" y="10" width="{thumb_w:.1f}" height="{th}" fill="none" stroke="#CBD5E0"/>')

    wrap = int((out_w - thumb_w - 40) / 9.6)
    lines = textwrap.wrap(title, wrap)[:2]
    y = 30
    for ln_ in lines:
        head.append(f'<text x="16" y="{y}" font-size="18" font-weight="700" fill="{INK}">{_esc(ln_)}</text>')
        y += 22
    on_map = " · ".join(LABELS[k] for k in LABELS if k in focus) or "The whole map"
    for ln_ in textwrap.wrap("On the map: " + on_map, int((out_w - thumb_w - 40) / 7.4))[:2]:
        head.append(f'<text x="16" y="{y + 4}" font-size="13.5" fill="{HILITE}" font-weight="600">{rich(ln_, 13.5)}</text>')
        y += 18
    for ln_ in textwrap.wrap(why, int((out_w - thumb_w - 40) / 7.0))[:2]:
        head.append(f'<text x="16" y="{y + 6}" font-size="13" fill="{MUTED}">{rich(ln_, 13)}</text>')
        y += 17
    head.append(f'<line x1="0" y1="{head_h - 4}" x2="{out_w}" y2="{head_h - 4}" stroke="#E2E8F0"/>')

    ox = (out_w - vw) / 2
    body = (f'<svg x="{ox:g}" y="{head_h}" width="{vw}" height="{vh}" viewBox="{vx} {vy} {vw} {vh}">'
            f'{m.body(focus)}</svg>')
    return svg_doc(out_w, head_h + vh, "\n".join(head) + "\n" + body, f"L{n:02d} on the GPT-2 course map")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m = build()
    (OUT / "gpt2_map.svg").write_text(render_full(m))
    for n in LESSONS:
        (OUT / f"L{n:02d}.svg").write_text(render_lesson(m, n))
    print(f"wrote {1 + len(LESSONS)} figures to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
