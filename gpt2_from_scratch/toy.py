"""The Watchtower Net: the course-wide toy problem environment.

Every hand-computed example in the course (chapters, slides, worksheets, quizzes)
uses these exact numbers, so a student meets the same tokens, vectors and weights
from L01 to L41 and can check any slide against this file.

Story: Observation Post WATCHTOWER sends short radio spot reports to the TOC.
Our "language" is that radio traffic, and our "GPT-2" is WT-GPT, a model small
enough to run by hand that predicts the next radio word.

Design choices that make it useful for teaching:
  * Every embedding has length sqrt(5), so cosine similarity = dot product / 5.
  * C = 2, so every embedding can be drawn on the board.
  * Bigram statistics are ambiguous after a sector word ("north", "south"):
    the next word is "armor" if the report began with "contact" and "over" if it
    began with "clear". A bigram model cannot know that; attention can (L22).
  * <eot> is the last id, as GPT-2's <|endoftext|> is the last id (50256).

The `TOY_LESSONS` table at the bottom records which lesson introduces which part.
"""
from collections import Counter

# ---------------------------------------------------------------------------
# ① Tokenizer: vocabulary (V = 7)
# ---------------------------------------------------------------------------
VOCAB = ["contact", "clear", "north", "south", "armor", "over", "<eot>"]
STOI = {w: i for i, w in enumerate(VOCAB)}
EOT = STOI["<eot>"]  # 6, the last id, like GPT-2's 50256


def encode(text: str) -> list[int]:
    """Word-level tokenizer: 'contact north armor over' -> [0, 2, 4, 5]."""
    return [STOI[w] for w in text.split()]


def decode(ids: list[int]) -> str:
    return " ".join(VOCAB[i] for i in ids)


# ---------------------------------------------------------------------------
# The Watchtower log: the training corpus (6 transmissions)
# ---------------------------------------------------------------------------
LOG = [
    "contact north armor over",
    "contact south armor over",
    "contact north armor over",
    "clear north over",
    "clear south over",
    "contact north armor over",
]


def corpus_ids() -> list[int]:
    """The log as one token stream, each transmission preceded by <eot> (as GPT-2 separates documents)."""
    ids = []
    for line in LOG:
        ids.append(EOT)
        ids.extend(encode(line))
    ids.append(EOT)
    return ids


def bigram_counts() -> Counter:
    """Counter of (previous id, next id) pairs over the corpus stream."""
    ids = corpus_ids()
    return Counter(zip(ids[:-1], ids[1:]))


def bigram_prob(prev: str, nxt: str) -> float:
    """P(next | prev) estimated by counting (L11)."""
    counts = bigram_counts()
    p = STOI[prev]
    total = sum(c for (a, _), c in counts.items() if a == p)
    return counts[(p, STOI[nxt])] / total


# ---------------------------------------------------------------------------
# L01: next-word distributions, the chain rule, and sampling, all by counting
# the log. `order=None` conditions on the whole transmission so far; `order=k`
# looks only k words back (order=1 is the bigram model of L11). The start of a
# transmission counts as the word <eot>, as in the token stream.
# ---------------------------------------------------------------------------
def next_word_dist(context: str = "", order: int | None = None) -> dict[str, float]:
    """P(next word | context) estimated by counting the log (L01, Example 1.1)."""
    ctx = ["<eot>"] + context.split()
    counts: Counter = Counter()
    for line in LOG:
        words = line.split() + ["<eot>"]
        for i, w in enumerate(words):
            hist = ["<eot>"] + words[:i]
            if (hist == ctx) if order is None else (hist[-order:] == ctx[-order:]):
                counts[w] += 1
    total = sum(counts.values())
    return {w: counts[w] / total for w in VOCAB if counts[w]} if total else {}


def sequence_prob(text: str, order: int | None = None) -> float:
    """Chain rule: P(w_1..w_n <eot>) = prod_t P(w_t | w_<t) (L01, Examples 1.2 and 1.3)."""
    words = text.split() + ["<eot>"]
    p = 1.0
    for i, w in enumerate(words):
        p *= next_word_dist(" ".join(words[:i]), order).get(w, 0.0)
    return p


