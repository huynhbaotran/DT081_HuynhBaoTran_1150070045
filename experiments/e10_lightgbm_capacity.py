"""TN bo sung - LightGBM kem mang no-ron o FPR 1% co phai do mo hinh con nho?

Giu nguyen moi tham so cua R1 (31 la, max_bin 31, learning_rate 0.05), CHI tang so cay toi 1000.
Danh gia cung mot booster tai 150, 300, 600, 1000 cay. Diem 150 cay KHONG trung tung mau voi R1
vi feature_pre_filter = False (nhu e5) lam doi tap dac trung duoc chon ngau nhien, nhung trung binh tuong duong.
So cay KHONG duoc chon theo tap drift hoac test: bao cao ca duong cong.
Ket qua: artifacts/e10_lightgbm_capacity/results.json va preds/
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import numpy as np
from sklearn.metrics import roc_auc_score

from dt081.config import CFG, path, save_json, start_run
from dt081.ember_data import load_split

SMOKE = "--smoke" in sys.argv
OUT, LOG = start_run("e10_smoke" if SMOKE else "e10_lightgbm_capacity")
(OUT / "preds").mkdir(exist_ok=True)
(OUT / "models").mkdir(exist_ok=True)
ROUNDS = (5, 10) if SMOKE else (150, 300, 600, 1000)


def tpr_at_fpr(y, p, fpr):
    """TPR tai nguong nho nhat co FPR <= muc cho phep (p >= nguong la doc hai)."""
    neg = np.sort(p[y == 0])[::-1]
    thr = np.nextafter(neg[int(np.floor(fpr * len(neg)))], np.inf)
    return float((p[y == 1] >= thr).mean())


def main():
    X, y, _ = load_split("train", with_meta=False)
    if SMOKE:
        k = np.sort(np.random.default_rng(0).choice(len(y), 12000, replace=False)); X, y = np.asarray(X[k]), y[k]
    base = dict(CFG["lightgbm"])
    ds = lgb.Dataset(X, label=y, params={"max_bin": base["max_bin"], "feature_pre_filter": False},
                     free_raw_data=True).construct()
    boosters, res = {}, {"train_s": {}, "model_bytes": {}, "metrics": {}, "max_abs_diff_150_vs_R1": {}}
    for seed in CFG["seeds"]:
        t = time.time()
        b = lgb.train(dict(base, seed=seed), ds, num_boost_round=ROUNDS[-1])
        f = OUT / "models" / f"s{seed}.txt"
        b.save_model(str(f))
        boosters[seed] = b
        res["train_s"][seed], res["model_bytes"][seed] = time.time() - t, f.stat().st_size
        LOG.info("seed %d: %.1fs", seed, time.time() - t)
    del ds
    for split in ("validation", "drift", "test"):
        Xs, ys, _ = load_split(split, with_meta=False)
        N = 5000 if SMOKE else len(ys)
        ys = np.asarray(ys[:N])
        P = {(s, r): np.empty(N, np.float32) for s in boosters for r in ROUNDS}
        for a in range(0, N, 20000):
            block = np.asarray(Xs[a:min(a + 20000, N)], np.float32)
            for s, b in boosters.items():
                raw = np.zeros(len(block)); prev = 0
                for r in ROUNDS:  # cong don diem tho de khong tinh lai cay cu
                    raw += b.predict(block, raw_score=True, start_iteration=prev, num_iteration=r - prev)
                    prev = r
                    P[s, r][a:a + len(block)] = 1 / (1 + np.exp(-raw))
        for (s, r), p in P.items():
            np.save(OUT / "preds" / f"r{r}_s{s}_{split}.npy", p)
            if len(np.unique(ys)) == 2:
                res["metrics"].setdefault(str(r), {}).setdefault(split, {})[s] = {
                    "roc_auc": float(roc_auc_score(ys, p)), "tpr_at_fpr_0.01": tpr_at_fpr(ys, p, .01),
                    "tpr_at_fpr_0.001": tpr_at_fpr(ys, p, .001)}
            if r == 150:
                q = np.load(path("artifacts") / "e3_ember_temporal" / "preds" / f"temporal_baseline_s{s}_{split}.npy")
                res["max_abs_diff_150_vs_R1"][f"s{s}_{split}"] = float(np.abs(p - q).max())
        save_json(res, OUT / "results.json")
        LOG.info("%s xong", split)
    LOG.info("Xong. Chenh voi R1 tai 150 cay: %s", res["max_abs_diff_150_vs_R1"])


if __name__ == "__main__":
    main()
