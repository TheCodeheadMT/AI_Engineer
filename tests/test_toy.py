"""Pin every Watchtower Net number that appears in the book, slides and worksheets.

If one of these fails, a slide or chapter is now quoting a wrong number.
"""
import math

import pytest

from gpt2_from_scratch import toy


def test_vocab_and_tokenizer():
    assert len(toy.VOCAB) == 7 and toy.EOT == 6
    assert toy.encode("contact north armor over") == [0, 2, 4, 5]
    assert toy.decode([1, 3, 5]) == "clear south over"


def test_embeddings_all_length_sqrt5():
    for vec in toy.EMBED.values():
        assert math.isclose(math.hypot(*vec), math.sqrt(5))


def test_config_heads_tile_width():
    for i in (0, 1):  # WT-GPT and GPT-2
        assert toy.CONFIG["n_head"][i] * toy.CONFIG["head_size"][i] == toy.CONFIG["n_embd"][i]


@pytest.mark.parametrize(
    "prev, nxt, p",
    [("<eot>", "contact", 4 / 6), ("contact", "north", 3 / 4), ("north", "armor", 3 / 4),
     ("clear", "north", 1 / 2), ("armor", "over", 1.0)],
)
def test_bigram_probabilities(prev, nxt, p):
    assert math.isclose(toy.bigram_prob(prev, nxt), p)


def test_head1_contact_north_armor_l22():
    q, k, v, S, W, y = toy.head1("contact north armor")
    assert q == [0.5, 1.0, -0.5] and k == v == [2.0, 1.0, 2.0]
    assert S[1] == [2.0, 1.0, 2.0]
    assert [round(w, 3) for w in W[1]] == [0.731, 0.269, 0.0]
    assert [round(w, 3) for w in W[2]] == [0.274, 0.452, 0.274]
    assert [round(x, 3) for x in y] == [2.0, 1.731, 1.548]


def test_head1_clear_north_over_l22():
    *_, W, y = toy.head1("clear north over")
    assert [round(w, 3) for w in W[1]] == [0.047, 0.953, 0.0]
    assert round(y[1], 3) == 0.858


def test_head1_leakage_l22():
    *_, W, _ = toy.head1("contact north armor", causal=False)
    # Without the mask, "north" puts 42% of its attention on "armor", the word it must predict.
    assert [round(w, 3) for w in W[1]] == [0.422, 0.155, 0.422]


def test_head1_matches_course_attention_module():
    import torch

    from gpt2_from_scratch.attention import causal_attention

    q, k, v, *_ , y = toy.head1("contact north armor")
    t = lambda a: torch.tensor(a).view(1, 3, 1)  # (B, T, hs)
    y_mod = causal_attention(t(q), t(k), t(v))  # hs = 1, so scale is 1
    assert torch.allclose(y_mod.view(-1), torch.tensor(y), atol=1e-6)


# ---------------------------------------------------------------------------
# L22 chapter, Examples page, worksheet and Quiz 5 (see ALIGNMENT.md)
# ---------------------------------------------------------------------------
r3 = lambda xs: [round(x, 3) for x in xs]


def test_running_average_l22():
    # Chapter Example 22.1 and slide 4
    assert [r3(y) for y in toy.running_average("contact north armor")] == [[2.0, 1.0], [1.5, 1.5], [1.667, 0.667]]
    # Examples page problem 1
    assert toy.running_average("contact north armor over")[3] == [1.5, 0.0]
    # Worksheet problem 1
    assert [r3(y) for y in toy.running_average("clear south over")] == [[-2.0, 1.0], [-1.5, 1.5], [-0.667, 0.333]]


def test_leakage_future_word_changes_output_l22():
    # Chapter Example 22.3: unmasked y2 depends on the third word; masked y2 does not
    *_, y_armor = toy.head1("contact north armor", causal=False)
    *_, W_over, y_over = toy.head1("contact north over", causal=False)
    assert round(y_armor[1], 3) == 1.845 and round(y_over[1], 3) == 1.576
    assert r3(W_over[1]) == [0.576, 0.212, 0.212]
    assert round(toy.head1("contact north over")[-1][1], 3) == 1.731


