"""Demo: cham diem mot vai mau EMBER thang 11-12/2018 bang mo hinh R1 va in ly do (SHAP).

Chi doc dac trung da trich xuat, khong mo hay chay tep PE nao.
Cach dung: python scripts/demo_predict.py [so mau] [seed chon mau]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import lightgbm as lgb
import numpy as np

from dt081.config import path
from dt081.ember_data import feature_groups, load_split

sys.stdout.reconfigure(encoding="utf-8")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    e3 = path("artifacts") / "e3_ember_temporal"
    booster = lgb.Booster(model_file=str(e3 / "models" / "temporal_baseline_s0.txt"))
    runs = json.loads((e3 / "results_runs.json").read_text(encoding="utf-8"))
    thr = runs["temporal_baseline_s0"]["thresholds_from_validation"]["val_fpr_0.01"]
    X, y, meta = load_split("test")
    rows = np.sort(np.random.default_rng(seed).choice(len(y), n, replace=False))
    block = np.asarray(X[rows], dtype=np.float32)
    p, c = booster.predict(block), booster.predict(block, pred_contrib=True)[:, :-1]
    groups = feature_groups()
    print(f"Ngưỡng cảnh báo (FPR 1% trên validation): {thr:.3f}")
    for i, r in enumerate(rows):
        by_group = {g: c[i][groups == g].sum() for g in np.unique(groups)}
        top = sorted(by_group.items(), key=lambda kv: -abs(kv[1]))[:3]
        print(f"{meta.sha256[r][:12]}  {meta.month[r]}  điểm={p[i]:.3f}  "
              f"{'CẢNH BÁO ' if p[i] >= thr else 'cho qua  '} nhãn thật: {'độc hại' if y[r] else 'lành tính'} "
              f"({meta.avclass[r] or '-'})  lý do: " + ", ".join(f"{g} {v:+.2f}" for g, v in top))


if __name__ == "__main__":
    main()
