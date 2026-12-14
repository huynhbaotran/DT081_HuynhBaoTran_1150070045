"""TN3-5 - Han che 2 (chia ngau nhien -> "biet truoc de") va 3 (doi tuong hep) tren EMBER 2018.

R1 temporal_baseline : train 01-06/2018                        (baseline, chia theo thoi gian)
R2 random_split      : 303,971 mau NGAU NHIEN tu 01-10/2018,    (giong cach chia cua bai bao)
                       holdout ngau nhien 149,183 mau
R3 cumulative_01_08  : train 01-08/2018                        (retrain cong don)
R4 sliding_03_08     : train 03-08/2018                        (cua so truot, co tuong duong R1)

Moi cau hinh x 3 seed. Danh gia: validation, drift (09-10), test (11-12), tung thang, holdout ngau nhien.
Nguong cua R1 chon tren validation (FPR 1%, 0.1%, Youden) roi ap nguyen sang cac thang sau.
Bootstrap 95% CI va bootstrap ghep cap cho chenh lech R4/R3 - R1.
Ket qua: artifacts/e3_ember_temporal/
"""
import gc
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from dt081.config import CFG, peak_memory_mb, save_json, start_run
from dt081.ember_data import load_split, predict_batches
from dt081.metrics import (bootstrap_ci, ranking_metrics, threshold_for_fpr, threshold_metrics,
                           threshold_youden, tpr_at_fpr)

OUT, LOG = start_run("e3_ember_temporal")
PRED = OUT / "preds"
PRED.mkdir(exist_ok=True)
MODELS = OUT / "models"
MODELS.mkdir(exist_ok=True)
FPRS = tuple(CFG["fpr_targets"])

DATA = {s: load_split(s) for s in ("train", "validation", "drift", "test")}


def months(split):
    return DATA[split][2]["month"].to_numpy()


def train_parts(run: str, seed: int):
    """Tra ve danh sach (split, chi so dong) dung de huan luyen."""
    if run == "temporal_baseline":
        return [("train", None)]
    if run == "cumulative_01_08":
        return [("train", None), ("validation", None)]
    if run == "sliding_03_08":
        idx = np.where(months("train") >= "2018-03")[0]
        return [("train", idx), ("validation", None)]
    if run == "random_split":
        return random_split(seed)["train"]
    raise ValueError(run)


_RANDOM_CACHE = {}


def random_split(seed: int):
    if seed in _RANDOM_CACHE:
        return _RANDOM_CACHE[seed]
    split_of = np.concatenate([np.full(len(DATA[s][1]), k) for k, s in enumerate(("train", "validation", "drift"))])
    row_of = np.concatenate([np.arange(len(DATA[s][1])) for s in ("train", "validation", "drift")])
    y_pool = np.concatenate([DATA[s][1] for s in ("train", "validation", "drift")])
    n_tr = CFG["expected_counts"]["train"]
    n_te = CFG["expected_counts"]["drift"]
    idx_tr, idx_rest = train_test_split(np.arange(len(y_pool)), train_size=n_tr, random_state=seed,
                                        stratify=y_pool)
    idx_te, _ = train_test_split(idx_rest, train_size=n_te, random_state=seed, stratify=y_pool[idx_rest])
    names = ("train", "validation", "drift")

    def to_parts(ix):
        return [(names[k], np.sort(row_of[ix[split_of[ix] == k]])) for k in range(3)
                if (split_of[ix] == k).any()]

    _RANDOM_CACHE[seed] = {"train": to_parts(idx_tr), "holdout": to_parts(idx_te)}
    return _RANDOM_CACHE[seed]


CACHE = OUT / "cache"


def materialize(parts, name):
    """Ghep cac dong can dung thanh MOT memmap lien mach tren dia (doc tuan tu -> nhanh,
    khong can nap het vao RAM). Tap train goc 01-06 dung truc tiep, khong can chep."""
    if len(parts) == 1 and parts[0][1] is None:
        X, y, _ = DATA[parts[0][0]]
        return X, y, None
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"X_{name}.npy"
    n = int(sum(len(DATA[s][1]) if i is None else len(i) for s, i in parts))
    ys = []
    out = np.lib.format.open_memmap(f, mode="w+", dtype=np.float32, shape=(n, CFG["n_features"]))
    pos = 0
    for s, idx in parts:
        X, y, _ = DATA[s]
        idx = np.arange(len(y)) if idx is None else np.sort(idx)
        for b in range(0, len(idx), 20000):
            rows = idx[b:b + 20000]
            out[pos:pos + len(rows)] = X[rows]
            pos += len(rows)
        ys.append(y[idx])
    out.flush()
    del out
    return np.load(f, mmap_mode="r"), np.concatenate(ys), f


