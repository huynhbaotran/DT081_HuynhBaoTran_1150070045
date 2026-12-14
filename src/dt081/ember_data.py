"""Truy cap du lieu EMBER 2018 da vector hoa (artifacts/vectorized_v1).

- load_split(name): X (memmap, khong nap het vao RAM), y, metadata (thang, sha256, avclass)
- RowSequence: cho LightGBM doc du lieu theo tung lo tu memmap -> chay duoc tren may 8 GB RAM
- feature_groups(): ten nhom dac trung EMBER v2 cho tung cot (dung khi giai thich SHAP/PSI)
"""
from __future__ import annotations

import importlib.util
import re
import sys
import types
from functools import lru_cache

import lightgbm as lgb
import numpy as np
import pandas as pd

from .config import CFG, path

SPLITS = ("train", "validation", "drift", "test")


def month_to_split(month: str, is_test: bool = False) -> str | None:
    """Giong het legacy/vectorize_dataset.py::get_split."""
    if is_test:
        return "test"
    for name in ("train", "validation", "drift"):
        lo, hi = CFG["splits"][name]
        if lo <= month <= hi:
            return name
    return None


@lru_cache(maxsize=1)
def ember_extractor():
    """Nap features.py cua EMBER, stub LIEF (khong doc byte PE, khong chay ma doc)."""
    stub = types.ModuleType("lief")
    stub.__version__ = "0.9.0"
    sys.modules.setdefault("lief", stub)
    spec = importlib.util.spec_from_file_location("ember_features", path("ember_source"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PEFeatureExtractor(feature_version=2, print_feature_warning=False)


@lru_cache(maxsize=1)
def feature_groups() -> np.ndarray:
    ext = ember_extractor()
    groups = []
    for fe in ext.features:
        groups.extend([fe.name] * fe.dim)
    assert len(groups) == CFG["n_features"]
    return np.asarray(groups)


def load_split(name: str, with_meta: bool = True):
    X = np.load(path("vectorized") / f"X_{name}.npy", mmap_mode="r")
    y = np.load(path("vectorized") / f"y_{name}.npy").astype(np.int8)
    meta = None
    if with_meta:
        f = path("metadata") / f"meta_{name}.csv"
        if f.exists():
            meta = pd.read_csv(f, dtype={"sha256": str, "month": str, "avclass": str},
                               keep_default_na=False)
            assert len(meta) == len(y), "metadata khong khop so mau"
    return X, y, meta


class RowSequence(lgb.Sequence):
    """Cho LightGBM doc cac dong `idx` cua memmap X theo lo `batch_size` dong."""

    def __init__(self, X, idx=None, batch_size: int = 4096):
        self.X = X
        self.idx = np.arange(X.shape[0]) if idx is None else np.sort(np.asarray(idx))
        self.batch_size = batch_size

    def __len__(self):
        return len(self.idx)

    def __getitem__(self, i):
        if isinstance(i, (int, np.integer)):  # LightGBM lay mau tung dong: can float64
            return np.asarray(self.X[self.idx[i]], dtype=np.float64)
        return np.asarray(self.X[self.idx[i]], dtype=np.float32)


def predict_batches(booster: lgb.Booster, X, idx=None, batch: int = 20000) -> np.ndarray:
    idx = np.arange(X.shape[0]) if idx is None else np.asarray(idx)
    out = np.empty(len(idx), dtype=np.float32)
    for s in range(0, len(idx), batch):
        rows = idx[s:s + batch]
        if len(rows) and rows[-1] - rows[0] == len(rows) - 1:  # lien tuc -> doc lat cat
            block = X[rows[0]:rows[-1] + 1]
        else:
            block = X[rows]
        out[s:s + batch] = booster.predict(np.asarray(block, dtype=np.float32))
    return out


# ----------------------------------------------------------------------------
# Quet metadata tu JSONL goc (chi doc phan dau moi dong bang regex)
# ----------------------------------------------------------------------------
_RE = {
    "sha256": re.compile(r'"sha256":\s*"([0-9a-f]+)"'),
    "appeared": re.compile(r'"appeared":\s*"([^"]*)"'),
    "label": re.compile(r'"label":\s*(-?\d+)'),
    "avclass": re.compile(r'"avclass":\s*"([^"]*)"'),
}


def parse_head(line: str) -> dict:
    head = line[:2000]
    out = {}
    for k, r in _RE.items():
        m = r.search(head)
        out[k] = m.group(1) if m else ""
    return out


def scan_metadata(logger=None) -> dict:
    """Doc lai JSONL dung thu tu & bo loc cua legacy/vectorize_dataset.py."""
    raw = path("ember_raw")
    files = [(raw / f"train_features_{i}.jsonl", False) for i in range(6)]
    files.append((raw / "test_features.jsonl", True))
    rows = {s: [] for s in SPLITS}
    skipped = {"unlabeled": 0, "out_of_period": 0}
    for f, is_test in files:
        if logger:
            logger.info("Quet %s", f.name)
        with f.open("r", encoding="utf-8") as fh:
            for line in fh:
                h = parse_head(line)
                if h["label"] not in ("0", "1"):
                    skipped["unlabeled"] += 1
                    continue
                month = h["appeared"][:7]
                split = month_to_split(month, is_test)
                if split is None:
                    skipped["out_of_period"] += 1
                    continue
                rows[split].append((h["sha256"], month, int(h["label"]), h["avclass"]))
    return {"rows": rows, "skipped": skipped}
