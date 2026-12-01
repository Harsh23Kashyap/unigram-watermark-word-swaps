import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
MODEL_DIR = os.path.join(PKG, "cache", "models", "gpt2")
DATA = os.path.join(PKG, "cache", "data", "wikitext-103-raw-v1-validation.parquet")
for p in (os.path.join(PKG, "src"), TOOLKIT):
    if p not in sys.path:
        sys.path.insert(0, p)
