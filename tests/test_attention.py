"""Tests for Lesson 22: causal self-attention."""
import math

import torch
import torch.nn.functional as F

from gpt2_from_scratch import CausalSelfAttentionHead, causal_attention, causal_mask


def test_mask_is_lower_triangular():
    m = causal_mask(4)
    assert m.tolist() == [
        [True, False, False, False],
        [True, True, False, False],
        [True, True, True, False],
        [True, True, True, True],
    ]


def test_weights_rows_sum_to_one_and_future_is_zero():
    torch.manual_seed(0)
    q, k, v = (torch.randn(2, 5, 8) for _ in range(3))
    _, w = causal_attention(q, k, v, return_weights=True)
    assert torch.allclose(w.sum(-1), torch.ones(2, 5))
    assert torch.all(w.triu(diagonal=1) == 0)


def test_worked_example_22_2():
    """The hand-computed example in the L22 chapter."""
    q = torch.tensor([[0.0, 0, 0, 0], [0, 1, 5, 0], [1, 1, 0, 0]])
    k = 2 * torch.eye(4)[:3]
    v = torch.tensor([[1.0, 0], [0, 1], [1, 1]])
    y, w = causal_attention(q, k, v, return_weights=True)
    assert torch.allclose(w[1, :2], torch.tensor([0.2689, 0.7311]), atol=1e-4)
    assert torch.allclose(y, torch.tensor([[1.0, 0], [0.2689, 0.7311], [0.5776, 0.5776]]), atol=1e-4)


def test_uniform_scores_give_running_average():
    """With all scores equal, causal attention is the prefix mean (the 'averaging trick')."""
    x = torch.randn(6, 3)
    zeros = torch.zeros(6, 3)
    y = causal_attention(zeros, zeros, x)
    expected = torch.cumsum(x, 0) / torch.arange(1, 7).unsqueeze(1)
    assert torch.allclose(y, expected, atol=1e-6)


def test_head_is_causal():
    """Changing a future token must not change any earlier output."""
    torch.manual_seed(0)
    head = CausalSelfAttentionHead(n_embd=16, head_size=8, block_size=10)
    x = torch.randn(1, 7, 16)
    y = head(x)
    x2 = x.clone()
    x2[0, 4] += 10.0                      # perturb position 4
    y2 = head(x2)
    assert torch.allclose(y[0, :4], y2[0, :4])        # positions 0..3 unchanged
    assert not torch.allclose(y[0, 4:], y2[0, 4:])    # positions 4.. do change


def test_head_matches_pytorch_reference():
    torch.manual_seed(0)
    head = CausalSelfAttentionHead(n_embd=16, head_size=8, block_size=10)
    x = torch.randn(3, 10, 16)
    ref = F.scaled_dot_product_attention(head.query(x), head.key(x), head.value(x), is_causal=True)
    assert torch.allclose(head(x), ref, atol=1e-6)


def test_head_shapes_and_shorter_sequences():
    head = CausalSelfAttentionHead(n_embd=768, head_size=64, block_size=1024)
    y, w = head(torch.randn(2, 5, 768), return_weights=True)
    assert y.shape == (2, 5, 64) and w.shape == (2, 5, 5)
    assert "mask" in dict(head.named_buffers()) and "mask" not in dict(head.named_parameters())