def sample(draws: list[float], order: int | None = None) -> str:
    """Generate one transmission from given uniform draws u in [0, 1) (L01, Example 1.4).

    Each word is chosen by the inverse CDF: walk the vocabulary in id order and
    stop at the first word whose cumulative probability exceeds u.
    """
    words: list[str] = []
    for u in draws:
        dist = next_word_dist(" ".join(words), order)
        cum = 0.0
        for w in VOCAB:
            cum += dist.get(w, 0.0)
            if u < cum:
                break
        if w == "<eot>":
            break
        words.append(w)
    return " ".join(words)


def greedy(order: int | None = None) -> str:
    """Always take the most likely next word (ties go to the lower id)."""
    words: list[str] = []
    while True:
        dist = next_word_dist(" ".join(words), order)
        w = max(VOCAB, key=lambda v: (dist.get(v, 0.0), -STOI[v]))
        if w == "<eot>":
            return " ".join(words)
        words.append(w)


# ---------------------------------------------------------------------------
# WT-GPT configuration, side by side with GPT-2 (124M)
# ---------------------------------------------------------------------------
CONFIG = {
    #               WT-GPT  GPT-2 (124M)
    "vocab_size": (7, 50257),
    "block_size": (4, 1024),  # T, the context length
    "n_embd": (2, 768),  # C
    "n_head": (2, 12),
    "head_size": (1, 64),  # hs = C / n_head
    "n_layer": (1, 12),
}

# ---------------------------------------------------------------------------
# ② Token embedding table E (V x C). Dimension 1 ~ "threat", dimension 2 ~ "place".
# All rows have length sqrt(5); the points lie on one circle.
# ---------------------------------------------------------------------------
EMBED = {
    "contact": [2, 1],
    "clear": [-2, 1],
    "north": [1, 2],
    "south": [-1, 2],
    "armor": [2, -1],
    "over": [1, -2],
    "<eot>": [-1, -2],
}

# ---------------------------------------------------------------------------
# L02: vectors, dot products, cosine similarity and projection on the table
# above. Plain lists, so every value can be checked against a hand calculation.
# ---------------------------------------------------------------------------
def vec(x) -> list[float]:
    """A word's embedding, or a vector given directly."""
    return list(EMBED[x]) if isinstance(x, str) else list(x)


def dot(a, b) -> float:
    """Dot product a . b = sum of a_i * b_i (L02, Example 2.2)."""
    return sum(x * y for x, y in zip(vec(a), vec(b)))


def norm(a) -> float:
    """Length ||a|| = sqrt(a . a) (L02, Example 2.1)."""
    return dot(a, a) ** 0.5


def cosine(a, b) -> float:
    """Cosine similarity a . b / (||a|| ||b||) (L02, Example 2.3)."""
    return dot(a, b) / (norm(a) * norm(b))


def project(a, onto) -> list[float]:
    """Projection of a onto the direction of `onto`: (a . u / u . u) u (L02, Example 2.4)."""
    u = vec(onto)
    c = dot(a, u) / dot(u, u)
    return [c * x for x in u]


def nearest(word: str) -> list[tuple[str, float]]:
    """The other words ranked by cosine similarity to `word`, most similar first."""
    return sorted(((w, cosine(word, w)) for w in VOCAB if w != word), key=lambda p: (-p[1], STOI[p[0]]))


# ---------------------------------------------------------------------------
# L03: matrices, tensors and shapes, as nested lists so that every entry can
# be checked by hand. A matrix is a list of rows; a (B, T, C) tensor is a list
# of B matrices, each T x C.
# ---------------------------------------------------------------------------
ROT90 = [[0, -1], [1, 0]]  # a quarter turn counter-clockwise (L03, Example 3.1)
STRETCH = [[2, 0], [0, 1]]  # doubles the threat coordinate (L03, Example 3.2)
# Head 1's three weight vectors (below) side by side as the columns of one C x 3
# matrix, the way GPT-2 stores W_Q, W_K, W_V in one layer c_attn (L03, Example 3.2).
W_QKV1 = [[0.0, 1.0, 1.0], [0.5, 0.0, 0.0]]


def shape(t) -> tuple:
    """Shape of a nested list: (T, C) for a matrix, (B, T, C) for a batch."""
    return (len(t),) + shape(t[0]) if isinstance(t, list) else ()


def matvec(A, x) -> list[float]:
    """A x: one dot product of each row of A with x (L03, Example 3.1)."""
    return [dot(row, x) for row in A]