def test_clear_south_over_l22():
    # Examples page problems 2, 3 and 8
    q, k, v, S, W, y = toy.head1("clear south over")
    assert q == [0.5, 1.0, -1.0] and k == v == [-2.0, -1.0, 1.0]
    assert S[1] == [-2.0, -1.0, 1.0]
    assert r3(W[1]) == [0.269, 0.731, 0.0] and r3(W[2]) == [0.705, 0.259, 0.035]
    assert r3(y) == [-2.0, -1.269, -1.635]
    # Problem 3: softmax first, then multiply by the mask
    e = [math.exp(x) for x in S[1]]
    bad = [x / sum(e) for x in e][:2]
    assert r3(bad) == [0.042, 0.114] and round(sum(bad), 3) == 0.156


def test_worksheet_problem2_l22():
    _, _, _, S, W, _ = toy.head1("clear north over <eot>")
    assert S == [[-1.0, 0.5, 0.5, -0.5], [-2.0, 1.0, 1.0, -1.0], [2.0, -1.0, -1.0, 1.0], [2.0, -1.0, -1.0, 1.0]]
    assert [r3(w) for w in W] == [[1.0, 0.0, 0.0, 0.0], [0.047, 0.953, 0.0, 0.0],
                                  [0.909, 0.045, 0.045, 0.0], [0.681, 0.034, 0.034, 0.251]]


def test_worksheet_problem3_l22():
    q, k, v, S, W, y = toy.head1("contact south armor")
    assert q == [0.5, 1.0, -0.5] and k == v == [2.0, -1.0, 2.0]
    assert S == [[1.0, -0.5, 1.0], [2.0, -1.0, 2.0], [-1.0, 0.5, -1.0]]
    assert r3(W[1]) == [0.953, 0.047, 0.0] and r3(W[2]) == [0.154, 0.691, 0.154]
    assert r3(y) == [2.0, 1.858, -0.074]
    *_, W_leak, _ = toy.head1("contact south armor", causal=False)
    assert r3(W_leak[1]) == [0.488, 0.024, 0.488]


def test_quiz5_items_l22():
    *_, W, y = toy.head1("north contact over")
    assert r3(W[1]) == [0.378, 0.622, 0.0] and round(y[1], 3) == 1.622
    # causality: y2 is the same whatever the third word is
    assert round(toy.head1("clear north armor")[-1][1], 3) == 0.858



# --- L01: next-word distributions, chain rule, sampling ------------------------

def _r(d):
    return {k: round(v, 3) for k, v in d.items()}


def test_next_word_dist_l01_example_1_1():
    assert _r(toy.next_word_dist("")) == {"contact": 0.667, "clear": 0.333}
    assert _r(toy.next_word_dist("contact")) == {"north": 0.75, "south": 0.25}
    assert toy.next_word_dist("contact north") == {"armor": 1.0}
    assert toy.next_word_dist("clear north") == {"over": 1.0}
    assert toy.next_word_dist("north", order=1) == {"armor": 0.75, "over": 0.25}
    assert toy.next_word_dist("contact north", order=1) == {"armor": 0.75, "over": 0.25}
    assert toy.next_word_dist("clear", order=1) == {"north": 0.5, "south": 0.5}
    assert toy.next_word_dist("contact north armor over") == {"<eot>": 1.0}


def test_order1_matches_bigram_counts():
    for prev in ("contact", "clear", "north", "south", "armor"):
        for nxt, p in toy.next_word_dist(prev, order=1).items():
            assert math.isclose(p, toy.bigram_prob(prev, nxt))


