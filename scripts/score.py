"""Score generated texts under edit attacks with both detectors; write per-text z-scores and AUC tables."""
import argparse
import json

import _paths
import numpy as np
import wm
from prt.integrity import open_new

PLANS = {
    "baseline": [("none", 0.0)] + [(n, r) for n in ("swap", "delete", "replace") for r in (0.1, 0.3, 0.5)],
    "extension": [("none", 0.0), ("retok", 0.0), ("swap", 0.1), ("swap", 0.3), ("swap", 0.5), ("norm", 0.0),
                  ("norm_swap", 0.1), ("norm_swap", 0.3), ("norm_swap", 0.5)],
}


def replacement_pool():
    # words from the human continuations of prompts 700 onward, a range no run generates from
    words = set()
    for p in wm.opengen_prompts(_paths.DATA)[700:]:
        words.update(w for w in p["human"].split() if w.isalpha())
    return sorted(words)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True)
    ap.add_argument("--plan", choices=sorted(PLANS), required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(_paths.MODEL_DIR)
    mask = wm.unigram_mask()
    pool = replacement_pool() if any(n == "replace" for n, _ in PLANS[a.plan]) else None
    recs = [json.loads(line) for line in open(a.gen)]
    rows = []
    for rec in recs:
        for name, rate in PLANS[a.plan]:
            row = {"idx": rec["idx"], "attack": name, "rate": rate}
            for src in ("plain", "unigram", "k2"):
                text = wm.attack(rec["text"][src], name, rate, f"{rec['idx']}|{src}", pool)
                ids = rec["ids"][src] if name == "none" else tok(text)["input_ids"]
                row[f"{src}_n"] = len(ids)
                row[f"{src}_zu"] = wm.z_unigram(ids, mask)
                row[f"{src}_zk"] = wm.z_k2(ids)
            rows.append(row)
    table = []
    for name, rate in PLANS[a.plan]:
        sel = [r for r in rows if r["attack"] == name and r["rate"] == rate]
        au = wm.auc([r["unigram_zu"] for r in sel], [r["plain_zu"] for r in sel])
        ak = wm.auc([r["k2_zk"] for r in sel], [r["plain_zk"] for r in sel])
        table.append({"attack": name, "rate": rate, "n_pos": len(sel), "n_neg": len(sel),
                      "auc_unigram": au, "auc_k2": ak, "se_unigram": wm.hanley_mcneil_se(au, len(sel), len(sel)),
                      "se_k2": wm.hanley_mcneil_se(ak, len(sel), len(sel)),
                      "median_z_unigram_pos": float(np.median([r["unigram_zu"] for r in sel])),
                      "median_z_unigram_neg": float(np.median([r["plain_zu"] for r in sel])),
                      "median_z_k2_pos": float(np.median([r["k2_zk"] for r in sel])),
                      "median_z_k2_neg": float(np.median([r["plain_zk"] for r in sel])),
                      "tpr_unigram_z6": float(np.mean([r["unigram_zu"] > 6.0 for r in sel])),
                      "fpr_unigram_z6": float(np.mean([r["plain_zu"] > 6.0 for r in sel]))})
    with open_new(a.out) as f:
        json.dump({"plan": a.plan, "gen": a.gen, "n_texts": len(recs), "auc_table": table, "rows": rows}, f, indent=1)
        f.write("\n")
    for t in table:
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items()}), flush=True)


if __name__ == "__main__":
    main()
