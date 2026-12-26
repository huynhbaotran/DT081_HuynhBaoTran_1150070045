"""TN4 - So sanh voi cac ho mo hinh da khao sat tren CUNG du lieu va CUNG cach chia theo thoi gian.

lr_l1 : Hoi quy Logistic phat L1, C = 10 (bo phan loai cua Rose va cs., 2025), toi uu bang SGD
mlp   : mang no-ron 2 lop an (huong cua Saxe va Berlin, 2015, thu gon cho CPU)
Du lieu doc theo khoi tu dia nen chay duoc khi RAM trong duoi 1 GB. Bien doi sign(x)*log(1+|x|)
va chuan hoa, trung binh va do lech chuan CHI tinh tren tap train.
Ket qua: artifacts/e4_model_comparison/preds/<mo hinh>_s<seed>_<tap>.npy va results.json
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import joblib
import numpy as np
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import roc_auc_score
from sklearn.neural_network import MLPClassifier

from dt081.config import CFG, peak_memory_mb, save_json, start_run
from dt081.ember_data import load_split

SMOKE = "--smoke" in sys.argv
OUT, LOG = start_run("e4_smoke" if SMOKE else "e4_model_comparison")
PRED = OUT / "preds"
PRED.mkdir(exist_ok=True)
BLOCK, EPOCHS = 8192, 5


def slog(x):
    x = np.asarray(x, dtype=np.float32)
    return np.copysign(np.log1p(np.abs(x)), x)


def prepare(X, y):
    """Ghi tap train da xao tron, bien doi, chuan hoa thanh file float16 (doc tuan tu)."""
    n = len(y)
    s1 = np.zeros(X.shape[1]); s2 = np.zeros(X.shape[1])
    for b in range(0, n, 20000):
        z = slog(X[b:b + 20000])
        s1 += z.sum(0, dtype=np.float64); s2 += np.square(z, dtype=np.float64).sum(0)
    mean = s1 / n
    std = np.sqrt(np.maximum(s2 / n - mean ** 2, 0))
    std[std < 1e-6] = 1.0
    mean, std = mean.astype(np.float32), std.astype(np.float32)
    f = OUT / "X_train_std.npy"
    Z = np.lib.format.open_memmap(f, mode="w+", dtype=np.float16, shape=X.shape[:1] + X.shape[1:])
    dest = np.random.default_rng(123).permutation(n)  # dong i cua X -> vi tri dest[i]
    ys = np.empty(n, np.int8); ys[dest] = y
    for b in range(0, n, 20000):
        d = dest[b:b + 20000]; o = np.argsort(d)
        Z[d[o]] = np.clip((slog(X[b:b + 20000]) - mean) / std, -10, 10)[o]
    Z.flush(); del Z
    return f, ys, mean, std


def main():
    X, y, _ = load_split("train", with_meta=False)
    if SMOKE:
        k = np.sort(np.random.default_rng(0).choice(len(y), 12000, replace=False)); X, y = X[k], y[k]
    t = time.time()
    f, ys, mean, std = prepare(X, y)
    LOG.info("Chuan bi du lieu: %.1fs", time.time() - t)
    n = len(ys)
    Z = np.load(f, mmap_mode="r")
    Xv, yv, _ = load_split("validation", with_meta=False)
    kv = np.sort(np.random.default_rng(0).choice(len(yv), 10000, replace=False))
    Zv, yv = np.clip((slog(Xv[kv]) - mean) / std, -10, 10), yv[kv]

    makers = {
        "lr_l1": lambda s: SGDClassifier(loss="log_loss", penalty="l1", alpha=1 / (10 * n), average=True,
                                         learning_rate="invscaling", eta0=0.01, power_t=0.25, random_state=s),
        "mlp": lambda s: MLPClassifier((512, 256), alpha=1e-4, batch_size=512, learning_rate_init=5e-4,
                                       random_state=s)}
    models, info = {}, {}
    for name, make in makers.items():
        for seed in CFG["seeds"]:
            m, rng, t = make(seed), np.random.default_rng(seed), time.time()
            curve = []
            for _ in range(EPOCHS):
                for b in rng.permutation(np.arange(0, n, BLOCK)):
                    zb, yb = np.asarray(Z[b:b + BLOCK], np.float32), ys[b:b + BLOCK]
                    o = rng.permutation(len(yb))
                    m.partial_fit(zb[o], yb[o], classes=[0, 1])
                curve.append(float(roc_auc_score(yv, m.predict_proba(Zv)[:, 1])))
            train_s = time.time() - t
            mf = OUT / f"{name}_s{seed}.joblib"
            joblib.dump(m, mf)
            models[f"{name}_s{seed}"] = m
            info[f"{name}_s{seed}"] = {"train_s": train_s, "val_auc_per_epoch": curve,
                                       "model_bytes": mf.stat().st_size,
                                       "nonzero_coef": int((m.coef_ != 0).sum()) if name == "lr_l1" else None}
            LOG.info("%s seed=%d: %.1fs, AUC validation (mau 10.000) theo epoch: %s", name, seed, train_s,
                     np.round(curve, 4))
            save_json(info, OUT / "results.json")
    del Z
    f.unlink()  # file tam do chinh script nay tao

    for split in ("validation", "drift", "test"):
        Xs, y_s, _ = load_split(split, with_meta=False)
        N = 5000 if SMOKE else len(y_s)
        P = {k: np.empty(N, np.float32) for k in models}
        for b in range(0, N, 10000):
            z = np.clip((slog(Xs[b:min(b + 10000, N)]) - mean) / std, -10, 10)
            for k, m in models.items():
                P[k][b:b + len(z)] = m.predict_proba(z)[:, 1]
        for k, p in P.items():
            np.save(PRED / f"{k}_{split}.npy", p)
        LOG.info("Du doan %s xong, RAM dinh %.0f MB", split, peak_memory_mb() or -1)
    LOG.info("Xong.")


if __name__ == "__main__":
    main()
