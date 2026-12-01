"""Independent validator for the sealed extension run in results/extension/.

Written from the raw outputs, PROTOCOL.md and the paper's detector definition, without the
package's own code (src/, scripts/). The Unigram green list follows the authors' gptwm.py
(MIT): a mask with int(gamma * vocab) green entries, shuffled by numpy default_rng seeded
with the first 4 bytes, little endian, of sha256(int64 key); z = (green - gamma n) /
sqrt(gamma (1 - gamma) n) over all tokens. The K = 2 hash is a package reimplementation, so
K = 2 scores are checked for integer green counts and through the endpoints, not from ids.

Run: environment/.venv/bin/python -B validate/validate_extension.py [--dry]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import statistics

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(PKG, "results", "extension")
GEN = os.path.join(EXT, "cohort-generations.jsonl")
SCORES = os.path.join(EXT, "cohort-scores.json")
ENDPOINTS = os.path.join(EXT, "endpoints.json")
RUN = os.path.join(PKG, "results", "extension-run.json")
DEV_GEN = os.path.join(PKG, "results", "baseline", "dev-generations.jsonl")
MODEL_DIR = os.path.join(PKG, "cache", "models", "gpt2")
DATA = os.path.join(PKG, "cache", "data", "wikitext-103-raw-v1-validation.parquet")
OUT = os.path.join(PKG, "results", "extension-validation.json")

GAMMA, VOCAB, KEY, LENGTH = 0.5, 50257, 0, 200
COHORT, DEV, POOL_START = list(range(300, 330)), list(range(0, 30)), 700
MARGIN, ORDER_LIMIT, Z_THRESHOLD = 0.25, 1.0, 6.0
B, BOOT_SEED = 10_000, 20261201
ATTACKS = [("none", 0.0), ("retok", 0.0), ("swap", 0.1), ("swap", 0.3), ("swap", 0.5),
           ("norm", 0.0), ("norm_swap", 0.1), ("norm_swap", 0.3), ("norm_swap", 0.5)]
SOURCES = ("plain", "unigram", "k2")
EXACT, CI_TOL = 1e-9, 0.03
# Paired endpoints from PROTOCOL.md: (text source, detector column, attack, reference attack).
PAIRED = {
    "primary_unigram_swap05_minus_retok": ("unigram", "zu", ("swap", 0.5), ("retok", 0.0)),
    "mechanism_unigram_norm_minus_retok": ("unigram", "zu", ("norm", 0.0), ("retok", 0.0)),
    "ordering_k2_swap05_minus_retok": ("k2", "zk", ("swap", 0.5), ("retok", 0.0)),
    "round_trip_unigram_retok_minus_none": ("unigram", "zu", ("retok", 0.0), ("none", 0.0)),
    "round_trip_k2_retok_minus_none": ("k2", "zk", ("retok", 0.0), ("none", 0.0)),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def green_mask():
    seed = int.from_bytes(hashlib.sha256(np.int64(KEY)).digest()[:4], "little")
    k = int(GAMMA * VOCAB)
    mask = np.array([True] * k + [False] * (VOCAB - k))
    np.random.default_rng(seed).shuffle(mask)
    return mask


def z_from_ids(ids, mask):
    n = len(ids)
    return (int(mask[np.asarray(ids, dtype=np.int64)].sum()) - GAMMA * n) / math.sqrt(GAMMA * (1 - GAMMA) * n)


def implied_green(z, n):
    return z * math.sqrt(GAMMA * (1 - GAMMA) * n) + GAMMA * n


def boot_ci(d):
    d = np.asarray(d, dtype=float)
    means = d[np.random.default_rng(BOOT_SEED).integers(0, len(d), size=(B, len(d)))].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def classify(lo, hi):
    if -MARGIN <= lo and hi <= MARGIN:
        return "equivalent to zero"
    if hi < -MARGIN:
        return "below -margin"
    if lo > MARGIN:
        return "above margin"
    return "crosses a margin boundary"


def auc(pos, neg):
    s = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return s / (len(pos) * len(neg))


def hanley_mcneil(a, n1, n2):
    q1, q2 = a / (2 - a), 2 * a * a / (1 + a)
    return math.sqrt(max(0.0, (a * (1 - a) + (n1 - 1) * (q1 - a * a) + (n2 - 1) * (q2 - a * a)) / (n1 * n2)))


def check(checks, name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def close(a, b, tol=EXACT):
    return a is not None and b is not None and abs(a - b) <= tol


def recompute(rows):
    by = {(r["idx"], r["attack"], round(r["rate"], 3)): r for r in rows}
    idxs = sorted({r["idx"] for r in rows})
    out = {}
    for name, (src, det, att, ref) in PAIRED.items():
        d = [by[(i, att[0], att[1])][f"{src}_{det}"] - by[(i, ref[0], ref[1])][f"{src}_{det}"] for i in idxs]
        lo, hi = boot_ci(d)
        out[name] = {"n": len(d), "mean": statistics.fmean(d), "ci95": [lo, hi], "sd": statistics.stdev(d),
                     "share_exactly_zero": sum(1 for x in d if x == 0) / len(d), "class": classify(lo, hi)}
    out["ordering_holds"] = out["ordering_k2_swap05_minus_retok"]["ci95"][1] < -ORDER_LIMIT
    p = out["primary_unigram_swap05_minus_retok"]["ci95"]
    if not out["ordering_holds"]:
        verdict = "inconclusive"
    elif -MARGIN <= p[0] and p[1] <= MARGIN:
        verdict = "supported"
    elif p[1] < -MARGIN:
        verdict = "refuted"
    else:
        verdict = "inconclusive"
    out["verdict_class"] = verdict
    out["h2_holds"] = out["mechanism_unigram_norm_minus_retok"]["ci95"][1] < -MARGIN
    table = []
    for a, rate in ATTACKS:
        rs = [by[(i, a, rate)] for i in idxs]
        zu_pos, zu_neg = [r["unigram_zu"] for r in rs], [r["plain_zu"] for r in rs]
        zk_pos, zk_neg = [r["k2_zk"] for r in rs], [r["plain_zk"] for r in rs]
        au, ak = auc(zu_pos, zu_neg), auc(zk_pos, zk_neg)
        table.append({"attack": a, "rate": rate, "n_pos": len(rs), "n_neg": len(rs), "auc_unigram": au, "auc_k2": ak,
                      "se_unigram": hanley_mcneil(au, len(rs), len(rs)), "se_k2": hanley_mcneil(ak, len(rs), len(rs)),
                      "median_z_unigram_pos": statistics.median(zu_pos), "median_z_unigram_neg": statistics.median(zu_neg),
                      "median_z_k2_pos": statistics.median(zk_pos), "median_z_k2_neg": statistics.median(zk_neg),
                      "tpr_unigram_z6": sum(z > Z_THRESHOLD for z in zu_pos) / len(rs),
                      "fpr_unigram_z6": sum(z > Z_THRESHOLD for z in zu_neg) / len(rs)})
    out["auc_table"] = table
    return out


def find_paragraphs(prompts, lines):
    """Position of the WikiText line each prompt opens, searching forward in file order."""
    pos, start = [], 0
    for p in prompts:
        key = p.strip()
        hit = next((i for i in range(start, len(lines)) if lines[i].strip().startswith(key)), None)
        pos.append(hit)
        start = hit + 1 if hit is not None else start
    return pos


def content_checks(gens, scores, endpoints, ctx):
    checks = []
    tok, mask = ctx["tok"], ctx["mask"]
    idxs = [g["idx"] for g in gens]
    check(checks, "cohort membership: generation idx are exactly 300 to 329 in order", idxs == COHORT, f"{len(idxs)} records")
    devset = {g["idx"] for g in ctx["dev"]}
    check(checks, "split: cohort disjoint from the development slice and the word pool",
          not (set(idxs) & devset) and devset == set(DEV) and max(idxs, default=0) < POOL_START,
          f"dev idx {min(devset)} to {max(devset)}; overlap {sorted(set(idxs) & devset)}")
    dev_prompts = {g["prompt"].strip() for g in ctx["dev"]}
    check(checks, "split: no cohort prompt text repeats or equals a development prompt",
          len({g["prompt"].strip() for g in gens}) == len(gens) and not ({g["prompt"].strip() for g in gens} & dev_prompts))
    pos = find_paragraphs([g["prompt"] for g in gens], ctx["lines"])
    dev_last = max(p for p in ctx["dev_pos"] if p is not None)
    long_enough = all(p is not None and len(ctx["lines"][p].strip()) >= 600 for p in pos)
    check(checks, "provenance: each prompt opens a WikiText-103 validation paragraph of at least 600 characters, in file order, after every development paragraph",
          all(p is not None for p in pos) and long_enough and pos[0] > dev_last,
          f"lines {pos[0]} to {pos[-1]}; last development line {dev_last}")
    n_ok = sum(len(g["ids"][s]) == LENGTH and all(0 <= t < VOCAB for t in g["ids"][s]) for g in gens for s in SOURCES)
    check(checks, "counts: every text is exactly 200 valid token ids", n_ok == 3 * len(COHORT), f"{n_ok} of {3 * len(COHORT)}")
    t_ok = sum(tok.decode(g["ids"][s]) == g["text"][s] for g in gens for s in SOURCES)
    check(checks, "identity: stored text equals the decoded token ids", t_ok == 3 * len(COHORT), f"{t_ok} of {3 * len(COHORT)}")

    rows = scores["rows"]
    keys = [(r["idx"], r["attack"], round(r["rate"], 3)) for r in rows]
    want = {(i, a, r) for i in COHORT for a, r in ATTACKS}
    check(checks, "counts: 270 score rows, one per prompt and attack, n_texts 30",
          len(rows) == 270 and len(set(keys)) == 270 and set(keys) == want and scores.get("n_texts") == len(COHORT) == len(gens),
          f"{len(rows)} rows, {len(set(keys))} distinct, n_texts {scores.get('n_texts')}")
    by = {k: r for k, r in zip(keys, rows)}
    gen_by = {g["idx"]: g for g in gens}
    none_ok = retok_ok = 0
    for i in COHORT:
        g = gen_by.get(i)
        for s in SOURCES:
            r0, r1 = by.get((i, "none", 0.0)), by.get((i, "retok", 0.0))
            if g is None or r0 is None or r1 is None:
                continue
            ids = g["ids"][s]
            none_ok += r0[f"{s}_n"] == len(ids) and close(r0[f"{s}_zu"], z_from_ids(ids, mask))
            rt = tok(tok.decode(ids))["input_ids"]
            retok_ok += r1[f"{s}_n"] == len(rt) and close(r1[f"{s}_zu"], z_from_ids(rt, mask))
    check(checks, "identity: Unigram z with no attack, recomputed from the token ids with the authors' green list", none_ok == 90, f"{none_ok} of 90 texts")
    check(checks, "identity: Unigram z and length after the round trip, recomputed by decode then re-tokenize", retok_ok == 90, f"{retok_ok} of 90 texts")
    bad = [(r["idx"], r["attack"], r["rate"], s) for r in rows for s in SOURCES
           if abs(implied_green(r[f"{s}_zu"], r[f"{s}_n"]) - round(implied_green(r[f"{s}_zu"], r[f"{s}_n"]))) > 1e-6
           or abs(implied_green(r[f"{s}_zk"], r[f"{s}_n"] - 1) - round(implied_green(r[f"{s}_zk"], r[f"{s}_n"] - 1))) > 1e-6]
    check(checks, "identity: every z implies a whole number of green tokens (Unigram over n tokens, K = 2 over n - 1)", not bad,
          f"{len(bad)} of {len(rows) * 3} row-text pairs fail" + (f", first {bad[0]}" if bad else ""))

    if len(set(keys)) != 270 or set(keys) != want:
        check(checks, "endpoints: recomputed from score rows", False, "score rows incomplete, endpoints not recomputed")
        return checks, None
    rec = recompute(rows)
    for name in PAIRED:
        mine, theirs = rec[name], endpoints.get(name, {})
        exact = all(close(mine[k], theirs.get(k)) for k in ("mean", "sd", "share_exactly_zero")) and mine["n"] == theirs.get("n")
        ci_gap = max(abs(a - b) for a, b in zip(mine["ci95"], theirs.get("ci95", [math.inf, math.inf])))
        cls_ok = mine["class"] == theirs.get("class")
        check(checks, f"endpoint {name}: n, mean, SD and share unchanged exact; bootstrap interval within {CI_TOL}; class equal",
              exact and ci_gap <= CI_TOL and cls_ok,
              f"mean {mine['mean']:.6f} vs {theirs.get('mean')}; interval gap {ci_gap:.2e}; class {mine['class']}")
    check(checks, "verdict rule: ordering, H1 class, H2 and normalization flag follow PROTOCOL.md",
          rec["ordering_holds"] == endpoints.get("ordering_holds")
          and str(endpoints.get("verdict", "")).startswith(rec["verdict_class"])
          and rec["h2_holds"] == endpoints.get("normalization_explains_loss"),
          f"ordering {rec['ordering_holds']}, H1 {rec['verdict_class']}, H2 {rec['h2_holds']}")
    stored = {(t["attack"], round(t["rate"], 3)): t for t in scores["auc_table"]}
    tab_bad = []
    for t in rec["auc_table"]:
        s = stored.get((t["attack"], t["rate"]), {})
        e = endpoints.get("auc", {}).get(f"{t['attack']}@{t['rate']}", {})
        for k, v in t.items():
            if k in ("attack", "rate"):
                continue
            if not close(v, s.get(k)):
                tab_bad.append(f"{t['attack']}@{t['rate']} {k}")
        if not (close(t["auc_unigram"], e.get("unigram")) and close(t["auc_k2"], e.get("k2"))):
            tab_bad.append(f"{t['attack']}@{t['rate']} endpoints auc")
    check(checks, "AUC table: AUC, Hanley and McNeil SE, medians, TPR and FPR at z > 6 for 9 attacks, exact",
          not tab_bad and len(stored) == 9, f"{len(tab_bad)} mismatches" + (f", first {tab_bad[0]}" if tab_bad else ""))
    return checks, rec


def file_checks(endpoints, scores):
    checks = []
    lock = json.load(open(os.path.join(PKG, "environment", "inputs.lock.json")))
    bad = [p for p, m in lock["files"].items() if sha256(os.path.join(PKG, p)) != m["sha256"] or os.path.getsize(os.path.join(PKG, p)) != m["bytes"]]
    check(checks, "hash: model and data files match environment/inputs.lock.json", not bad, f"{len(lock['files']) - len(bad)} of {len(lock['files'])} files")
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))["files"]
    bad = [p for p, h in seal.items() if not os.path.exists(os.path.join(PKG, p)) or sha256(os.path.join(PKG, p)) != h]
    check(checks, "hash: every sealed file matches results/freeze.json", not bad, f"{len(seal) - len(bad)} of {len(seal)} files" + (f"; changed {bad}" if bad else ""))
    rcp = {n: json.load(gzip.open(os.path.join(EXT, "receipts", f"{n}.json.gz"))) for n in ("generate", "score", "analyze")}
    check(checks, "hash: score receipt input equals the generations file, analyze receipt input equals the scores file",
          rcp["score"]["input_sha256"].get(GEN) == sha256(GEN) and rcp["analyze"]["input_sha256"].get(SCORES) == sha256(SCORES))
    check(checks, "run record: 3 receipts exit 0, scores and endpoints point at this run's files, cohort 300 and 30",
          all(r["returncode"] == 0 for r in rcp.values()) and scores.get("gen") == GEN and endpoints.get("scores") == SCORES
          and json.load(open(RUN)).get("cohort_start") == 300 and json.load(open(RUN)).get("cohort_count") == 30)
    return checks


def corruptions(gens, scores, endpoints, ctx):
    rows = scores["rows"]
    by = {(r["idx"], r["attack"], round(r["rate"], 3)): r for r in rows}
    zero = [i for i in COHORT if by[(i, "swap", 0.5)]["unigram_zu"] == by[(i, "retok", 0.0)]["unigram_zu"]]
    moved = [i for i in COHORT if i not in zero]
    tests = []

    def run(name, g, s, e):
        checks, _ = content_checks(g, s, e, ctx)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    ra = next(r for r in s["rows"] if r["idx"] == moved[0] and r["attack"] == "swap" and r["rate"] == 0.5)
    rb = next(r for r in s["rows"] if r["idx"] == zero[0] and r["attack"] == "swap" and r["rate"] == 0.5)
    ra["unigram_zu"], rb["unigram_zu"] = rb["unigram_zu"], ra["unigram_zu"]
    run(f"reorder: exchange the swap 0.5 Unigram z of prompts {moved[0]} and {zero[0]}", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    ids, texts = [x["ids"]["unigram"] for x in g], [x["text"]["unigram"] for x in g]
    for k, x in enumerate(g):
        x["ids"]["unigram"], x["text"]["unigram"] = ids[k - 1], texts[k - 1]
    run("reorder: rotate the Unigram texts by one prompt in the generations file", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    r = next(r for r in s["rows"] if r["idx"] == zero[1] and r["attack"] == "swap" and r["rate"] == 0.5)
    r["unigram_zu"] += 1 / math.sqrt(GAMMA * (1 - GAMMA) * r["unigram_n"])
    run(f"score change: one extra green token in the swap 0.5 Unigram score of prompt {zero[1]}", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    g[-1] = copy.deepcopy(next(x for x in ctx["dev"] if x["idx"] == 29))
    for r in s["rows"]:
        if r["idx"] == 329:
            r["idx"] = 29
    run("membership change: prompt 329 replaced by development prompt 29", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    g = [x for x in g if x["idx"] != 315]
    s["rows"] = [r for r in s["rows"] if r["idx"] != 315]
    run("membership change: prompt 315 dropped from generations and scores", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    x = next(x for x in g if x["idx"] == moved[0])
    for f in ("ids", "text"):
        x[f]["plain"], x[f]["unigram"] = x[f]["unigram"], x[f]["plain"]
    for r in s["rows"]:
        if r["idx"] == moved[0]:
            for k in ("n", "zu", "zk"):
                r[f"plain_{k}"], r[f"unigram_{k}"] = r[f"unigram_{k}"], r[f"plain_{k}"]
    run(f"label flip: plain and Unigram labels exchanged for prompt {moved[0]} in both files", g, s, e)

    g, s, e = copy.deepcopy(gens), copy.deepcopy(scores), copy.deepcopy(endpoints)
    e["primary_unigram_swap05_minus_retok"]["mean"] = 0.0
    run("endpoint change: primary mean reported as 0.0", g, s, e)
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="print instead of writing results/extension-validation.json")
    a = ap.parse_args()
    from transformers import AutoTokenizer
    import pyarrow.parquet as pq

    gens = [json.loads(line) for line in open(GEN)]
    scores, endpoints = json.load(open(SCORES)), json.load(open(ENDPOINTS))
    dev = [json.loads(line) for line in open(DEV_GEN)]
    lines = [str(t) for t in pq.read_table(DATA, columns=["text"]).column("text").to_pylist()]
    ctx = {"tok": AutoTokenizer.from_pretrained(MODEL_DIR), "mask": green_mask(), "dev": dev, "lines": lines,
           "dev_pos": find_paragraphs([x["prompt"] for x in dev], lines)}
    checks, rec = content_checks(gens, scores, endpoints, ctx)
    checks += file_checks(endpoints, scores)
    tests = corruptions(gens, scores, endpoints, ctx)
    plain_ids = [t for g in gens for t in g["ids"]["plain"]]
    common = [t for t, _ in sorted(((t, plain_ids.count(t)) for t in set(plain_ids)), key=lambda kv: -kv[1])[:10]]
    diag = {"plain_green_share_no_attack": float(ctx["mask"][np.asarray(plain_ids)].mean()),
            "green_list_share_of_vocab": float(ctx["mask"].mean()),
            "ten_most_common_plain_tokens_green": int(ctx["mask"][common].sum()),
            "ten_most_common_plain_tokens_share_of_plain": sum(plain_ids.count(t) for t in common) / len(plain_ids),
            "note": "diagnostic only, not a check: explains a negative median plain Unigram z if common tokens are red"}
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": {os.path.relpath(p, PKG): sha256(p) for p in (GEN, SCORES, ENDPOINTS, RUN, DEV_GEN, DATA)},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": rec["primary_unigram_swap05_minus_retok"]["mean"] if rec else None,
                             **({k: rec[k] for k in PAIRED} if rec else {}),
                             **({k: rec[k] for k in ("ordering_holds", "verdict_class", "h2_holds")} if rec else {}),
                             "auc": {f"{t['attack']}@{t['rate']}": {"unigram": t["auc_unigram"], "k2": t["auc_k2"]} for t in rec["auc_table"]} if rec else {},
                             "plain_text_diagnostic": diag},
              "not_checked": ["K = 2 z from token ids (the package's own 64-bit hash is not in the paper)",
                              "swap and normalization rows from token ids (the attack code is the package's; checked only through whole green counts and the endpoints)",
                              "the 4-sentence prompt rule and the replacement-word pool contents"]}
    text = json.dumps(record, indent=1)
    if a.dry:
        print(text)
        return
    with open(OUT, "x") as f:
        f.write(text + "\n")
    print(f"wrote {OUT}: passed {record['passed']}")


if __name__ == "__main__":
    main()
