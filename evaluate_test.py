
import json
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    roc_curve,
)

BASE = Path(r"D:\DT081\artifacts")
DATA = BASE / "vectorized_v1"
OUT = BASE / "baseline_v1"

MODEL_PATH = OUT / "lightgbm_baseline.joblib"
BATCH_SIZE = 5000
THRESHOLD = 0.5

print("=== FINAL TEST EVALUATION ===")
print("Loading model and test data...")

model = joblib.load(MODEL_PATH)
X = np.load(DATA / "X_test.npy", mmap_mode="r")
y = np.load(DATA / "y_test.npy")

print("Test shape:", X.shape)
print("Label counts:", np.unique(y, return_counts=True))

assert X.shape == (200000, 2381)
assert len(y) == 200000
assert set(np.unique(y)) == {0, 1}

probabilities = np.empty(len(y), dtype=np.float32)
start_time = time.time()

for start in range(0, len(y), BATCH_SIZE):
    end = min(start + BATCH_SIZE, len(y))
    probabilities[start:end] = model.predict_proba(
        X[start:end]
    )[:, 1]
    print(f"Test: {end:,}/{len(y):,}")

predictions = (probabilities >= THRESHOLD).astype(np.int8)

fpr, tpr, _ = roc_curve(y, probabilities)
eligible = np.where(fpr <= 0.01)[0]

tn, fp, fn, tp = confusion_matrix(
    y, predictions, labels=[0, 1]
).ravel()

results = {
    "experiment": "LightGBM baseline - final temporal test",
    "samples": int(len(y)),
    "features": int(X.shape[1]),
    "threshold": THRESHOLD,
    "evaluation_seconds": round(time.time() - start_time, 2),
    "accuracy": float(accuracy_score(y, predictions)),
    "precision": float(precision_score(
        y, predictions, zero_division=0
    )),
    "recall": float(recall_score(
        y, predictions, zero_division=0
    )),
    "f1": float(f1_score(y, predictions, zero_division=0)),
    "roc_auc": float(roc_auc_score(y, probabilities)),
    "average_precision": float(
        average_precision_score(y, probabilities)
    ),
    "tpr_at_fpr_le_0_01": float(np.max(tpr[eligible])),
    "confusion_matrix": {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    },
}

with (OUT / "results_test.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

np.save(OUT / "test_probabilities.npy", probabilities)

print("\n=== FINAL TEST RESULTS ===")
for key, value in results.items():
    print(f"{key}: {value}")

print("\nResults saved:", OUT / "results_test.json")
print("FINAL TEST EVALUATION COMPLETE")
