"""TN9 - Ve hinh cho bao cao Word tu ket qua TN0-TN8. Ket qua: artifacts/report_v2/*.png"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.ticker import FuncFormatter

from dt081.config import path

A = path("artifacts")
OUT = A / "report_v2"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, AQUA, YELLOW, GRAY, INK = "#257de0", "#f47230", "#00b894", "#f2a600", "#9c9c9c", "#191919"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#b5b5b5", "axes.grid": True,
                     "grid.color": "#e6e6e6", "axes.axisbelow": True, "axes.titlesize": 10, "legend.frameon": False,
                     "axes.unicode_minus": False})
PCT = FuncFormatter(lambda v, _: f"{v:g}%".replace(".", ","))
COMMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def load(p):
    return json.loads((A / p).read_text(encoding="utf-8"))


def vn(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)


def fig_data():
    rows = [{"month": m, **v} for st in load("e0_data_audit/data_audit.json")["stats"].values()
            for m, v in st["months"].items()]
    d = pd.DataFrame(rows).sort_values("month")
    x = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(8.6, 3.3))
    ax.bar(x - .2, d.benign / 1000, .37, color=BLUE, label="Lành tính")
    ax.bar(x + .2, d.malware / 1000, .37, color=ORANGE, label="Độc hại")
    top = max(d.benign.max(), d.malware.max()) / 1000
    for b in (5.5, 7.5, 9.5):
        ax.axvline(b, color=GRAY, lw=1, ls="--")
    for c, t in ((2.5, "Train"), (6.5, "Validation"), (8.5, "Drift"), (10.5, "Test")):
        ax.text(c, top * 1.1, t, ha="center", color=INK, weight="bold")
    ax.set_ylim(0, top * 1.2)
    ax.set_xticks(x, [f"{m[5:]}/18" for m in d.month]); ax.grid(axis="x", visible=False)
    ax.set_ylabel("Số mẫu (nghìn)"); ax.legend(loc="upper left", bbox_to_anchor=(0, .92))
    save(fig, "fig_data.png")


def fig_architecture():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.7); ax.axis("off")
    c1, c2, c3 = "#dcebfc", "#fde4d6", "#d8f4ee"
    B = [(0.1, 4.1, "EMBER 2018\n1.000.000 dòng JSONL\nkiểm tra SHA-256", c1), (2.1, 4.1, "Làm sạch\nbỏ mẫu không nhãn,\nngoài năm 2018, trùng", c1),
         (4.1, 4.1, "Vector hóa\n2.381 đặc trưng tĩnh\nkhông chạy tệp PE", c1), (6.1, 4.1, "Chia theo tháng\ntrain, validation,\ndrift, test", c1),
         (8.1, 4.1, "Huấn luyện\nLightGBM\n3 seed", c2),
         (8.1, 2.2, "Chọn ngưỡng và\nhiệu chỉnh xác suất\ntrên validation", c2), (6.1, 2.2, "Đánh giá từng tháng\nAUC, TPR tại FPR thấp\nbootstrap", c3),
         (4.1, 2.2, "Phát hiện drift\nPSI, SHAP\nlỗi theo họ", c3), (2.1, 2.2, "Cập nhật\nngưỡng theo tháng\nhoặc học lại", c2),
         (0.1, 2.2, "Cảnh báo\ncho tháng tiếp theo", c3)]
    for x, y, t, c in B:
        ax.add_patch(FancyBboxPatch((x, y), 1.72, 1.2, boxstyle="round,pad=0.04", fc=c, ec="#777"))
        ax.text(x + .86, y + .6, t, ha="center", va="center", fontsize=9, color=INK)

    def arrow(a, b, **k):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, color="#444", **k))
    for i in range(4):
        arrow((B[i][0] + 1.78, 4.7), (B[i + 1][0] - .05, 4.7))
    arrow((8.96, 4.05), (8.96, 3.46))
    for i in range(5, 9):
        arrow((B[i][0] - .05, 2.8), (B[i + 1][0] + 1.78, 2.8))
    ax.add_patch(FancyBboxPatch((0.1, .35), 9.72, 1.05, boxstyle="round,pad=0.04", fc="#f4f4f4", ec="#777", ls="--"))
    ax.text(4.96, .88, "Đối chứng trên cùng dữ liệu\nChia ngẫu nhiên (cách của bài báo gốc)  |  Hồi quy Logistic L1  |  Mạng nơ-ron  |  Rừng ngẫu nhiên  |  Bỏ từng nhóm đặc trưng",
            ha="center", va="center", fontsize=9, color=INK)
    arrow((6.96, 1.46), (6.96, 2.14))
    save(fig, "fig_architecture.png")


def table():
    return pd.read_csv(A / "report" / "table_runs_mean_std.csv").set_index(["run", "set"])


def fig_degradation(g):
    ms = [f"month_2018-{m:02d}" for m in range(7, 13)]
    r = g.loc["temporal_baseline"].loc[ms]
    x = np.arange(6); lab = [m[-2:] + "/18" for m in ms]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    for c, n, col, mk in (("roc_auc", "ROC-AUC", BLUE, "o"), ("tpr_at_fpr_0.01", "TPR tại FPR 1%", ORANGE, "s"),
                          ("tpr_at_fpr_0.001", "TPR tại FPR 0,1%", AQUA, "^")):
        ax[0].errorbar(x, 100 * r[c + "_mean"], yerr=100 * r[c + "_std"], color=col, marker=mk, lw=2, capsize=3, label=n)
    ax[0].set_ylim(0, 105); ax[0].yaxis.set_major_formatter(PCT); ax[0].legend(fontsize=8, loc="lower left")
    ax[0].set_title("(a) Khả năng phát hiện theo tháng")
    f = 100 * r["fpr_at_val_thr_0.01_mean"]
    ax[1].bar(x, f, .55, color=BLUE, yerr=100 * r["fpr_at_val_thr_0.01_std"], capsize=3)
    for i, v in enumerate(f):
        ax[1].text(i, v + .16, vn(v, 2) + "%", ha="center", fontsize=8.5)
    ax[1].axhline(1, color=ORANGE, ls="--", lw=1.6, label="Mức mục tiêu 1%"); ax[1].legend(loc="upper left", fontsize=8.5)
    ax[1].set_ylim(0, 2.9); ax[1].yaxis.set_major_formatter(PCT)
    ax[1].set_title("(b) FPR thực tế khi giữ nguyên ngưỡng")
    for a in ax:
        a.set_xticks(x, lab); a.grid(axis="x", visible=False)
    save(fig, "fig_degradation.png")


def fig_random(g):
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    data = [("Chia ngẫu nhiên (R2)", g.loc[("random_split", "random_holdout")], g.loc[("random_split", "test")]),
            ("Chia theo thời gian (R1)", g.loc[("temporal_baseline", "validation")], g.loc[("temporal_baseline", "test")])]
    x = np.arange(2)
    for k, (n, c) in enumerate((("Ước lượng lúc đánh giá", BLUE), ("Thực tế tháng 11-12", ORANGE))):
        v = [100 * d[k + 1]["tpr_at_fpr_0.01_mean"] for d in data]; e = [100 * d[k + 1]["tpr_at_fpr_0.01_std"] for d in data]
        ax.bar(x + (k - .5) * .33, v, .31, yerr=e, capsize=3, color=c, label=n)
        for i in range(2):
            ax.text(i + (k - .5) * .33, v[i] + 2, vn(v[i]) + "%", ha="center", fontsize=9)
    ax.set_xticks(x, [d[0] for d in data]); ax.set_ylim(0, 110); ax.yaxis.set_major_formatter(PCT)
    ax.set_ylabel("TPR tại FPR 1%"); ax.grid(axis="x", visible=False); ax.legend(ncol=2, loc="upper center", fontsize=8.5)
    save(fig, "fig_random.png")


NAMES = {"lr_l1": "Logistic L1", "mlp": "Mạng nơ-ron", "forest": "Rừng ngẫu nhiên", "temporal_baseline": "LightGBM (R1)"}


def fig_models(e8):
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for a, s, t in zip(ax, ("validation", "test"), ("(a) Validation 07-08", "(b) Test 11-12")):
        for i, (m, n) in enumerate(NAMES.items()):
            r = e8["models"][m][s]["tpr_at_fpr_0.01"]
            a.barh(i, 100 * r["mean"], .55, xerr=100 * r["std"], capsize=3, color=BLUE if m == "temporal_baseline" else GRAY)
            a.text(100 * (r["mean"] + r["std"]) + 1.5, i, vn(100 * r["mean"]) + "%", va="center")
        a.set_yticks(range(4), list(NAMES.values())); a.set_xlim(0, 100); a.xaxis.set_major_formatter(PCT)
        a.set_title(t); a.set_xlabel("TPR tại FPR 1%"); a.grid(axis="y", visible=False)
    save(fig, "fig_models.png")


def fig_threshold(e8):
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    t = e8["threshold_update"]; ms = ["2018-09", "2018-10", "2018-11", "2018-12"]; x = np.arange(4)
    for k, (key, n, c) in enumerate((("R1 co_dinh", "Ngưỡng cố định từ validation", ORANGE), ("R1 thang_truoc", "Ngưỡng cập nhật theo tháng trước", BLUE))):
        v = [100 * t[key][m]["fpr"]["mean"] for m in ms]
        ax.bar(x + (k - .5) * .36, v, .34, yerr=[100 * t[key][m]["fpr"]["std"] for m in ms], capsize=3, color=c, label=n)
        for i in range(4):
            ax.text(i + (k - .5) * .36, v[i] + .12, vn(v[i], 2) + "%", ha="center", fontsize=8.5)
    ax.axhline(1, color=INK, ls="--", lw=1.2); ax.text(3.42, 1.05, "Mục tiêu 1%", fontsize=8, ha="left")
    ax.set_xlim(-.5, 3.95); ax.set_ylim(0, 3.2); ax.yaxis.set_major_formatter(PCT); ax.set_ylabel("FPR thực tế")
    ax.set_xticks(x, [m[5:] + "/18" for m in ms]); ax.grid(axis="x", visible=False); ax.legend(fontsize=8.5, loc="upper left", ncol=2)
    save(fig, "fig_threshold.png")


def fig_shap():
    d = A / "e6_shap_errors_cost"
    grp = pd.read_csv(d / "shap_psi_per_group.csv").sort_values("mean_abs_shap_drift")
    f = pd.read_csv(d / "shap_psi_per_feature.csv"); f = f[f.mean_abs_shap_drift > 0]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8)); y = np.arange(len(grp))
    ax[0].barh(y - .2, grp.mean_abs_shap_train, .37, color=GRAY, label="Train")
    ax[0].barh(y + .2, grp.mean_abs_shap_drift, .37, color=BLUE, label="Drift")
    ax[0].set_yticks(y, grp.group); ax[0].grid(axis="y", visible=False); ax[0].legend(loc="lower right")
    ax[0].xaxis.set_major_formatter(COMMA); ax[0].set_xlabel("Tổng |SHAP| trung bình của nhóm"); ax[0].set_title("(a) Tầm quan trọng theo nhóm")
    hot = (f.psi >= .1) & (f.mean_abs_shap_drift >= .06)
    ax[1].scatter(f.psi[~hot] + 1e-4, f.mean_abs_shap_drift[~hot], s=8, alpha=.35, color=GRAY)
    ax[1].scatter(f.psi[hot], f.mean_abs_shap_drift[hot], s=26, color=ORANGE, label="Vừa trôi vừa quan trọng")
    ax[1].axvline(.1, color=INK, ls="--", lw=1); ax[1].text(.085, 1.1e-4, "PSI = 0,1", ha="right", fontsize=8.5)
    ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].legend(loc="upper left", fontsize=8.5)
    ax[1].set_xlabel("PSI giữa train và drift"); ax[1].set_ylabel("|SHAP| trung bình trên drift"); ax[1].set_title("(b) Từng đặc trưng")
    save(fig, "fig_shap.png")


def fig_family():
    d = A / "e6_shap_errors_cost"
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
    for a, s, t in zip(ax, ("drift", "test"), ("(a) Drift 09-10", "(b) Test 11-12")):
        f = pd.read_csv(d / f"recall_by_family_{s}.csv").head(12).sort_values("recall")
        a.barh(f.avclass, 100 * f.recall, .62, color=[ORANGE if v < .6 else BLUE for v in f.recall])
        for i, v in enumerate(f.recall):
            a.text(100 * v + 1.5, i, vn(100 * v, 0) + "%", va="center", fontsize=8.5)
        a.set_xlim(0, 112); a.set_xticks(range(0, 101, 20)); a.xaxis.set_major_formatter(PCT)
        a.set_title(t); a.set_xlabel("Tỷ lệ phát hiện"); a.grid(axis="y", visible=False)
    save(fig, "fig_family.png")


def fig_speed():
    s = pd.read_csv(A / "e1_centrality_speed" / "synthetic_timing.csv"); k = s.dropna(subset=["networkx_exact_s"])
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    ax.loglog(k.n_nodes, k.networkx_exact_s, "s-", color=ORANGE, lw=2, label="NetworkX (cách của bài báo gốc)")
    ax.loglog(s.n_nodes, s.tree_s, "o-", color=BLUE, lw=2, label="Thuật toán trên cây (đề tài)")
    ax.set_xlabel("Số nút của cây"); ax.set_ylabel("Thời gian (giây)"); ax.legend(fontsize=8.5)
    save(fig, "fig_speed.png")


def fig_capacity(e8):
    m = load("e10_lightgbm_capacity/results.json")["metrics"]; r = sorted(m, key=int)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for a, s, t in zip(ax, ("validation", "test"), ("(a) Validation 07-08", "(b) Test 11-12")):
        v = np.array([[100 * x["tpr_at_fpr_0.01"] for x in m[k][s].values()] for k in r])
        a.errorbar([int(k) for k in r], v.mean(1), v.std(1, ddof=1), marker="o", lw=2, capsize=3, color=BLUE, label="LightGBM")
        for k, c in zip(r, v.mean(1)):
            a.annotate(vn(c) + "%", (int(k), c), xytext=(0, 11), textcoords="offset points", ha="center", fontsize=8.5)
        q = 100 * e8["models"]["mlp"][s]["tpr_at_fpr_0.01"]["mean"]
        a.axhline(q, color=ORANGE, ls="--", lw=1.8, label="Mạng nơ-ron (" + vn(q) + "%)")
        a.set_xticks([int(k) for k in r]); a.set_xlim(80, 1070); a.set_ylim(50, 100); a.yaxis.set_major_formatter(PCT)
        a.set_title(t); a.set_xlabel("Số cây của LightGBM"); a.legend(loc="lower right", fontsize=8.5)
    ax[0].set_ylabel("TPR tại FPR 1%")
    save(fig, "fig_capacity.png")


if __name__ == "__main__":
    fig_data(); fig_architecture(); g = table(); fig_degradation(g); fig_random(g); fig_shap(); fig_family(); fig_speed()
    if (A / "e8_calibration_threshold" / "results.json").exists():
        e8 = load("e8_calibration_threshold/results.json"); fig_models(e8); fig_threshold(e8); fig_capacity(e8)
    print("Xong ->", OUT)
