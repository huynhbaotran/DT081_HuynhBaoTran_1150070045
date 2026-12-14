"""Trich 13 dac trung cua bai bao tu file XML cua AST PowerShell.

Pipeline (Rose et al., 2025, Muc 4):
  XML AST -> cay (mang parent) -> degree / closeness / betweenness cho tung nut
  -> moi do do tom tat bang 4 L-moments (l1, l2, t3, t4) -> + so nut = 13 dac trung.

Chi DOC file .xml (cau truc cu phap). Khong mo, khong thuc thi file .ps1.
"""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np

from .lmoments import lmoments4
from .tree_centrality import networkx_centralities, tree_centralities

MEASURES = ("degree", "closeness", "betweenness")
LM_NAMES = ("l1", "l2", "t3", "t4")
FEATURE_NAMES = [f"{m}_{l}" for m in MEASURES for l in LM_NAMES] + ["n_nodes"]


def xml_to_parent(xml_file: Path) -> tuple[np.ndarray, list[str]]:
    """Duyet XML theo preorder (khong de quy) -> mang parent va loai nut."""
    root = ET.parse(xml_file).getroot()
    parent: list[int] = []
    types: list[str] = []
    stack = [(root, -1)]
    while stack:
        elem, par = stack.pop()
        idx = len(parent)
        parent.append(par)
        types.append(elem.get("Type", elem.tag))
        # dao nguoc de con dau tien duoc lay ra truoc (giu dung preorder)
        for child in reversed(list(elem)):
            stack.append((child, idx))
    return np.asarray(parent, dtype=np.int64), types


def features_from_parent(parent: np.ndarray, method: str = "tree",
                         betweenness_k: int | None = None) -> tuple[list[float], dict]:
    n = len(parent)
    if n < 2:
        return [0.0] * 13, {"centrality_s": 0.0, "lmoments_s": 0.0}
    t0 = time.perf_counter()
    if method == "tree":
        c = tree_centralities(parent)
    elif method == "networkx":
        c = networkx_centralities(parent, betweenness_k=betweenness_k)
    else:
        raise ValueError(method)
    t1 = time.perf_counter()
    feats: list[float] = []
    for m in MEASURES:
        feats.extend(lmoments4(c[m]))
    feats.append(float(n))
    t2 = time.perf_counter()
    return feats, {"centrality_s": t1 - t0, "lmoments_s": t2 - t1}


def node_type_counts(types: list[str]) -> Counter:
    return Counter(types)


def load_powershell_xml(base: Path, method: str = "tree"):
    """Doc toan bo powershell_xml/{benign,malicious}/*.xml.

    Tra ve X (n,13), y, ten file, danh sach loai nut, bang thoi gian, danh sach loi.
    Khac code giua ky: file loi KHONG bi bo qua im lang ma duoc ghi lai.
    """
    X, y, names, type_lists, timing, errors = [], [], [], [], [], []
    for label_name, label in (("benign", 0), ("malicious", 1)):
        folder = base / label_name
        for f in sorted(folder.glob("*.xml")):
            try:
                t0 = time.perf_counter()
                parent, types = xml_to_parent(f)
                t1 = time.perf_counter()
                feats, t = features_from_parent(parent, method=method)
            except Exception as e:  # ghi lai, khong nuot loi
                errors.append({"file": f"{label_name}/{f.name}", "error": repr(e)})
                continue
            X.append(feats)
            y.append(label)
            names.append(f"{label_name}/{f.name}")
            type_lists.append(types)
            timing.append({"file": f"{label_name}/{f.name}", "label": label,
                           "n_nodes": len(parent), "xml_bytes": f.stat().st_size,
                           "parse_s": t1 - t0, **t})
    return np.asarray(X), np.asarray(y), names, type_lists, timing, errors