def test_chain_rule_l01_examples_1_2_1_3():
    F = __import__("fractions").Fraction
    full = lambda s: F(toy.sequence_prob(s)).limit_denominator(100)
    big = lambda s: F(toy.sequence_prob(s, order=1)).limit_denominator(100)
    # Full history reproduces the log's frequencies.
    assert full("contact north armor over") == F(1, 2)
    assert full("contact south armor over") == F(1, 6)
    assert full("clear north over") == F(1, 6)
    assert full("clear south over") == F(1, 6)
    assert full("clear north armor over") == 0
    # One word back (bigram).
    assert big("contact north armor over") == F(3, 8)
    assert big("clear north over") == F(1, 24)
    assert big("clear north armor over") == F(1, 8)
    assert big("contact north over") == F(1, 8)
    real = ["contact north armor over", "contact south armor over", "clear north over", "clear south over"]
    fake = ["clear north armor over", "clear south armor over", "contact north over", "contact south over"]
    assert sum(F(toy.sequence_prob(s, 1)).limit_denominator(100) for s in real) == F(7, 12)
    assert sum(F(toy.sequence_prob(s, 1)).limit_denominator(100) for s in fake) == F(5, 12)


def test_sampling_l01_example_1_4():
    draws = [0.80, 0.30, 0.50, 0.50, 0.50]
    assert toy.sample(draws) == "clear north over"
    assert toy.sample(draws, order=1) == "clear north armor over"  # a false report
    assert toy.greedy() == "contact north armor over"
    assert toy.greedy(order=1) == "contact north armor over"


def test_gpt2_sequence_count_l01_example_1_5():
    assert round(1024 * math.log10(50257)) == 4814
    assert 7 ** 4 == 2401


def test_l01_practice_and_worksheet_values():
    F = __import__("fractions").Fraction
    fr = lambda x: F(x).limit_denominator(100)
    # Examples page P2 / worksheet 1
    assert toy.next_word_dist("clear") == {"north": 0.5, "south": 0.5}
    assert toy.next_word_dist("south", order=1) == {"armor": 0.5, "over": 0.5}
    assert toy.next_word_dist("contact south") == {"armor": 1.0}
    assert toy.next_word_dist("clear south") == {"over": 1.0}
    # P3, P4 / worksheet 2
    assert fr(toy.sequence_prob("clear south over")) == F(1, 6)
    assert fr(toy.sequence_prob("clear south over", order=1)) == F(1, 12)
    assert fr(toy.sequence_prob("clear south armor over", order=1)) == F(1, 12)
    assert fr(toy.sequence_prob("contact south armor over", order=1)) == F(1, 12)
    assert fr(toy.sequence_prob("contact south over", order=1)) == F(1, 12)
    assert toy.sequence_prob("contact south over") == 0
    # P6 (examples page) and worksheet 3 sampling
    assert toy.sample([0.20, 0.90, 0.60, 0.10, 0.10]) == "contact south armor over"
    assert toy.sample([0.20, 0.90, 0.60, 0.10, 0.10], order=1) == "contact south over"
    assert toy.sample([0.70, 0.60, 0.40, 0.90, 0.90]) == "clear south over"
    assert toy.sample([0.70, 0.60, 0.40, 0.90, 0.90], order=1) == "clear south armor over"
    # P9: table sizes for GPT-2's vocabulary
    assert 50257 ** 2 == 2_525_766_049
    assert f"{50257 ** 3:.3e}" == "1.269e+14"


def test_l01_quiz_values():
    # Quiz 1 item bank (instructor files): sampling and chain-rule items
    assert toy.sample([0.10, 0.80, 0.70, 0.30, 0.30]) == "contact south armor over"
    assert toy.sample([0.10, 0.80, 0.70, 0.30, 0.30], order=1) == "contact south over"
    F = __import__("fractions").Fraction
    assert F(toy.sequence_prob("contact south armor over")).limit_denominator(100) == F(1, 6)


# --- L02: vectors, dot products, cosine similarity, projection ----------------