def fit(run: str, seed: int) -> tuple[lgb.Booster, dict]:
    model_file = MODELS / f"{run}_s{seed}.txt"
    parts = train_parts(run, seed)
    n_train = int(sum(len(DATA[s][1]) if i is None else len(i) for s, i in parts))
    if model_file.exists():
        LOG.info("Nap mo hinh da co: %s", model_file.name)
        return lgb.Booster(model_file=str(model_file)), {"n_train": n_train, "train_s": None, "cached": True}
    t0 = time.time()
    Xtr, ytr, cache_file = materialize(parts, f"{run}_s{seed}" if run == "random_split" else run)
    prep_s = time.time() - t0
    params = dict(CFG["lightgbm"], seed=seed)
    t = time.time()
    ds = lgb.Dataset(Xtr, label=ytr, params={"max_bin": params["max_bin"]}, free_raw_data=True)
    booster = lgb.train(params, ds, num_boost_round=CFG["lightgbm_rounds"])
    train_s = time.time() - t
    booster.save_model(str(model_file))
    del ds, Xtr
    gc.collect()
    if cache_file is not None and run == "random_split":
        cache_file.unlink(missing_ok=True)  # moi seed mot file ~2.9 GB: xoa sau khi dung
    LOG.info("  (chuan bi du lieu %.1fs)", prep_s)
    LOG.info("Huan luyen %s seed=%d: %d mau, %.1fs, RAM dinh %.0f MB", run, seed, n_train, train_s,
             peak_memory_mb() or -1)
    return booster, {"n_train": n_train, "train_s": train_s, "cached": False,
                     "model_bytes": model_file.stat().st_size}


def predict(booster, run, seed, split, idx=None, tag=None):
    tag = tag or split
    f = PRED / f"{run}_s{seed}_{tag}.npy"
    if f.exists():
        return np.load(f)
    X = DATA[split][0]
    t = time.time()
    p = predict_batches(booster, X, idx)
    LOG.info("  du doan %s/%s: %d mau, %.2fs (%.4f ms/mau)", run, tag, len(p), time.time() - t,
             1000 * (time.time() - t) / len(p))
    np.save(f, p)
    return p


def eval_block(y, p, thresholds: dict | None = None) -> dict:
    r = ranking_metrics(y, p, FPRS)
    r["at_0.5"] = threshold_metrics(y, p, 0.5)
    if thresholds:
        for k, th in thresholds.items():
            r[f"at_{k}"] = threshold_metrics(y, p, th)
    return r


