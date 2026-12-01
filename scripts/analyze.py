"""Primary endpoint, mechanism check and ordering check from a scores file, with the decision rule in PROTOCOL.md."""
import argparse
import json

import _paths
import numpy as np
import wm
from prt.integrity import open_new

MARGIN = 0.25


def deltas(rows, attack, rate, key, ref="retok"):
    # ref "retok" is the same text decoded and re-tokenized with no edit, so the round trip is not counted as an edit effect
    base = {r["idx"]: r[key] for r in rows if r["attack"] == ref}
    return np.array([r[key] - base[r["idx"]] for r in rows if r["attack"] == attack and r["rate"] == rate])


def classify(lo, hi):
    if -MARGIN <= lo and hi <= MARGIN:
        return "equivalent to zero"
    if hi < -MARGIN:
        return "below -margin"
    if lo > MARGIN:
        return "above +margin"
    return "inconclusive"


def summarize(d):
    m, lo, hi = wm.bootstrap_mean_ci(d)
    return {"n": int(len(d)), "mean": m, "ci95": [lo, hi], "sd": float(np.std(d, ddof=1)),
            "share_exactly_zero": float(np.mean(d == 0.0)), "class": classify(lo, hi)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s = json.load(open(a.scores))
    rows = s["rows"]
    primary = summarize(deltas(rows, "swap", 0.5, "unigram_zu"))
    mechanism = summarize(deltas(rows, "norm", 0.0, "unigram_zu"))
    k2_swap = summarize(deltas(rows, "swap", 0.5, "k2_zk"))
    auc = {f"{t['attack']}@{t['rate']}": {"unigram": t["auc_unigram"], "k2": t["auc_k2"]} for t in s["auc_table"]}
    # AUC is saturated at 200 tokens (results/discriminating-power-v2.json), so the ordering check uses z only
    ordering = k2_swap["ci95"][1] < -1.0
    if not ordering:
        verdict = "inconclusive: the paper's ordering did not appear, so the swap test has no contrast"
    elif primary["class"] == "equivalent to zero":
        verdict = "supported: word swaps leave the Unigram score unchanged within the margin"
    elif primary["class"] == "below -margin":
        verdict = "refuted: word swaps lower the Unigram score beyond the margin"
    else:
        verdict = "inconclusive: the primary interval crosses a margin boundary"
    out = {"scores": a.scores, "margin_z": MARGIN, "primary_unigram_swap05_minus_retok": primary,
           "mechanism_unigram_norm_minus_retok": mechanism, "ordering_k2_swap05_minus_retok": k2_swap,
           "round_trip_unigram_retok_minus_none": summarize(deltas(rows, "retok", 0.0, "unigram_zu", ref="none")),
           "round_trip_k2_retok_minus_none": summarize(deltas(rows, "retok", 0.0, "k2_zk", ref="none")),
           "ordering_holds": bool(ordering), "auc": auc, "verdict": verdict,
           "normalization_explains_loss": mechanism["class"] == "below -margin"}
    with open_new(a.out) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({"verdict": verdict, "primary": primary, "mechanism": mechanism["class"], "ordering": ordering}))


if __name__ == "__main__":
    main()