def _close(a, b, tol=1e-9):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def test_l02_example_2_1_norms_sums():
    assert all(abs(toy.norm(w) - 5 ** 0.5) < 1e-12 for w in toy.VOCAB)  # every row has length sqrt(5)
    s = [a + b for a, b in zip(toy.vec("contact"), toy.vec("north"))]
    assert s == [3, 3] and abs(toy.norm(s) - 3 * 2 ** 0.5) < 1e-12   # 4.243: sums leave the circle
    assert [x / 2 for x in s] == [1.5, 1.5]                            # average = L22's y_2 running mean
    assert [2 * x for x in toy.vec("contact")] == [4, 2]


def test_l02_example_2_2_dots_with_contact():
    assert [toy.dot("contact", w) for w in toy.VOCAB] == [5, -3, 4, 0, 3, 0, -4]


def test_l02_example_2_3_cosine_and_neighbours():
    got = [(w, round(c, 4)) for w, c in toy.nearest("contact")]
    assert got == [("north", 0.8), ("armor", 0.6), ("south", 0.0), ("over", 0.0), ("clear", -0.6), ("<eot>", -0.8)]
    assert abs(toy.cosine("north", "<eot>") + 1) < 1e-12               # exactly opposite
    assert abs(toy.cosine([3, 3], "armor") - 1 / 10 ** 0.5) < 1e-12    # 0.316, not dot/5 = 0.6
    assert toy.dot([3, 3], "armor") / 5 == 0.6


def test_l02_example_2_4_projection_orthogonality():
    assert _close(toy.project("north", "contact"), [1.6, 0.8])
    r = [a - b for a, b in zip(toy.vec("north"), toy.project("north", "contact"))]
    assert _close(r, [-0.6, 1.2]) and abs(toy.dot(r, "contact")) < 1e-12
    assert toy.project("north", [1, 0]) == [1.0, 0.0]                  # threat coordinate = head-1 key
    V = toy.VOCAB
    orth = [(a, b) for i, a in enumerate(V) for b in V[i + 1:] if toy.dot(a, b) == 0]
    assert orth == [("contact", "south"), ("contact", "over"), ("clear", "north"),
                    ("clear", "<eot>"), ("north", "armor"), ("armor", "<eot>")]
    opp = [(a, b) for i, a in enumerate(V) for b in V[i + 1:] if abs(toy.cosine(a, b) + 1) < 1e-12]
    assert opp == [("clear", "armor"), ("north", "<eot>"), ("south", "over")]


def test_l02_example_2_5_attention_scores_are_dots():
    q = toy.dot("north", toy.HEAD1["w_q"])
    assert q == 1.0
    assert [q * toy.dot(w, toy.HEAD1["w_k"]) for w in ["contact", "clear"]] == [2.0, -2.0]
    assert 12 * 1024 * 1024 == 12_582_912                              # scores per layer, T = 1024


def test_l02_practice_values():
    # P1
    assert [a + b for a, b in zip(toy.vec("south"), toy.vec("over"))] == [0, 0]
    avg = [(a + b) / 2 for a, b in zip(toy.vec("clear"), toy.vec("south"))]
    assert avg == [-1.5, 1.5] and abs(toy.norm(avg) - 2.1213) < 1e-4
    # P2
    assert [toy.dot("clear", w) for w in toy.VOCAB] == [-3, 5, 0, 4, -5, -4, 0]
    # P3 angles
    import math
    assert round(math.degrees(math.acos(toy.cosine("contact", "north"))), 2) == 36.87
    assert round(math.degrees(math.acos(toy.cosine("contact", "clear"))), 2) == 126.87
    # P4
    assert [(w, round(c, 4)) for w, c in toy.nearest("south")] == [
        ("clear", 0.8), ("north", 0.6), ("contact", 0.0), ("<eot>", -0.6), ("armor", -0.8), ("over", -1.0)]
    # P5
    assert round(toy.cosine([0, 2], "north"), 4) == 0.8944 and toy.dot([0, 2], "north") / 5 == 0.8
    # P6
    assert _close(toy.project("armor", "contact"), [1.2, 0.6])
    r = [a - b for a, b in zip(toy.vec("armor"), toy.project("armor", "contact"))]
    assert _close(r, [0.8, -1.6]) and abs(toy.dot(r, "contact")) < 1e-12
    # P8: head-1 scores for query north over "contact north armor"
    assert [toy.dot("north", toy.HEAD1["w_q"]) * toy.dot(w, toy.HEAD1["w_k"]) for w in ["contact", "north", "armor"]] == [2.0, 1.0, 2.0]
    # P9
    assert 50257 * 768 == 38_597_376 and 1024 * 1024 == 1_048_576


