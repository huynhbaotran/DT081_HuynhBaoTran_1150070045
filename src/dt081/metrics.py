"""Cac do do danh gia dung chung.

- TPR tai FPR thap: ty le phat hien ma doc khi chi chap nhan ty le bao dong nham
  rat thap (0.1%, 1%), la chi so quan trong nhat trong van hanh thuc te.
- Chon nguong: Youden (bai bao dung), ham chi phi, hoac FPR muc tieu.
  Nguong PHAI duoc chon tren tap validation, roi ap nguyen sang tap sau
  (khong duoc chon tren tap test -> "biet truoc de").
- Bootstrap: lay mau lai tap danh gia de uoc luong khoang tin cay 95%.
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score, average_precision_score, confusion_matrix, f1_score,
    precision_score, recall_score, roc_auc_score, roc_curve,
)


def tpr_at_fpr(y, p, fpr_max: float) -> float:
    fpr, tpr, _ = roc_curve(y, p)
    ok = fpr <= fpr_max
    return float(tpr[ok].max()) if ok.any() else 0.0


def threshold_for_fpr(y, p, fpr_max: float) -> float:
    """Nguong nho nhat sao cho FPR tren (y, p) khong vuot fpr_max."""
    neg = np.sort(np.asarray(p, dtype=np.float64)[np.asarray(y) == 0])[::-1]
    k = int(np.floor(fpr_max * len(neg)))
    if k >= len(neg):
        return 0.0
    # du doan duong tinh khi p >= nguong; dat nguong ngay tren diem cua mau am
    # thu k+1 de toi da k mau am bi bao nham.
    return float(np.nextafter(neg[k], np.inf))


def threshold_youden(y, p) -> float:
    fpr, tpr, thr = roc_curve(y, p)
    j = np.argmax(tpr - fpr)
    return float(min(thr[j], 1.0))


def threshold_cost(y, p, c_fp: float = 10.0, c_fn: float = 1.0) -> float:
    """Nguong toi thieu hoa C = c_fp*FPR + c_fn*FNR (bai bao, Eq. 13)."""
    fpr, tpr, thr = roc_curve(y, p)
    cost = c_fp * fpr + c_fn * (1 - tpr)
    return float(min(thr[np.argmin(cost)], 1.0))


def threshold_metrics(y, p, threshold: float) -> dict:
    pred = (np.asarray(p) >= threshold).astype(np.int8)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(y, pred)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "fpr": float(fp / (fp + tn)) if (fp + tn) else 0.0,
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def ranking_metrics(y, p, fpr_targets=(0.001, 0.01)) -> dict:
    out = {
        "n": int(len(y)),
        "n_malware": int(np.sum(y)),
        "roc_auc": float(roc_auc_score(y, p)),
        "pr_auc": float(average_precision_score(y, p)),
    }
    for f in fpr_targets:
        out[f"tpr_at_fpr_{f:g}"] = tpr_at_fpr(y, p, f)
    return out


def bootstrap_ci(y, p, fn, n_iter: int = 1000, seed: int = 0, alpha: float = 0.05) -> dict:
    """Khoang tin cay bootstrap (percentile) cho mot ham fn(y, p) -> float."""
    y = np.asarray(y)
    p = np.asarray(p)
    rng = np.random.default_rng(seed)
    n = len(y)
    vals = np.empty(n_iter)
    for i in range(n_iter):
        idx = rng.integers(0, n, n)
        vals[i] = fn(y[idx], p[idx])
    lo, hi = np.quantile(vals, [alpha / 2, 1 - alpha / 2])
    return {"point": float(fn(y, p)), "ci_low": float(lo), "ci_high": float(hi),
            "std": float(vals.std(ddof=1))}


def mean_std(values) -> dict:
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "std": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


# ----------------------------------------------------------------------------
# Bootstrap nhanh: sap xep diem mot lan, moi lan lap chi dem trong so va cong don
# ----------------------------------------------------------------------------
class SortedScores:
    """Tinh AUC va TPR tai FPR thap co trong so ma khong phai sap xep lai."""

    def __init__(self, y, p):
        order = np.argsort(-np.asarray(p, dtype=np.float64), kind="stable")
        self.order = order
        s = np.asarray(p, dtype=np.float64)[order]
        self.pos = np.asarray(y)[order] == 1
        self.ends = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]  # cuoi moi nhom diem bang nhau

    def evaluate(self, counts=None, fpr_max: float = 0.01) -> tuple[float, float]:
        w = np.ones(len(self.order)) if counts is None else counts[self.order].astype(np.float64)
        tp = np.r_[0.0, np.cumsum(w * self.pos)[self.ends]]
        fp = np.r_[0.0, np.cumsum(w * ~self.pos)[self.ends]]
        tpr, fpr = tp / tp[-1], fp / fp[-1]
        auc = float(np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2))
        return auc, float(tpr[np.searchsorted(fpr, fpr_max, side="right") - 1])


def paired_bootstrap_fast(y, p_a, p_b, n_iter: int = 1000, seed: int = 0, fpr_max: float = 0.01) -> dict:
    """Khoang tin cay 95% cua chenh lech (b - a) tren CUNG mau bootstrap."""
    a, b = SortedScores(y, p_a), SortedScores(y, p_b)
    rng = np.random.default_rng(seed)
    n = len(y)
    d = np.empty((n_iter, 2))
    for i in range(n_iter):
        c = np.bincount(rng.integers(0, n, n), minlength=n)
        d[i] = np.subtract(b.evaluate(c, fpr_max), a.evaluate(c, fpr_max))
    point = np.subtract(b.evaluate(None, fpr_max), a.evaluate(None, fpr_max))
    lo, hi = np.quantile(d, [0.025, 0.975], axis=0)
    return {k: {"point": float(point[j]), "ci_low": float(lo[j]), "ci_high": float(hi[j])}
            for j, k in enumerate(("delta_roc_auc", "delta_tpr_at_fpr"))}


def calibration_error(y, p, bins: int = 15) -> float:
    """ECE: trung binh co trong so cua |ty le ma doc thuc te - xac suat du doan| theo khoang deu."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    b = np.minimum((p * bins).astype(int), bins - 1)
    n = np.bincount(b, minlength=bins)
    sy, sp = np.bincount(b, y, bins), np.bincount(b, p, bins)
    return float(np.abs(sy - sp)[n > 0].sum() / len(y))
