"""Generate plain, Unigram and K = 2 continuations for a range of OpenGen-style prompts. Never overwrites output."""
import argparse
import json
import time

import _paths
import torch
import wm
from prt.integrity import open_new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, required=True)
    ap.add_argument("--count", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.set_num_threads(4)
    prompts = wm.opengen_prompts(_paths.DATA)
    tok, model = wm.load_model(_paths.MODEL_DIR)
    mask = wm.unigram_mask()
    with open_new(a.out) as f:
        for idx in range(a.start, a.start + a.count):
            t0 = time.time()
            p = prompts[idx]
            pid = tok(p["prompt"])["input_ids"]
            plain, uni, k2 = wm.generate_three(model, pid, seed=1000 + idx, mask=mask)
            rec = {"idx": idx, "prompt": p["prompt"], "ids": {"plain": plain, "unigram": uni, "k2": k2},
                   "text": {k: tok.decode(v) for k, v in (("plain", plain), ("unigram", uni), ("k2", k2))},
                   "seconds": round(time.time() - t0, 3)}
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(json.dumps({"idx": idx, "seconds": rec["seconds"]}), flush=True)


if __name__ == "__main__":
    main()
