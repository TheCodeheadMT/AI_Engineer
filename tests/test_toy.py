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
