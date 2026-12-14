"""TN7 - Tong hop: ve hinh & lap bang cho bao cao tu ket qua TN0, TN1, TN3, TN6.

Ket qua: artifacts/report/ (fig_*.png, summary.json). Moi so trong bao cao lay tu summary.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd

from dt081.config import path, save_json

A = path("artifacts")
OUT = A / "report"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def load(p):
    return json.loads((A / p).read_text(encoding="utf-8"))


def fig_data(audit):
    rows = []
    for s, st in audit["stats"].items():
        for m, v in st["months"].items():
            rows.append({"split": s, "month": m, **v})
    d = pd.DataFrame(rows).sort_values("month")
    colors = {"train": "#4C78A8", "validation": "#F58518", "drift": "#E45756", "test": "#72B7B2"}
    fig, ax = plt.subplots(figsize=(9, 3.6))
    x = np.arange(len(d))
    ax.bar(x, d.benign, color=[colors[s] for s in d.split], alpha=.45, label="_")
    ax.bar(x, d.malware, bottom=d.benign, color=[colors[s] for s in d.split], label="_")
    ax.set_xticks(x, [m[2:] for m in d.month])
    ax.set_ylabel("Số mẫu (nhạt = lành tính, đậm = độc hại)")
    for s, c in colors.items():
        ax.bar([0], [0], color=c, label={"train": "Train 01–06", "validation": "Validation 07–08",
                                          "drift": "Drift 09–10", "test": "Test 11–12"}[s])
    ax.legend(ncol=4, fontsize=8, loc="upper left")
    ax.set_title("EMBER 2018 sau làm sạch: số mẫu theo tháng và tập")
    fig.tight_layout(); fig.savefig(OUT / "fig_data_months.png", dpi=200); plt.close(fig)


def fig_architecture():
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis("off")
    boxes = [
        (0.1, 3.1, "EMBER 2018\n1 triệu mẫu (JSONL)\nSHA-256 đã kiểm tra", "#E8EEF7"),
        (2.1, 3.1, "Làm sạch\n– bỏ nhãn −1\n– bỏ mẫu trước 2018\n– kiểm tra trùng SHA", "#E8EEF7"),
        (4.1, 3.1, "Vector hóa\n2381 đặc trưng tĩnh\n(EMBER v2, không chạy PE)", "#E8EEF7"),
        (6.1, 3.1, "Chia THEO THỜI GIAN\ntrain 01–06 | val 07–08\ndrift 09–10 | test 11–12", "#FCE8D5"),
        (8.1, 3.1, "LightGBM\n150 cây, 3 seed\nmemmap (8 GB RAM)", "#FCE8D5"),
        (8.1, 0.9, "Ngưỡng chọn trên\nvalidation (FPR 1%,\n0,1%, Youden)", "#FCE8D5"),
        (6.1, 0.9, "Đánh giá theo tháng\nAUC, TPR@FPR thấp\nbootstrap 95% CI", "#E3F1E0"),
        (4.1, 0.9, "Phát hiện drift\nPSI từng đặc trưng\nSHAP (TreeSHAP)", "#E3F1E0"),
        (2.1, 0.9, "Cập nhật mô hình\ncộng dồn 01–08 /\ncửa sổ trượt 03–08", "#E3F1E0"),
        (0.1, 0.9, "So sánh với chia\nngẫu nhiên (cách\ncủa bài báo gốc)", "#F3E1EF"),
    ]
    centers = []
    for x, y, t, c in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 1.8, 1.25, boxstyle="round,pad=0.04", fc=c, ec="#555"))
        ax.text(x + .9, y + .62, t, ha="center", va="center", fontsize=8)
        centers.append((x, y))
    order = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9)]
    for a, b in order:
        (x1, y1), (x2, y2) = centers[a], centers[b]
        if y1 == y2:
            s, e = ((x1 + 1.85, y1 + .62), (x2 - .05, y2 + .62)) if x2 > x1 else \
                ((x1 - .05, y1 + .62), (x2 + 1.85, y2 + .62))
        else:
            s, e = (x1 + .9, y1 - .05), (x2 + .9, y2 + 1.3)
        ax.add_patch(FancyArrowPatch(s, e, arrowstyle="-|>", mutation_scale=12, color="#333"))
    ax.text(5, 4.5, "Kiến trúc khung thực nghiệm đề xuất", ha="center", fontsize=11, weight="bold")
    fig.tight_layout(); fig.savefig(OUT / "fig_architecture.png", dpi=200); plt.close(fig)


def fig_e1():
    d = A / "e1_centrality_speed"
    if not (d / "synthetic_timing.csv").exists():
        return
    syn = pd.read_csv(d / "synthetic_timing.csv")
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.loglog(syn.n_nodes, syn.tree_s, "o-", label="Thuật toán O(n) trên cây (đề xuất)")
    k = syn.dropna(subset=["networkx_exact_s"])
    ax.loglog(k.n_nodes, k.networkx_exact_s, "s-", label="NetworkX chính xác (cách của bài báo)")
    ax.loglog(k.n_nodes, k.networkx_approx_k100_s, "^--", label="NetworkX xấp xỉ (k = 100)")
    ax.set_xlabel("Số nút của cây"); ax.set_ylabel("Thời gian tính 3 độ đo (giây)")
    ax.grid(True, which="both", alpha=.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "fig_centrality_speed.png", dpi=200); plt.close(fig)


def fig_e6():
    d = A / "e6_shap_errors_cost"
    if not (d / "shap_psi_per_group.csv").exists():
        return
    grp = pd.read_csv(d / "shap_psi_per_group.csv").sort_values("mean_abs_shap_drift")
    feat = pd.read_csv(d / "shap_psi_per_feature.csv")
    res = load("e6_shap_errors_cost/results.json")
    rho = res["shap"]["spearman_psi_vs_importance"]["rho"]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
    y = np.arange(len(grp))
    ax[0].barh(y - .2, grp.mean_abs_shap_train, .4, label="Train (01–06)")
    ax[0].barh(y + .2, grp.mean_abs_shap_drift, .4, label="Drift (09–10)")
    ax[0].set_yticks(y, grp.group); ax[0].legend(fontsize=8)
    ax[0].set_xlabel("Tổng |SHAP| trung bình của nhóm"); ax[0].set_title("(a) Tầm quan trọng theo nhóm đặc trưng")
    ax[1].scatter(feat.psi + 1e-4, feat.mean_abs_shap_drift + 1e-5, s=5, alpha=.45)
    top = feat.nlargest(6, "mean_abs_shap_drift")
    for _, r in top.iterrows():
        ax[1].annotate(r.feature, (r.psi + 1e-4, r.mean_abs_shap_drift + 1e-5), fontsize=7)
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].axvline(0.1, ls="--", c="gray"); ax[1].axvline(0.2, ls=":", c="gray")
    ax[1].set_xlabel("PSI (train so với drift)"); ax[1].set_ylabel("|SHAP| trung bình trên drift")
    ax[1].set_title(f"(b) PSI và tầm quan trọng (Spearman ρ = {rho:.2f})".replace(".", ",", 1))
    fig.tight_layout(); fig.savefig(OUT / "fig_shap_psi.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for a, split in zip(ax, ("drift", "test")):
        f = pd.read_csv(d / f"recall_by_family_{split}.csv").head(12).sort_values("recall")
        colors = ["#E45756" if n < 10 else "#4C78A8" for n in f.n_train]
        a.barh(f.avclass, f.recall, color=colors)
        a.set_xlim(0, 1); a.grid(axis="x", alpha=.3)
        a.set_title({"drift": "Drift 09–10", "test": "Test 11–12"}[split] + ": recall theo họ (đỏ = họ mới)")
        a.set_xlabel("Recall tại ngưỡng FPR 1% (chọn trên validation)")
    fig.tight_layout(); fig.savefig(OUT / "fig_recall_by_family.png", dpi=200); plt.close(fig)


def agg(df, cols):
    g = df.groupby(["run", "set"])[cols].agg(["mean", "std"])
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    return g.reset_index()


def main():
    audit = load("e0_data_audit/data_audit.json")
    fig_data(audit)
    fig_architecture()
    fig_e1()
    fig_e6()
    long = pd.read_csv(A / "e3_ember_temporal" / "metrics_long.csv")
    cols = ["roc_auc", "pr_auc", "tpr_at_fpr_0.001", "tpr_at_fpr_0.01", "f1_at_0.5", "fpr_at_0.5",
            "recall_at_0.5", "fpr_at_val_thr_0.01", "tpr_at_val_thr_0.01"]
    g = agg(long, cols)
    g.to_csv(OUT / "table_runs_mean_std.csv", index=False)

    # Hinh suy giam theo thang (R1)
    r1 = g[(g.run == "temporal_baseline") & g.set.str.startswith("month_")].copy()
    r1["month"] = r1.set.str[-7:]
    r1 = r1.sort_values("month")
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for c, lab in (("roc_auc", "ROC-AUC"), ("tpr_at_fpr_0.01", "TPR @ FPR 1%"),
                   ("tpr_at_fpr_0.001", "TPR @ FPR 0.1%")):
        ax[0].errorbar(r1.month.str[2:], r1[f"{c}_mean"], yerr=r1[f"{c}_std"], marker="o", capsize=3, label=lab)
    ax[0].set_title("(a) Hiệu năng theo tháng (mô hình R1, train 01–06)"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8)
    ax[0].axvspan(-.4, 1.5, color="#F58518", alpha=.08); ax[0].axvspan(1.5, 3.5, color="#E45756", alpha=.08)
    ax[0].axvspan(3.5, 5.4, color="#72B7B2", alpha=.12)
    ax[1].plot(r1.month.str[2:], r1["fpr_at_val_thr_0.01_mean"] * 100, "o-", c="tab:red", label="FPR thực tế")
    ax[1].axhline(1.0, ls="--", c="gray", label="FPR mục tiêu 1% (chọn trên validation)")
    ax2 = ax[1].twinx()
    ax2.plot(r1.month.str[2:], r1["tpr_at_val_thr_0.01_mean"] * 100, "s-", c="tab:blue", label="TPR thực tế")
    ax[1].set_ylabel("FPR (%)", color="tab:red"); ax2.set_ylabel("TPR (%)", color="tab:blue")
    ax[1].set_title("(b) Giữ nguyên ngưỡng: FPR/TPR trôi theo tháng")
    h1, l1 = ax[1].get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax[1].legend(h1 + h2, l1 + l2, fontsize=8, loc="upper left"); ax[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_degradation_monthly.png", dpi=200); plt.close(fig)

    # Hinh ngau nhien vs thoi gian
    def val(run, s, c):
        r = g[(g.run == run) & (g.set == s)]
        return float(r[f"{c}_mean"].iloc[0]), float(r[f"{c}_std"].fillna(0).iloc[0])

    comp = {
        "Chia ngẫu nhiên\n(ước lượng, holdout)": ("random_split", "random_holdout"),
        "Chia ngẫu nhiên\n(thực tế 11–12)": ("random_split", "test"),
        "Chia theo thời gian\n(ước lượng, validation)": ("temporal_baseline", "validation"),
        "Chia theo thời gian\n(thực tế 11–12)": ("temporal_baseline", "test"),
    }
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for a, c, lab in ((ax[0], "roc_auc", "ROC-AUC"), (ax[1], "tpr_at_fpr_0.01", "TPR @ FPR 1%")):
        vs = [val(r, s, c) for r, s in comp.values()]
        a.bar(range(4), [v[0] for v in vs], yerr=[v[1] for v in vs], capsize=3,
              color=["#E45756", "#F2A7A6", "#4C78A8", "#9DB9DA"])
        a.set_xticks(range(4), list(comp), fontsize=7.5)
        lo = min(v[0] for v in vs)
        a.set_ylim(max(0, lo - 0.08), 1.0)
        for i, v in enumerate(vs):
            a.text(i, v[0] + .004, f"{v[0]:.3f}", ha="center", fontsize=8)
        a.set_title(lab); a.grid(axis="y", alpha=.3)
    fig.suptitle("Hiệu năng ước lượng lúc đánh giá so với hiệu năng thực tế ở tương lai", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "fig_random_vs_temporal.png", dpi=200); plt.close(fig)

    # Hinh bien the cap nhat
    runs = [("temporal_baseline", "R1: 01–06 (baseline)"), ("sliding_03_08", "R4: 03–08 (cửa sổ trượt)"),
            ("cumulative_01_08", "R3: 01–08 (cộng dồn)")]
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    for a, s in zip(ax, ("drift", "test")):
        w = .25
        for k, (r, lab) in enumerate(runs):
            ms = [val(r, s, c) for c in ("roc_auc", "tpr_at_fpr_0.01", "tpr_at_fpr_0.001")]
            bars = a.bar(np.arange(3) + (k - 1) * w, [m[0] for m in ms], w, yerr=[m[1] for m in ms], capsize=2, label=lab)
            a.bar_label(bars, labels=[f"{m[0]:.2f}" for m in ms], fontsize=7, padding=2)
        a.set_xticks(range(3), ["ROC-AUC", "TPR@1%", "TPR@0,1%"])
        a.set_title({"drift": "Drift 09–10/2018", "test": "Test 11–12/2018"}[s]); a.grid(axis="y", alpha=.3)
        a.set_ylim(0, 1.0)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(OUT / "fig_update_variants.png", dpi=200); plt.close(fig)

    summary = {"runs_mean_std": g.to_dict(orient="records"),
               "bootstrap": load("e3_ember_temporal/bootstrap.json"),
               "thresholds": {k: v["thresholds_from_validation"]
                              for k, v in load("e3_ember_temporal/results_runs.json").items()
                              if "thresholds_from_validation" in v},
               "train_info": {k: {"n_train": v["n_train"], "train_s": v["train_s"]}
                              for k, v in load("e3_ember_temporal/results_runs.json").items()},
               "audit": {k: audit[k] for k in ("archive", "skipped", "duplicates_sha256")},
               "stats": {s: {k: v for k, v in st.items() if k != "months"} for s, st in audit["stats"].items()}}
    for opt in ("e6_shap_errors_cost/results.json", "e1_centrality_speed/results.json"):
        if (A / opt).exists():
            summary[opt.split("/")[0]] = load(opt)
    save_json(summary, OUT / "summary.json")
    print("Xong ->", OUT)


if __name__ == "__main__":
    main()
