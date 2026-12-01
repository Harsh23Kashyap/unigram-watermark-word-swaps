import importlib.util
import os
import random
import sys
import types

import numpy as np
import pytest
import wm

UPSTREAM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "private", "upstream", "Unigram-Watermark", "gptwm.py")


@pytest.mark.skipif(not os.path.exists(UPSTREAM), reason="upstream clone not present")
def test_unigram_mask_matches_upstream(monkeypatch):
    stub = types.ModuleType("transformers")
    stub.LogitsWarper = object
    monkeypatch.setitem(sys.modules, "transformers", stub)
    spec = importlib.util.spec_from_file_location("gptwm_upstream", UPSTREAM)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    theirs = mod.GPTWatermarkBase(fraction=0.5, strength=2.0, vocab_size=50257, watermark_key=0).green_list_mask.numpy() > 0
    assert np.array_equal(theirs, wm.unigram_mask())


def test_mask_size():
    assert int(wm.unigram_mask().sum()) == 25128


def test_z_score_value():
    assert wm.z_score(150, 200) == pytest.approx(50 / np.sqrt(50))


def test_unigram_score_ignores_order_k2_does_not():
    mask = wm.unigram_mask()
    seqs = [np.random.default_rng(s).integers(0, wm.VOCAB, size=200) for s in range(2, 6)]
    assert all(wm.z_unigram(x[::-1], mask) == wm.z_unigram(x, mask) for x in seqs)
    # equal K = 2 counts after reversal happen by chance (about 1 in 18 per sequence), so ask for any difference in 4
    assert any(wm.z_k2(x[::-1]) != wm.z_k2(x) for x in seqs)


def test_k2_green_fraction_near_gamma():
    share = wm.k2_green(123, np.arange(wm.VOCAB)).mean()
    assert abs(share - 0.5) < 0.01


def _words(t):
    return [w for w in t.split() if w]


def test_swap_keeps_words_and_separators():
    text = " The cat sat.\n\nOn the mat, quietly; then left"
    out = wm.word_swap(text, 0.5, random.Random(0))
    assert sorted(_words(out)) == sorted(_words(text))
    assert [p for p in wm._split(out) if p.isspace()] == [p for p in wm._split(text) if p.isspace()]
    assert out != text


def test_delete_removes_exact_count():
    text = " ".join(f"w{i}" for i in range(50))
    out = wm.word_delete(text, 0.3, random.Random(0))
    assert len(_words(out)) == 50 - 15


def test_replace_count_and_pool():
    text = " ".join(f"w{i}" for i in range(40))
    out = wm.word_replace(text, 0.5, random.Random(0), ["zz"])
    assert _words(out).count("zz") == 20


def test_normalize():
    assert wm.normalize("Hello, World's 2nd-best!\nOK") == "hello worlds nd best ok"


def test_attack_deterministic():
    text = " ".join(f"w{i}" for i in range(60))
    assert wm.attack(text, "swap", 0.3, "7|unigram") == wm.attack(text, "swap", 0.3, "7|unigram")
    assert wm.attack(text, "swap", 0.3, "7|unigram") != wm.attack(text, "swap", 0.3, "8|unigram")


def test_auc_bounds_and_ties():
    assert wm.auc([3, 4], [1, 2]) == 1.0
    assert wm.auc([1, 2], [3, 4]) == 0.0
    assert wm.auc([1, 1], [1, 1]) == 0.5


def test_bootstrap_ci_contains_mean():
    m, lo, hi = wm.bootstrap_mean_ci(np.arange(20.0))
    assert lo <= m <= hi


def test_retok_leaves_text_unchanged():
    assert wm.attack(" A b.\nC", "retok", 0.0, "1|plain") == " A b.\nC"
