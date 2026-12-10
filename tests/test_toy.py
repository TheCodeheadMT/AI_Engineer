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
