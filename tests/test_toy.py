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

