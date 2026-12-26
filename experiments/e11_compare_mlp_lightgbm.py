"""TN bo sung - Vi sao mang no-ron tot hon LightGBM (R1) o FPR 1%? (chay sau e3, e4, e10)

1. Ty le phat hien theo ho ma doc, nguong co FPR 1% tren chinh tap dang xet, trung binh 3 seed.
2. LightGBM nhieu cay hon (e10) so voi mang no-ron: bootstrap ghep cap tung seed.
Ket qua: artifacts/e11_compare_mlp_lightgbm/results.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import numpy as np
import time

from dt081.config import CFG, path, save_json, start_run
from dt081.ember_data import load_split
from dt081.metrics import mean_std, paired_bootstrap_fast

OUT, LOG = start_run("e11_compare_mlp_lightgbm")
A = path("artifacts")


def hits(y, p, fpr=.01):
    neg = np.sort(p[y == 0])[::-1]
    return p >= np.nextafter(neg[int(fpr * len(neg))], np.inf)


def main():
    _, _, mt = load_split("train")
    ft = mt[mt.label == 1].avclass.value_counts()
    res = {"fixed_threshold": {}, "families": {}, "bootstrap_mlp_minus_lgb1000_test": {}}
    src = {"lgb150": "e3_ember_temporal/preds/temporal_baseline_s{s}_{sp}.npy",
           "lgb1000": "e10_lightgbm_capacity/preds/r1000_s{s}_{sp}.npy",
           "mlp": "e4_model_comparison/preds/mlp_s{s}_{sp}.npy"}
    # Nguong FPR 1% chon tren validation, giu nguyen tren drift va test (LightGBM 1000 cay)
    yv = np.asarray(load_split("validation")[1])
    thr = {s: np.nextafter(np.sort(q[yv == 0])[::-1][int(.01 * (yv == 0).sum())], np.inf) for s in CFG["seeds"]
           for q in [np.load(A / src["lgb1000"].format(s=s, sp="validation"))]}
    b = lgb.Booster(model_file=str(A / "e10_lightgbm_capacity" / "models" / "s0.txt"))
    block = np.asarray(load_split("test", with_meta=False)[0][:20000], np.float32)
    t = time.perf_counter(); b.predict(block)
    res["predict_ms_per_sample_batch20000_lgb1000"] = 1000 * (time.perf_counter() - t) / len(block)
    for sp in ("drift", "test"):
        _, y, m = load_split(sp)
        y = np.asarray(y)
        P = {k: [np.load(A / f.format(s=s, sp=sp)) for s in CFG["seeds"]] for k, f in src.items()}
        res["fixed_threshold"][sp] = {k: mean_std([float((p[y == c] >= thr[s]).mean()) for s, p in zip(CFG["seeds"], P["lgb1000"])])
                                      for k, c in (("fpr", 0), ("tpr", 1))}
        mal = m.assign(**{k: np.mean([hits(y, p) for p in v], 0) for k, v in P.items()})[y == 1]
        g = mal[mal.avclass != ""].groupby("avclass").agg(n=("mlp", "size"), **{k: (k, "mean") for k in src})
        g["n_train"] = [int(ft.get(f, 0)) for f in g.index]
        g = g.sort_values("n", ascending=False)
        res["families"][sp] = {"overall": {k: float(mal[k].mean()) for k in src},
                               "top": g.head(40).reset_index().to_dict(orient="records")}
        LOG.info("%s\n%s", sp, g.head(20).round(3))
        if sp == "test":
            for s in CFG["seeds"]:
                res["bootstrap_mlp_minus_lgb1000_test"][s] = paired_bootstrap_fast(
                    y, P["lgb1000"][s], P["mlp"][s], n_iter=CFG["bootstrap_iterations"])
    save_json(res, OUT / "results.json")
    LOG.info("%s", json.dumps(res["bootstrap_mlp_minus_lgb1000_test"], default=float))


if __name__ == "__main__":
    main()