def transpose(A) -> list[list[float]]:
    """A^T: rows become columns (L03, Example 3.3)."""
    return [list(col) for col in zip(*A)]


def matmul(A, B) -> list[list[float]]:
    """A B: entry (i, j) is row i of A dot column j of B. Needs cols(A) = rows(B)."""
    if len(A[0]) != len(B):
        raise ValueError(f"shapes {shape(A)} and {shape(B)} do not fit")
    cols = transpose(B)
    return [[dot(row, col) for col in cols] for row in A]


def embed(text: str) -> list[list[float]]:
    """The T x C matrix X of a transmission: one embedding row per word."""
    return [vec(w) for w in text.split()]


def batch(texts: list[str]) -> list[list[list[float]]]:
    """Stack B transmissions of the same length into a (B, T, C) tensor (L03, Example 3.4)."""
    return [embed(t) for t in texts]


def batched_matmul(X, W) -> list:
    """(B, T, C) @ (C, D) -> (B, T, D): the same W applied to every row of every sequence."""
    return [matmul(M, W) for M in X]


def center(X) -> list:
    """Subtract each token's mean over C: (B, T, C) minus a broadcast (B, T, 1) (L03, Example 3.4)."""
    return [[[x - sum(row) / len(row) for x in row] for row in M] for M in X]


def matmul_cost(*dims: int) -> int:
    """Multiply-adds for (..., n) @ (n, d): the product of all the sizes (L03, Example 3.5)."""
    out = 1
    for d in dims:
        out *= d
    return out


# ---------------------------------------------------------------------------
# ⑥ Attention head 1 of WT-GPT (head size 1, so the scale sqrt(hs) = 1).
#   query = half the "place" coordinate:  a sector word asks "was there a threat?"
#   key   = the "threat" coordinate:      every word advertises its threat level
#   value = the "threat" coordinate:      and passes that threat level on
# Head 2 is introduced in L23 (multi-head attention).
# ---------------------------------------------------------------------------
HEAD1 = {
    "w_q": [0.0, 0.5],
    "w_k": [1.0, 0.0],
    "w_v": [1.0, 0.0],
}

TOY_LESSONS = {
    "L01": "Vocabulary, the log; next-word distributions, the chain rule, and sampling by counting",
    "L02": "Embedding table: norms, dot products, cosine similarity (= dot / 5), projection, orthogonal and opposite words",
    "L03": "Matrices and shapes: the quarter-turn map, head 1 as one (C, 3) matrix, X X^T and q k^T, a batch of transmissions as a (B, T, C) tensor",
    "L05": "Entropy and cross-entropy of the next-word distribution",
    "L11": "Bigram counts from the log; the north -> ? ambiguity",
    "L12": "The bigram model as a 7 x 7 learned table",
    "L22": "Head 1: causal self-attention resolves the north -> ? ambiguity",
    "L23": "Head 2 and concatenation: 2 heads x size 1 = C",
}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def running_average(text: str):
    """The averaging trick (L22, Example 22.1): y_t = mean of x_1..x_t, as plain lists."""
    xs = [EMBED[w] for w in text.split()]
    return [[sum(x[d] for x in xs[: t + 1]) / (t + 1) for d in range(2)] for t in range(len(xs))]


def head1(text: str, causal: bool = True):
    """Run head 1 on a short transmission.

    Returns (q, k, v, scores, weights, y) as plain Python lists so the numbers
    can be compared with hand calculations. scores[t][s] = q_t * k_s (scale 1).
    """
    import math

    xs = [EMBED[w] for w in text.split()]
    q = [_dot(x, HEAD1["w_q"]) for x in xs]
    k = [_dot(x, HEAD1["w_k"]) for x in xs]
    v = [_dot(x, HEAD1["w_v"]) for x in xs]
    T = len(xs)
    scores = [[q[t] * k[s] for s in range(T)] for t in range(T)]
    weights, y = [], []
    for t in range(T):
        row = [scores[t][s] if (s <= t or not causal) else -math.inf for s in range(T)]
        m = max(row)
        e = [math.exp(r - m) for r in row]
        z = sum(e)
        w = [x / z for x in e]
        weights.append(w)
        y.append(sum(w[s] * v[s] for s in range(T)))
    return q, k, v, scores, weights, y
