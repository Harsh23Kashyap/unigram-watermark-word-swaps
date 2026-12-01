"""Discriminating-power check on the development slice: can the design show the ordering and resolve the endpoint?"""
import argparse
import json
import math

import _paths
import numpy as np
import wm
from analyze import MARGIN, deltas
from prt.integrity import open_new

PRECISION = 0.10
FLOOR = 30


def need(sd, room):
    return math.ceil((1.96 * sd / room) ** 2) if room > 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s = json.load(open(a.scores))
    rows = s["rows"]
    prim = deltas(rows, "swap", 0.5, "unigram_zu")
    mech = deltas(rows, "norm", 0.0, "unigram_zu")
    order = deltas(rows, "swap", 0.5, "k2_zk")
    t = {f"{r['attack']}@{r['rate']}": r for r in s["auc_table"]}["swap@0.5"]
    diff = t["auc_unigram"] - t["auc_k2"]
    se = math.hypot(t["se_unigram"], t["se_k2"])
    out = {"scores": a.scores, "n_dev": int(len(prim)), "precision_floor_ci_halfwidth": PRECISION, "margin": MARGIN,
           "primary": {"mean": float(prim.mean()), "sd": float(prim.std(ddof=1)), "n_needed": need(prim.std(ddof=1), PRECISION)},
           "mechanism": {"mean": float(mech.mean()), "sd": float(mech.std(ddof=1)),
                         "n_needed": need(mech.std(ddof=1), abs(mech.mean()) - MARGIN) if mech.mean() < -MARGIN else None},
           "ordering_k2_dz": {"mean": float(order.mean()), "sd": float(order.std(ddof=1)),
                              "n_needed": need(order.std(ddof=1), abs(order.mean()) - 1.0) if order.mean() < -1.0 else None},
           "ordering_auc_swap05": {"unigram": t["auc_unigram"], "k2": t["auc_k2"], "diff": diff, "se_diff_independent": se,
                                   "z": diff / se if se > 0 else None}}
    needs = [v["n_needed"] for k, v in out.items() if isinstance(v, dict) and v.get("n_needed")]
    out["cohort_n"] = max([FLOOR] + needs)
    out["design_can_resolve"] = out["ordering_k2_dz"]["n_needed"] is not None and diff > 0
    with open_new(a.out) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
