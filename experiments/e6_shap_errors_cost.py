"""TN6 - Giai thich (SHAP), phan tich loi va chi phi tren EMBER (can chay sau TN3).

1. Chi phi (han che 1): thoi gian vector hoa 1 mau tu dac trung tho, thoi gian du doan
   (theo lo va tung mau), kich thuoc mo hinh -> so voi 14.29 s / 40.26 s moi script cua bai bao.
2. SHAP (TreeSHAP qua LightGBM pred_contrib): tam quan trong theo dac trung & nhom,
   thay doi dong gop giua train (01-06) va drift (09-10), doi chieu voi PSI.
3. Phan tich loi: recall theo ho ma doc (avclass), ho "moi" (khong co trong train) vs ho da gap,
   FPR theo thang khi giu nguong chon tren validation.
Ket qua: artifacts/e6_shap_errors_cost/
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from dt081.config import CFG, path, peak_memory_mb, save_json, start_run
from dt081.ember_data import ember_extractor, feature_groups, load_split

OUT, LOG = start_run("e6_shap_errors_cost")
E3 = path("artifacts") / "e3_ember_temporal"
N_SHAP = 5000


def feature_names():
    g = feature_groups()
    names, count = [], {}
    for grp in g:
        k = count.get(grp, 0)
        names.append(f"{grp}[{k}]")
        count[grp] = k + 1
    return np.asarray(names)


def cost(booster):
    ext = ember_extractor()
    f = path("ember_raw") / "train_features_0.jsonl"
    t_json, t_vec, n = 0.0, 0.0, 0
    with f.open(encoding="utf-8") as fh:
        for line in fh:
            t0 = time.perf_counter()
            obj = json.loads(line)
            t1 = time.perf_counter()
            ext.process_raw_features(obj)
            t2 = time.perf_counter()
            t_json += t1 - t0
            t_vec += t2 - t1
            n += 1
            if n >= 5000:
                break
    X, _, _ = load_split("test", with_meta=False)
    block = np.asarray(X[:20000], dtype=np.float32)
    t = time.perf_counter()
    booster.predict(block)
    batch_ms = 1000 * (time.perf_counter() - t) / len(block)
    single = []
    for i in range(500):
        t = time.perf_counter()
        booster.predict(block[i:i + 1])
        single.append(1000 * (time.perf_counter() - t))
    runs = json.loads((E3 / "results_runs.json").read_text(encoding="utf-8"))
    train_s = [r["train_s"] for r in runs.values() if r["run"] == "temporal_baseline" and r["train_s"]]
    res = {
        "json_parse_ms_per_sample": 1000 * t_json / n,
        "vectorize_ms_per_sample": 1000 * t_vec / n,
        "predict_ms_per_sample_batch20000": batch_ms,
        "predict_ms_single_sample_median": float(np.median(single)),
        "predict_ms_single_sample_p95": float(np.quantile(single, .95)),
        "train_seconds_baseline_seeds": train_s,
        "model_file_bytes": (E3 / "models" / "temporal_baseline_s0.txt").stat().st_size,
        "peak_ram_mb_this_process": peak_memory_mb(),
        "note": ("Do tren dac trung tho JSON cua EMBER (khong gom buoc LIEF phan tich file PE goc, "
                 "khong xu ly file ma doc that)."),
        "paper_total_s_per_script": {"benign_mean": 14.29, "malicious_mean": 40.26,
                                     "malicious_max": 8689.13},
    }
    LOG.info("Chi phi: %s", res)
    return res


def shap_analysis(booster):
    names = feature_names()
    groups = feature_groups()
    rng = np.random.default_rng(0)
    out = {}
    contrib = {}
    for split in ("train", "drift"):
        X, _, _ = load_split(split, with_meta=False)
        idx = np.sort(rng.choice(X.shape[0], N_SHAP, replace=False))
        t = time.time()
        c = booster.predict(np.asarray(X[idx], dtype=np.float32), pred_contrib=True)[:, :-1]
        LOG.info("SHAP %s: %d mau, %.1fs", split, N_SHAP, time.time() - t)
        contrib[split] = c
    imp = np.abs(contrib["drift"]).mean(0)
    imp_train = np.abs(contrib["train"]).mean(0)
    shift = contrib["drift"].mean(0) - contrib["train"].mean(0)
    psi = pd.read_csv(path("artifacts") / "baseline_v1" / "feature_drift_psi.csv").set_index("feature_index")["psi"]
    psi = psi.reindex(range(len(names))).to_numpy()

    df = pd.DataFrame({"feature": names, "group": groups, "mean_abs_shap_drift": imp,
                       "mean_abs_shap_train": imp_train, "mean_shap_shift": shift, "psi": psi})
    df.to_csv(OUT / "shap_psi_per_feature.csv", index=False)
    used = df[df.mean_abs_shap_drift > 0]
    rho, p = spearmanr(used.psi, used.mean_abs_shap_drift)
    top = df.sort_values("mean_abs_shap_drift", ascending=False).head(20)
    grp = df.groupby("group").agg(mean_abs_shap_drift=("mean_abs_shap_drift", "sum"),
                                  mean_abs_shap_train=("mean_abs_shap_train", "sum"),
                                  abs_shift=("mean_shap_shift", lambda s: np.abs(s).sum()),
                                  n_features=("feature", "size"),
                                  n_psi_ge_0_1=("psi", lambda s: int((s >= 0.1).sum())),
                                  mean_psi=("psi", "mean")).sort_values("mean_abs_shap_drift", ascending=False)
    grp.to_csv(OUT / "shap_psi_per_group.csv")
    top_psi = set(df.nlargest(100, "psi").index)
    top_shap = set(df.nlargest(100, "mean_abs_shap_drift").index)
    out = {"n_samples_each": N_SHAP,
           "n_features_used_by_model": int((imp > 0).sum()),
           "spearman_psi_vs_importance": {"rho": float(rho), "p": float(p), "n": int(len(used))},
           "overlap_top100_psi_top100_shap": len(top_psi & top_shap),
           "top20_features": top.to_dict(orient="records"),
           "groups": grp.reset_index().to_dict(orient="records"),
           "drivers_high_psi_and_important": df[(df.psi >= 0.1)].nlargest(10, "mean_abs_shap_drift")
           .to_dict(orient="records")}
    LOG.info("Spearman PSI~|SHAP|: rho=%.3f p=%.2g; trung top100: %d", rho, p, out["overlap_top100_psi_top100_shap"])

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    g = grp.sort_values("mean_abs_shap_drift")
    ax[0].barh(g.index, g.mean_abs_shap_train, height=.4, align="edge", label="train (01-06)")
    ax[0].barh(g.index, g.mean_abs_shap_drift, height=-.4, align="edge", label="drift (09-10)")
    ax[0].set_xlabel("Tong |SHAP| trung binh cua nhom"); ax[0].legend(); ax[0].set_title("(a) Tam quan trong theo nhom")
    ax[1].scatter(df.psi + 1e-4, df.mean_abs_shap_drift + 1e-5, s=6, alpha=.5)
    for _, r in top.head(8).iterrows():
        ax[1].annotate(r.feature, (r.psi + 1e-4, r.mean_abs_shap_drift + 1e-5), fontsize=7)
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].axvline(0.1, ls="--", c="gray"); ax[1].axvline(0.2, ls=":", c="gray")
    ax[1].set_xlabel("PSI (train vs drift)"); ax[1].set_ylabel("|SHAP| trung binh tren drift")
    ax[1].set_title(f"(b) PSI va tam quan trong (Spearman rho={rho:.2f})")
    fig.tight_layout(); fig.savefig(OUT / "fig_shap_psi.png", dpi=200)
    return out


def errors():
    runs = json.loads((E3 / "results_runs.json").read_text(encoding="utf-8"))
    thr = runs["temporal_baseline_s0"]["thresholds_from_validation"]["val_fpr_0.01"]
    _, _, meta_tr = load_split("train")
    fam_train = meta_tr[meta_tr.label == 1].avclass.value_counts()
    res = {"threshold_val_fpr_0.01": thr}
    rows = []
    for split in ("drift", "test"):
        _, y, meta = load_split(split)
        p = np.load(E3 / "preds" / f"temporal_baseline_s0_{split}.npy")
        pred = p >= thr
        mal = meta.assign(pred=pred, p=p)[y == 1]
        mal = mal[mal.avclass != ""]
        mal["seen_in_train"] = mal.avclass.map(lambda f: fam_train.get(f, 0) >= 10)
        seen = mal.groupby("seen_in_train").pred.agg(["mean", "size"])
        fam = mal.groupby("avclass").agg(n=("pred", "size"), recall=("pred", "mean"),
                                         n_train=("avclass", lambda s: int(fam_train.get(s.iloc[0], 0))))
        fam = fam.sort_values("n", ascending=False)
        fam.head(25).to_csv(OUT / f"recall_by_family_{split}.csv")
        ben = ~pred[y == 0]
        res[split] = {
            "recall_seen_families": float(seen.loc[True, "mean"]) if True in seen.index else None,
            "n_seen": int(seen.loc[True, "size"]) if True in seen.index else 0,
            "recall_new_families": float(seen.loc[False, "mean"]) if False in seen.index else None,
            "n_new": int(seen.loc[False, "size"]) if False in seen.index else 0,
            "share_malware_from_new_families": float((~mal.seen_in_train).mean()),
            "fpr": float(1 - ben.mean()),
            "top_families": fam.head(15).reset_index().to_dict(orient="records"),
            "fn_score_quantiles": np.quantile(p[(y == 1) & ~pred], [.1, .5, .9]).tolist(),
        }
        for _, r in fam.head(12).reset_index().iterrows():
            rows.append({"split": split, **r.to_dict()})
        LOG.info("%s: recall ho da gap=%.3f (n=%d), ho moi=%.3f (n=%d)", split,
                 res[split]["recall_seen_families"] or -1, res[split]["n_seen"],
                 res[split]["recall_new_families"] or -1, res[split]["n_new"])
    d = pd.DataFrame(rows)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True)
    for a, split in zip(ax, ("drift", "test")):
        g = d[d.split == split].sort_values("recall")
        colors = ["tab:red" if n < 10 else "tab:blue" for n in g.n_train]
        a.barh(g.avclass, g.recall, color=colors)
        a.set_xlim(0, 1); a.set_title(f"{split}: recall theo ho (do = ho moi)")
        a.set_xlabel("Recall tai nguong FPR 1% (chon tren validation)")
    fig.tight_layout(); fig.savefig(OUT / "fig_recall_by_family.png", dpi=200)
    return res


def main():
    booster = lgb.Booster(model_file=str(E3 / "models" / "temporal_baseline_s0.txt"))
    res = {"cost": cost(booster), "shap": shap_analysis(booster), "errors": errors()}
    save_json(res, OUT / "results.json")
    LOG.info("Xong.")


if __name__ == "__main__":
    main()