def main():
    runs = ["temporal_baseline", "random_split", "cumulative_01_08", "sliding_03_08"]
    results, rows = {}, []
    for run in runs:
        for seed in CFG["seeds"]:
            booster, info = fit(run, seed)
            key = f"{run}_s{seed}"
            res = {"run": run, "seed": seed, **info, "eval": {}}
            # nguong chon tren validation (chi co nghia khi validation la tuong lai cua train)
            thresholds = None
            if run == "temporal_baseline":
                yv = DATA["validation"][1]
                pv = predict(booster, run, seed, "validation")
                thresholds = {"val_fpr_0.01": threshold_for_fpr(yv, pv, 0.01),
                              "val_fpr_0.001": threshold_for_fpr(yv, pv, 0.001),
                              "val_youden": threshold_youden(yv, pv)}
                res["thresholds_from_validation"] = thresholds
                res["eval"]["validation"] = eval_block(yv, pv, thresholds)
            eval_sets = ["drift", "test"] if run != "random_split" else ["test"]
            for s in eval_sets:
                y = DATA[s][1]
                p = predict(booster, run, seed, s)
                res["eval"][s] = eval_block(y, p, thresholds)
                mm = months(s)
                for m in np.unique(mm):
                    k = mm == m
                    res["eval"][f"month_{m}"] = eval_block(y[k], p[k], thresholds)
            if run == "random_split":
                # holdout ngau nhien (cung phan phoi voi train) = uoc luong "lac quan" kieu bai bao
                ys, ps = [], []
                for s, idx in random_split(seed)["holdout"]:
                    ys.append(DATA[s][1][idx])
                    ps.append(predict(booster, run, seed, s, idx, tag=f"holdout_{s}"))
                res["eval"]["random_holdout"] = eval_block(np.concatenate(ys), np.concatenate(ps))
            if run == "temporal_baseline":
                # them cac thang cua validation de ve duong suy giam lien tuc 07 -> 12
                yv, pv = DATA["validation"][1], predict(booster, run, seed, "validation")
                mv = months("validation")
                for m in np.unique(mv):
                    k = mv == m
                    res["eval"][f"month_{m}"] = eval_block(yv[k], pv[k], thresholds)
            results[key] = res
            for setname, ev in res["eval"].items():
                rows.append({"run": run, "seed": seed, "set": setname, "n": ev["n"],
                             "roc_auc": ev["roc_auc"], "pr_auc": ev["pr_auc"],
                             "tpr_at_fpr_0.001": ev["tpr_at_fpr_0.001"],
                             "tpr_at_fpr_0.01": ev["tpr_at_fpr_0.01"],
                             "f1_at_0.5": ev["at_0.5"]["f1"], "fpr_at_0.5": ev["at_0.5"]["fpr"],
                             "recall_at_0.5": ev["at_0.5"]["recall"],
                             "fpr_at_val_thr_0.01": ev.get("at_val_fpr_0.01", {}).get("fpr"),
                             "tpr_at_val_thr_0.01": ev.get("at_val_fpr_0.01", {}).get("recall")})
            save_json(results, OUT / "results_runs.json")
            pd.DataFrame(rows).to_csv(OUT / "metrics_long.csv", index=False)
            del booster
            gc.collect()

    # ---- Bootstrap CI (seed 0) va bootstrap ghep cap ----
    n_iter = CFG["bootstrap_iterations"]
    boot = {}
    for s in ("drift", "test"):
        y = DATA[s][1]
        base = np.load(PRED / f"temporal_baseline_s0_{s}.npy")
        boot[s] = {"temporal_baseline": {
            "roc_auc": bootstrap_ci(y, base, lambda a, b: ranking_metrics(a, b, ())["roc_auc"], n_iter),
            "tpr_at_fpr_0.01": bootstrap_ci(y, base, lambda a, b: tpr_at_fpr(a, b, 0.01), n_iter)}}
        for other in ("cumulative_01_08", "sliding_03_08"):
            q = np.load(PRED / f"{other}_s0_{s}.npy")
            boot[s][f"{other}_minus_baseline"] = paired_bootstrap(y, base, q, n_iter)
        LOG.info("Bootstrap %s: %s", s, {k: v for k, v in boot[s].items()})
    save_json(boot, OUT / "bootstrap.json")
    LOG.info("Xong.")


def paired_bootstrap(y, p_a, p_b, n_iter, seed=0):
    """Chenh lech (b - a) cua AUC va TPR@1%FPR tren CUNG mau bootstrap."""
    rng = np.random.default_rng(seed)
    n = len(y)
    d_auc, d_tpr = np.empty(n_iter), np.empty(n_iter)
    from sklearn.metrics import roc_auc_score
    for i in range(n_iter):
        k = rng.integers(0, n, n)
        d_auc[i] = roc_auc_score(y[k], p_b[k]) - roc_auc_score(y[k], p_a[k])
        d_tpr[i] = tpr_at_fpr(y[k], p_b[k], 0.01) - tpr_at_fpr(y[k], p_a[k], 0.01)

    def pack(point, v):
        lo, hi = np.quantile(v, [0.025, 0.975])
        return {"point": float(point), "ci_low": float(lo), "ci_high": float(hi),
                "p_value_two_sided": float(min(1.0, 2 * min((v <= 0).mean(), (v >= 0).mean())))}

    from sklearn.metrics import roc_auc_score as auc
    return {"delta_roc_auc": pack(auc(y, p_b) - auc(y, p_a), d_auc),
            "delta_tpr_at_fpr_0.01": pack(tpr_at_fpr(y, p_b, 0.01) - tpr_at_fpr(y, p_a, 0.01), d_tpr)}


if __name__ == "__main__":
    main()
