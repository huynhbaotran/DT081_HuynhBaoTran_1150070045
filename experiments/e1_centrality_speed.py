"""TN1 - Han che 1 (thoi gian phan tich cham): centrality O(n) tren cay vs networkx.

(a) 137 AST that: thoi gian tung buoc, cach bai bao (networkx) vs O(n).
(b) Cay gia lap 10^2..10^6 nut: do thoi gian theo kich thuoc, uoc luong do doc log-log.
(c) Sai so cua cach xap xi networkx (lay mau k=100 dinh) so voi gia tri dung.
Ket qua: artifacts/e1_centrality_speed/
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dt081.ast_features import features_from_parent, xml_to_parent
from dt081.config import path, save_json, start_run
from dt081.lmoments import lmoments4
from dt081.tree_centrality import (networkx_centralities, random_ast_like_tree,
                                   tree_centralities)

NX_SIZES = [100, 300, 1000, 3000, 10000]
TREE_SIZES = [100, 300, 1000, 3000, 10000, 30000, 100000, 300000, 1000000]
NX_TIME_CAP = 900  # giay: dung tang kich thuoc networkx neu vuot


def timed(fn, *a, **k):
    t = time.perf_counter()
    r = fn(*a, **k)
    return r, time.perf_counter() - t


def real_ast(log):
    rows = []
    files = sorted(path("powershell_xml").glob("*/*.xml"))
    for f in files:
        (parent, _), t_parse = timed(xml_to_parent, f)
        _, t_nx = features_from_parent(parent, "networkx")
        _, t_tree = features_from_parent(parent, "tree")
        rows.append({"file": f"{f.parent.name}/{f.name}", "label": f.parent.name,
                     "n_nodes": len(parent), "xml_bytes": f.stat().st_size,
                     "parse_s": t_parse,
                     "nx_centrality_s": t_nx["centrality_s"],
                     "tree_centrality_s": t_tree["centrality_s"],
                     "lmoments_s": t_tree["lmoments_s"]})
    df = pd.DataFrame(rows)
    log.info("AST that: %d file, so nut median=%d max=%d", len(df), df.n_nodes.median(), df.n_nodes.max())
    return df


def synthetic(log):
    rows = []
    nx_ok = True
    for n in TREE_SIZES:
        parent = random_ast_like_tree(n, seed=n)
        reps = 3 if n <= 100000 else 1
        t_tree = min(timed(tree_centralities, parent)[1] for _ in range(reps))
        row = {"n_nodes": n, "tree_s": t_tree}
        if nx_ok and n in NX_SIZES:
            exact, t_nx = timed(networkx_centralities, parent)
            approx, t_ap = timed(networkx_centralities, parent, betweenness_k=min(100, n - 1))
            ours = tree_centralities(parent)
            row.update({
                "networkx_exact_s": t_nx,
                "networkx_approx_k100_s": t_ap,
                "max_abs_diff_exact_vs_tree": float(max(np.abs(exact[m] - ours[m]).max()
                                                        for m in exact)),
                "betweenness_l1_rel_err_approx": float(abs(lmoments4(approx["betweenness"])[0]
                                                           - lmoments4(exact["betweenness"])[0])
                                                       / lmoments4(exact["betweenness"])[0]),
                "betweenness_t3_abs_err_approx": float(abs(lmoments4(approx["betweenness"])[2]
                                                           - lmoments4(exact["betweenness"])[2])),
            })
            if t_nx > NX_TIME_CAP:
                nx_ok = False
        log.info("n=%d: %s", n, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
        rows.append(row)
    return pd.DataFrame(rows)


def slope(df, col):
    d = df.dropna(subset=[col])
    d = d[d.n_nodes >= 1000]
    if len(d) < 2:
        return None
    return float(np.polyfit(np.log10(d.n_nodes), np.log10(d[col]), 1)[0])


def main():
    out, log = start_run("e1_centrality_speed")
    df_real = real_ast(log)
    df_real.to_csv(out / "real_ast_timing.csv", index=False)
    df_syn = synthetic(log)
    df_syn.to_csv(out / "synthetic_timing.csv", index=False)

    summ = {}
    for lab, g in df_real.groupby("label"):
        summ[lab] = {
            "n_files": int(len(g)),
            "nodes_mean": float(g.n_nodes.mean()), "nodes_max": int(g.n_nodes.max()),
            "nx_centrality_mean_s": float(g.nx_centrality_s.mean()),
            "nx_centrality_max_s": float(g.nx_centrality_s.max()),
            "tree_centrality_mean_s": float(g.tree_centrality_s.mean()),
            "tree_centrality_max_s": float(g.tree_centrality_s.max()),
            "parse_mean_s": float(g.parse_s.mean()),
            "lmoments_mean_s": float(g.lmoments_s.mean()),
        }
    tot_nx = df_real.nx_centrality_s.sum()
    tot_tree = df_real.tree_centrality_s.sum()
    result = {
        "real_ast": summ,
        "real_ast_total_centrality_s": {"networkx": float(tot_nx), "tree": float(tot_tree),
                                        "speedup": float(tot_nx / tot_tree)},
        "synthetic": df_syn.to_dict(orient="records"),
        "loglog_slope": {"networkx_exact": slope(df_syn, "networkx_exact_s"),
                         "networkx_approx_k100": slope(df_syn, "networkx_approx_k100_s"),
                         "tree": slope(df_syn, "tree_s")},
        "paper_reference": {
            "network_analysis_mean_s_malicious": 32.57, "network_analysis_max_s_malicious": 8603.78,
            "network_analysis_mean_s_benign": 7.99, "total_mean_s_malicious": 40.26,
            "hardware": "Ryzen 9 5950X, 128 GB RAM (Rose et al., 2025, Bang 8-9)"},
    }
    save_json(result, out / "results.json")
    log.info("Tong thoi gian centrality tren 137 AST: networkx=%.3fs, O(n)=%.3fs, nhanh hon %.1f lan",
             tot_nx, tot_tree, tot_nx / tot_tree)
    log.info("Do doc log-log: %s", result["loglog_slope"])

    # Hinh
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    a = ax[0]
    a.loglog(df_syn.n_nodes, df_syn.tree_s, "o-", label="O(n) tren cay (de xuat)")
    d = df_syn.dropna(subset=["networkx_exact_s"])
    a.loglog(d.n_nodes, d.networkx_exact_s, "s-", label="networkx chinh xac (bai bao)")
    a.loglog(d.n_nodes, d.networkx_approx_k100_s, "^--", label="networkx xap xi k=100")
    a.set_xlabel("So nut cua cay"); a.set_ylabel("Thoi gian (giay)")
    a.set_title("(a) Cay gia lap"); a.grid(True, which="both", alpha=.3); a.legend()
    b = ax[1]
    for lab, mk in (("benign", "o"), ("malicious", "x")):
        g = df_real[df_real.label == lab]
        b.loglog(g.n_nodes, g.nx_centrality_s, mk, color="tab:orange", alpha=.7,
                 label=f"networkx - {lab}")
        b.loglog(g.n_nodes, g.tree_centrality_s, mk, color="tab:blue", alpha=.7,
                 label=f"O(n) - {lab}")
    b.set_xlabel("So nut AST"); b.set_ylabel("Thoi gian tinh centrality (giay)")
    b.set_title("(b) 137 AST PowerShell that"); b.grid(True, which="both", alpha=.3)
    b.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "fig_centrality_speed.png", dpi=200)
    log.info("Xong.")


if __name__ == "__main__":
    main()
