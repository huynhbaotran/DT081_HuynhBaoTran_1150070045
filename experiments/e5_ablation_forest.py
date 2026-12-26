"""TN5 - Ablation theo nhom dac trung va Rung ngau nhien, cung tap train 01-06 nhu R1.

no_<nhom> : LightGBM giong het R1 nhung KHONG duoc dung nhom dac trung do (feature_contri = 0)
forest    : Rung ngau nhien (che do rf cua LightGBM, 150 cay)
Du lieu chi chia khoang (binning) mot lan va dung lai cho moi lan huan luyen.
Ket qua: artifacts/e5_ablation_forest/preds/ va results.json
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import numpy as np

from dt081.config import CFG, peak_memory_mb, save_json, start_run
from dt081.ember_data import feature_groups, load_split

SMOKE = "--smoke" in sys.argv
OUT, LOG = start_run("e5_smoke" if SMOKE else "e5_ablation_forest")
for d in ("preds", "models"):
    (OUT / d).mkdir(exist_ok=True)
ABLATE = ("header", "datadirectories", "histogram", "imports", "strings", "byteentropy", "section")
FOREST = {"boosting": "rf", "bagging_fraction": 0.632, "bagging_freq": 1, "num_leaves": 255,
          "feature_fraction": 0.2, "lambda_l2": 0.0, "min_data_in_leaf": 20}


def main():
    X, y, _ = load_split("train", with_meta=False)
    if SMOKE:
        k = np.sort(np.random.default_rng(0).choice(len(y), 12000, replace=False)); X, y = np.asarray(X[k]), y[k]
    groups = feature_groups()
    base = dict(CFG["lightgbm"], num_threads=6)
    t = time.time()
    ds = lgb.Dataset(X, label=y, params={"max_bin": base["max_bin"], "feature_pre_filter": False},
                     free_raw_data=True).construct()
    LOG.info("Chia khoang du lieu: %.1fs, RAM dinh %.0f MB", time.time() - t, peak_memory_mb() or -1)
    variants = {"forest": FOREST}
    for g in ABLATE:
        variants[f"no_{g}"] = {"feature_contri": [0.0 if v == g else 1.0 for v in groups]}
    boosters, info = {}, {}
    for seed in CFG["seeds"]:  # xong seed 0 cua moi bien the truoc
        for name, extra in variants.items():
            key, mf = f"{name}_s{seed}", OUT / "models" / f"{name}_s{seed}.txt"
            t = time.time()
            b = lgb.train(dict(base, seed=seed, **extra) if not set(extra) & set(base) else {**base, "seed": seed, **extra},
                          ds, num_boost_round=5 if SMOKE else CFG["lightgbm_rounds"])
            b.save_model(str(mf))
            if name.startswith("no_"):
                assert b.feature_importance()[groups == name[3:]].sum() == 0, "nhom bi loai van duoc dung"
            boosters[key] = b
            info[key] = {"train_s": time.time() - t, "model_bytes": mf.stat().st_size}
            save_json(info, OUT / "results.json")
            LOG.info("%s: %.1fs", key, info[key]["train_s"])
    del ds
    for split in ("validation", "drift", "test"):
        Xs, ys, _ = load_split(split, with_meta=False)
        N = 5000 if SMOKE else len(ys)
        P = {k: np.empty(N, np.float32) for k in boosters}
        for s in range(0, N, 20000):
            block = np.asarray(Xs[s:min(s + 20000, N)], np.float32)
            for k, b in boosters.items():
                P[k][s:s + len(block)] = b.predict(block, num_threads=6)
        for k, p in P.items():
            np.save(OUT / "preds" / f"{k}_{split}.npy", p)
        LOG.info("Du doan %s xong", split)
    LOG.info("Xong.")


if __name__ == "__main__":
    main()
