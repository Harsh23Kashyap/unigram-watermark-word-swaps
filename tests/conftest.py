import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import _paths  # noqa: E402,F401  (adds src/ and the toolkit to sys.path)
