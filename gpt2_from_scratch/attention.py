"""Causal self-attention (Lesson 22).

This module grows across Module 3:
  L22  causal_attention() and CausalSelfAttentionHead   (one head)
  L23  multi-head attention with a fused QKV projection (GPT-2's `c_attn`)

Shape convention used throughout the course:
  B = batch size, T = sequence length (time), C = embedding width (n_embd),
  hs = head size (d_k).
"""
import math

import torch
import torch.nn as nn
import torch.nn.functional as F


def causal_mask(T: int, device=None) -> torch.Tensor:
    """Lower-triangular boolean mask: entry (t, s) is True when position t may attend to s (s <= t)."""
    return torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))


def causal_attention(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, return_weights: bool = False):
    """Scaled dot-product attention with a causal mask.

    q, k: (..., T, hs)   v: (..., T, hv)   ->   y: (..., T, hv)

    The mask is applied to the scores *before* the softmax by setting
    future positions to -inf, so each row of the weights still sums to 1.
    """
    T, hs = q.size(-2), q.size(-1)
    scores = (q @ k.transpose(-2, -1)) / math.sqrt(hs)              # (..., T, T)
    scores = scores.masked_fill(~causal_mask(T, q.device), float("-inf"))
    weights = F.softmax(scores, dim=-1)                              # rows sum to 1
    y = weights @ v                                                  # (..., T, hv)
    return (y, weights) if return_weights else y


class CausalSelfAttentionHead(nn.Module):
    """One head of causal self-attention.

    Queries, keys, and values are all computed from the same input x,
    which is what makes this *self*-attention.
    """

    def __init__(self, n_embd: int, head_size: int, block_size: int):
        super().__init__()
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.key = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        # A buffer, not a parameter: it is saved with the model but never trained.
        # GPT-2 checkpoints carry the same kind of buffer under the name `attn.bias`.
        self.register_buffer("mask", causal_mask(block_size).view(1, block_size, block_size))

    def forward(self, x: torch.Tensor, return_weights: bool = False):
        B, T, C = x.shape
        q, k, v = self.query(x), self.key(x), self.value(x)             # each (B, T, hs)
        scores = q @ k.transpose(-2, -1) / math.sqrt(k.size(-1))         # (B, T, T)
        scores = scores.masked_fill(~self.mask[:, :T, :T], float("-inf"))  # slice to the actual T
        weights = F.softmax(scores, dim=-1)
        y = weights @ v                                                  # (B, T, hs)
        return (y, weights) if return_weights else y
