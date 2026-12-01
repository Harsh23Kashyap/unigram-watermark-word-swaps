"""Unigram (K = 1) and K = 2 green-list watermarks, word-level edit attacks, z-scores and ROC AUC."""
import hashlib
import random
import re

import numpy as np
import pyarrow.parquet as pq
import torch
from scipy.stats import rankdata

GAMMA = 0.5
DELTA = 2.0
VOCAB = 50257
KEY = 0
TOP_P = 0.9
NEW_TOKENS = 200


def unigram_mask(vocab_size=VOCAB, fraction=GAMMA, key=KEY):
    # Same construction as gptwm.GPTWatermarkBase at upstream commit b96cdb4, so the green list equals the authors' list.
    seed = int.from_bytes(hashlib.sha256(np.int64(key)).digest()[:4], "little")
    rng = np.random.default_rng(seed)
    k = int(fraction * vocab_size)
    mask = np.array([True] * k + [False] * (vocab_size - k))
    rng.shuffle(mask)
    return mask


def _mix(x):
    with np.errstate(over="ignore"):
        x = x + np.uint64(0x9E3779B97F4A7C15)
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return x ^ (x >> np.uint64(31))


def k2_green(prev, tokens, fraction=GAMMA, key=KEY):
    """Green status of each token given the token before it. The green list is re-drawn per previous token (K = 2)."""
    prev = np.asarray(prev, dtype=np.uint64)
    tokens = np.asarray(tokens, dtype=np.uint64)
    with np.errstate(over="ignore"):
        h = _mix(_mix(prev ^ np.uint64(key + 1)) ^ tokens)
    return (h >> np.uint64(11)).astype(np.float64) / float(1 << 53) < fraction


def z_score(green, n, fraction=GAMMA):
    return (green - fraction * n) / np.sqrt(n * fraction * (1 - fraction))


def z_unigram(ids, mask):
    ids = np.asarray(ids, dtype=np.int64)
    return float(z_score(int(mask[ids].sum()), len(ids)))


def z_k2(ids):
    ids = np.asarray(ids, dtype=np.int64)
    # the first token's context is the hidden prompt, so it is not scored
    return float(z_score(int(k2_green(ids[:-1], ids[1:]).sum()), len(ids) - 1))


def load_model(model_dir):
    from transformers import AutoTokenizer, GPT2LMHeadModel
    tok = AutoTokenizer.from_pretrained(model_dir)
    model = GPT2LMHeadModel.from_pretrained(model_dir, use_safetensors=True)
    model.eval()
    return tok, model


@torch.no_grad()
def generate_three(model, prompt_ids, seed, mask, new_tokens=NEW_TOKENS, top_p=TOP_P, delta=DELTA):
    """Sample 3 continuations of one prompt in one batch: row 0 plain, row 1 Unigram, row 2 K = 2."""
    gen = torch.Generator().manual_seed(seed)
    uni_bias = torch.tensor(mask, dtype=torch.float32) * delta
    all_tokens = np.arange(VOCAB, dtype=np.uint64)
    ids = torch.tensor([prompt_ids] * 3)
    out = model(ids, use_cache=True)
    past, logits = out.past_key_values, out.logits[:, -1, :VOCAB]
    prev = ids[:, -1]
    rows = [[], [], []]
    eos = model.config.eos_token_id
    for _ in range(new_tokens):
        logits = logits.clone().float()
        logits[1] += uni_bias
        logits[2] += torch.from_numpy(k2_green(int(prev[2]), all_tokens).astype(np.float32)) * delta
        logits[:, eos] = -float("inf")
        probs = torch.softmax(logits, dim=-1)
        sorted_p, order = torch.sort(probs, descending=True, dim=-1)
        drop = (sorted_p.cumsum(dim=-1) - sorted_p) > top_p
        sorted_p[drop] = 0.0
        pick = torch.multinomial(sorted_p, 1, generator=gen)
        nxt = order.gather(-1, pick).squeeze(-1)
        for r in range(3):
            rows[r].append(int(nxt[r]))
        prev = nxt
        out = model(nxt.unsqueeze(-1), past_key_values=past, use_cache=True)
        past, logits = out.past_key_values, out.logits[:, -1, :VOCAB]
    return rows


_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def opengen_prompts(parquet_path, min_chars=600):
    """OpenGen-style prompts: the first two sentences of each long WikiText-103 validation paragraph, in file order."""
    lines = pq.read_table(parquet_path).column("text").to_pylist()
    prompts = []
    for line in lines:
        s = line.strip()
        if len(s) < min_chars or s.startswith("="):
            continue
        sents = _SENT.split(s)
        if len(sents) < 4:
            continue
        prompts.append({"prompt": " ".join(sents[:2]), "human": " ".join(sents[2:])})
    return prompts


def _split(text):
    parts = re.split(r"(\s+)", text)
    if parts and parts[0] == "":
        parts = parts[1:]
    return parts


def word_swap(text, rate, rng):
    parts = _split(text)
    widx = [i for i in range(len(parts)) if parts[i] and not parts[i].isspace()]
    for _ in range(int(rate * len(widx))):
        a, b = rng.sample(widx, 2)
        parts[a], parts[b] = parts[b], parts[a]
    return "".join(parts)


def word_delete(text, rate, rng):
    parts = _split(text)
    widx = [i for i in range(len(parts)) if parts[i] and not parts[i].isspace()]
    gone = set(rng.sample(widx, int(rate * len(widx))))
    keep = []
    skip_sep = False
    for i, p in enumerate(parts):
        if i in gone:
            skip_sep = True
            continue
        if skip_sep and p.isspace():
            skip_sep = False
            continue
        skip_sep = False
        keep.append(p)
    return "".join(keep)


def word_replace(text, rate, rng, pool):
    parts = _split(text)
    widx = [i for i in range(len(parts)) if parts[i] and not parts[i].isspace()]
    for i in rng.sample(widx, int(rate * len(widx))):
        parts[i] = rng.choice(pool)
    return "".join(parts)


def normalize(text):
    """Lowercase and keep only a to z and single spaces, as text-augmentation code commonly does before word edits."""
    text = text.replace("'", "").replace("\u2019", "").lower()
    text = re.sub(r"[^a-z ]", " ", text)
    return re.sub(r" +", " ", text).strip()


def attack(text, name, rate, seed_tag, pool=None):
    rng = random.Random(f"{seed_tag}|{name}|{rate}")
    if name == "none":
        return text
    if name == "retok":
        return text
    if name == "swap":
        return word_swap(text, rate, rng)
    if name == "delete":
        return word_delete(text, rate, rng)
    if name == "replace":
        return word_replace(text, rate, rng, pool)
    if name == "norm":
        return normalize(text)
    if name == "norm_swap":
        return word_swap(normalize(text), rate, rng)
    raise ValueError(name)


def auc(pos, neg):
    """ROC AUC as the Mann-Whitney probability that a positive outscores a negative, ties counted half."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    ranks = rankdata(np.concatenate([pos, neg]))
    r_pos = ranks[: len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def hanley_mcneil_se(a, n_pos, n_neg):
    q1, q2 = a / (2 - a), 2 * a * a / (1 + a)
    var = (a * (1 - a) + (n_pos - 1) * (q1 - a * a) + (n_neg - 1) * (q2 - a * a)) / (n_pos * n_neg)
    return float(np.sqrt(max(var, 0.0)))


def bootstrap_mean_ci(x, seed=20261201, reps=10000, level=0.95):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), size=(reps, len(x)))].mean(axis=1)
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(x.mean()), float(lo), float(hi)
