"""TN7 - Hieu chinh xac suat, cap nhat nguong va kiem dinh so sanh mo hinh (chay sau TN3, TN4, TN5).

1. Bang so sanh Logistic L1, mang no-ron, rung ngau nhien, LightGBM (R1) tren cung cach chia,
   kem bootstrap ghep cap voi R1 (seed 0, tap test).
2. Ablation: thay doi AUC va TPR@1% khi bo tung nhom dac trung.
3. Hieu chinh xac suat cua R1: Platt va isotonic hoc tren validation, do Brier va ECE o tuong lai.
4. Cap nhat nguong: nguong FPR 1% cua thang t lay tu mau lanh tinh thang t-1, khong hoc lai mo hinh.
Ket qua: artifacts/e8_calibration_threshold/results.json
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from dt081.config import CFG, path, save_json, start_run
from dt081.ember_data import load_split
from dt081.metrics import (calibration_error, mean_std, paired_bootstrap_fast, ranking_metrics,
                           threshold_for_fpr, threshold_metrics)

OUT, LOG = start_run("e8_calibration_threshold")
A = path("artifacts")
SPLITS = ("validation", "drift", "test")
Y, M = {}, {}
for s in SPLITS:
    _, Y[s], meta = load_split(s)
    M[s] = meta["month"].to_numpy()
SEEDS = CFG["seeds"]


def pred(model, seed, split):
    if model in ("temporal_baseline", "cumulative_01_08", "sliding_03_08"):
        d = "e3_ember_temporal"
    else:
        d = "e4_model_comparison" if model in ("lr_l1", "mlp") else "e5_ablation_forest"
    return np.load(A / d / "preds" / f"{model}_s{seed}_{split}.npy")


def summarize(dicts):
    return {k: mean_std([d[k] for d in dicts]) for k in dicts[0]}


def model_row(model):
    res = {s: [] for s in SPLITS}
    for seed in SEEDS:
        thr = threshold_for_fpr(Y["validation"], pred(model, seed, "validation"), 0.01)
        for s in SPLITS:
            p = pred(model, seed, s)
            r = ranking_metrics(Y[s], p, tuple(CFG["fpr_targets"]))
            fixed = threshold_metrics(Y[s], p, thr)
            r.update(f1_05=threshold_metrics(Y[s], p, 0.5)["f1"], fpr_fixed=fixed["fpr"], tpr_fixed=fixed["recall"])
            res[s].append(r)
    return {s: summarize(v) for s, v in res.items()}


def boot(model, split):
    b = paired_bootstrap_fast(Y[split], pred("temporal_baseline", 0, split), pred(model, 0, split),
                              CFG["bootstrap_iterations"])
    return f"{model}|{split}", b


def logit(p):
    p = np.clip(p.astype(np.float64), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)).reshape(-1, 1)


def calibration():
    rows = {m: {s: [] for s in SPLITS[1:]} for m in ("raw", "platt", "isotonic")}
    curve = {}
    for seed in SEEDS:
        pv, yv = pred("temporal_baseline", seed, "validation"), Y["validation"]
        platt = LogisticRegression(C=1e6).fit(logit(pv), yv)
        iso = IsotonicRegression(out_of_bounds="clip").fit(pv, yv)
        for s in SPLITS[1:]:
            p, y = pred("temporal_baseline", seed, s), Y[s]
            for m, q in (("raw", p), ("platt", platt.predict_proba(logit(p))[:, 1]), ("isotonic", iso.predict(p))):
                rows[m][s].append({"brier": float(np.mean((q - y) ** 2)), "ece": calibration_error(y, q)})
                if seed == 0:
                    b = np.minimum((q * 10).astype(int), 9)
                    n = np.bincount(b, minlength=10)
                    curve[f"{m}|{s}"] = {"pred": (np.bincount(b, q, 10) / np.maximum(n, 1)).tolist(),
                                         "true": (np.bincount(b, y, 10) / np.maximum(n, 1)).tolist(), "n": n.tolist()}
    return {"metrics": {m: {s: summarize(v) for s, v in d.items()} for m, d in rows.items()}, "curve_seed0": curve}


def threshold_update():
    """co_dinh: nguong tu validation. thang_truoc: nguong tu mau lanh tinh cua thang t-1."""
    y = np.concatenate([Y[s] for s in SPLITS]); m = np.concatenate([M[s] for s in SPLITS])
    y2 = np.concatenate([Y[s] for s in SPLITS[1:]]); m2 = np.concatenate([M[s] for s in SPLITS[1:]])
    res = {}

    def add(key, month, yy, pp, thr):
        r = threshold_metrics(yy, pp, thr)
        res.setdefault(key, {}).setdefault(month, []).append({"fpr": r["fpr"], "tpr": r["recall"], "threshold": thr})

    for seed in SEEDS:
        p = np.concatenate([pred("temporal_baseline", seed, s) for s in SPLITS])
        q = np.concatenate([pred("cumulative_01_08", seed, s) for s in SPLITS[1:]])
        fixed = threshold_for_fpr(Y["validation"], pred("temporal_baseline", seed, "validation"), 0.01)
        for prev, cur in (("2018-08", "2018-09"), ("2018-09", "2018-10"), ("2018-10", "2018-11"), ("2018-11", "2018-12")):
            k = m == cur
            add("R1 co_dinh", cur, y[k], p[k], fixed)
            add("R1 thang_truoc", cur, y[k], p[k], threshold_for_fpr(y[m == prev], p[m == prev], 0.01))
            if prev != "2018-08":  # R3 da hoc thang 08 nen khong duoc chon nguong tren thang do
                k2 = m2 == cur
                add("R3 thang_truoc", cur, y2[k2], q[k2], threshold_for_fpr(y2[m2 == prev], q[m2 == prev], 0.01))
    out = {k: {mo: summarize(v) for mo, v in d.items()} for k, d in res.items()}
    for k, d in res.items():  # trung binh 10-12 de ba cach so sanh tren cung cac thang
        per_seed = [{c: float(np.mean([d[mo][i][c] for mo in ("2018-10", "2018-11", "2018-12")])) for c in ("fpr", "tpr")}
                    for i in range(len(SEEDS))]
        out[k]["mean_10_12"] = summarize(per_seed)
    return out


def main():
    res = {"calibration": calibration(), "threshold_update": threshold_update()}
    LOG.info("Hieu chinh va nguong xong")
    models = ["temporal_baseline", "lr_l1", "mlp", "forest"]
    abl = [f"no_{g}" for g in ("header", "datadirectories", "histogram", "imports", "strings", "byteentropy", "section")]
    jobs = [(m, "test") for m in models[1:] + abl] + [("cumulative_01_08", "test"), ("sliding_03_08", "test")]
    with ThreadPoolExecutor(4) as ex:
        rows = dict(zip(models + abl, ex.map(model_row, models + abl)))
        res["bootstrap_vs_R1"] = dict(ex.map(lambda j: boot(*j), jobs))
    res["models"] = {m: rows[m] for m in models}
    res["ablation"] = {m: rows[m] for m in abl}
    save_json(res, OUT / "results.json")
    LOG.info("Xong.")


if __name__ == "__main__":
    main()