def test_l02_worksheet_values():
    # WS1
    s = [a + b for a, b in zip(toy.vec("armor"), toy.vec("over"))]
    assert s == [3, -3] and [x / 2 for x in s] == [1.5, -1.5]
    # WS2
    assert [toy.dot("over", w) for w in toy.VOCAB] == [0, -4, -3, -5, 4, 5, 3]
    # WS3
    assert [(w, round(c, 4)) for w, c in toy.nearest("over")] == [
        ("armor", 0.8), ("<eot>", 0.6), ("contact", 0.0), ("north", -0.6), ("clear", -0.8), ("south", -1.0)]
    # WS4
    assert _close(toy.project("over", "armor"), [1.6, -0.8])
    r = [a - b for a, b in zip(toy.vec("over"), toy.project("over", "armor"))]
    assert _close(r, [-0.6, -1.2]) and abs(toy.dot(r, "armor")) < 1e-12
    # WS5: head-1 scores for query south over "clear south"
    q = toy.dot("south", toy.HEAD1["w_q"])
    assert q == 1.0 and [q * toy.dot(w, toy.HEAD1["w_k"]) for w in ["clear", "south"]] == [-2.0, -1.0]


def test_l02_quiz_values():
    assert round(toy.cosine("north", "south"), 4) == 0.6
    assert _close(toy.project("south", "north"), [0.6, 1.2])
    r = [a - b for a, b in zip(toy.vec("south"), toy.project("south", "north"))]
    assert _close(r, [-1.6, 0.8]) and abs(toy.dot(r, "north")) < 1e-12
    assert toy.dot("clear", "armor") == -5


def test_l02_worksheet_shortcut_trap():
    # WS3(c): cosine of over with the sum [3, -3] is 9 / (sqrt5 * 3 sqrt2), not 9 / 5
    assert toy.dot("over", [3, -3]) == 9
    assert abs(toy.cosine("over", [3, -3]) - 9 / (5 ** 0.5 * 18 ** 0.5)) < 1e-12 and round(toy.cosine("over", [3, -3]), 3) == 0.949


def test_l02_worksheet_norms_and_quiz_sa2():
    # WS1 solution lengths; quiz SA2 (clear + south against contact)
    assert round(toy.norm([3, -3]), 3) == 4.243 and round(toy.norm([1.5, -1.5]), 3) == 2.121
    s = [a + b for a, b in zip(toy.vec("clear"), toy.vec("south"))]
    assert s == [-3, 3] and toy.dot(s, "contact") == -3
    assert round(toy.cosine(s, "contact"), 3) == -0.316 and toy.dot(s, "contact") / 5 == -0.6


def test_l02_quiz_mc1_and_mask_count():
    # Quiz MC1: |clear + north| = |[-1, 3]| = sqrt(10); P9(c): masked future scores for T = 1024
    s = [a + b for a, b in zip(toy.vec("clear"), toy.vec("north"))]
    assert s == [-1, 3] and abs(toy.norm(s) - 10 ** 0.5) < 1e-12
    assert 1024 * 1023 // 2 == 523_776 and 1024 ** 2 == 1_048_576
