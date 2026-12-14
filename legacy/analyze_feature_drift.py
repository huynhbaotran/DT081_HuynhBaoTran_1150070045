
import csv
import json
from pathlib import Path

import numpy as np

BASE = Path(r"D:\DT081\artifacts")
DATA = BASE / "vectorized_v1"
OUT = BASE / "baseline_v1"

N_FEATURES = 2381
SAMPLE_SIZE = 30000
N_QUANTILES = 10
EPS = 1e-6
SEED = 42

print("=== FEATURE DRIFT ANALYSIS ===")

X_train = np.load(DATA / "X_train.npy", mmap_mode="r")
X_drift = np.load(DATA / "X_drift.npy", mmap_mode="r")

rng = np.random.default_rng(SEED)
n_train = min(SAMPLE_SIZE, len(X_train))
n_drift = min(SAMPLE_SIZE, len(X_drift))

idx_train = rng.choice(len(X_train), n_train, replace=False)
idx_drift = rng.choice(len(X_drift), n_drift, replace=False)

train_sample = np.asarray(X_train[idx_train], dtype=np.float32)
drift_sample = np.asarray(X_drift[idx_drift], dtype=np.float32)

print("Train sample:", train_sample.shape)
print("Drift sample:", drift_sample.shape)

rows = []
quantiles = np.linspace(0, 1, N_QUANTILES + 1)[1:-1]

for j in range(N_FEATURES):
    a = train_sample[:, j]
    b = drift_sample[:, j]

    # Constant Train feature: detect values that differ in Drift.
    if np.all(a == a[0]):
        v = float(a[0])
        edges = np.array([
            -np.inf,
            np.nextafter(v, -np.inf),
            np.nextafter(v, np.inf),
            np.inf,
        ])
    else:
        inner_edges = np.unique(np.quantile(a, quantiles))
        edges = np.concatenate((
            [-np.inf],
            inner_edges,
            [np.inf],
        ))

    p = np.histogram(a, bins=edges)[0].astype(np.float64)
    q = np.histogram(b, bins=edges)[0].astype(np.float64)

    p /= p.sum()
    q /= q.sum()

    # Smoothing avoids log(0); normalize after smoothing.
    p = np.maximum(p, EPS)
    q = np.maximum(q, EPS)
    p /= p.sum()
    q /= q.sum()

    psi = float(np.sum((q - p) * np.log(q / p)))

    rows.append({
        "feature_index": j,
        "psi": psi,
        "train_mean": float(np.mean(a)),
        "drift_mean": float(np.mean(b)),
        "train_std": float(np.std(a)),
        "drift_std": float(np.std(b)),
    })

rows.sort(key=lambda item: item["psi"], reverse=True)

csv_path = OUT / "feature_drift_psi.csv"
with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

psi_values = [r["psi"] for r in rows]

summary = {
    "method": "PSI using train-sample quantile bins",
    "seed": SEED,
    "train_sample_size": n_train,
    "drift_sample_size": n_drift,
    "features": N_FEATURES,
    "mean_psi": float(np.mean(psi_values)),
    "median_psi": float(np.median(psi_values)),
    "features_psi_ge_0_1": sum(x >= 0.1 for x in psi_values),
    "features_psi_ge_0_2": sum(x >= 0.2 for x in psi_values),
    "top_20_features": rows[:20],
}

json_path = OUT / "feature_drift_summary.json"
with json_path.open("w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("\n=== PSI SUMMARY ===")
for key, value in summary.items():
    if key != "top_20_features":
        print(f"{key}: {value}")

print("\n=== TOP 10 FEATURES BY PSI ===")
for item in rows[:10]:
    print(
        f"Feature {item['feature_index']}: "
        f"PSI={item['psi']:.4f}, "
        f"train_mean={item['train_mean']:.4f}, "
        f"drift_mean={item['drift_mean']:.4f}"
    )

print("\nSaved:", csv_path)
print("Saved:", json_path)
print("FEATURE DRIFT ANALYSIS COMPLETE")
