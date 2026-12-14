
import json
import gc
import time
from pathlib import Path

import joblib
import numpy as np
import lightgbm as lgb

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
OUT.mkdir(parents=True, exist_ok=True)

SEED = 42
BATCH_SIZE = 5000

print("=== LIGHTGBM BASELINE: FULL TRAIN ===")

# Nạp nhãn và mở ma trận đặc trưng theo memory mapping.
X_train = np.load(DATA / "X_train.npy", mmap_mode="r")
y_train = np.load(DATA / "y_train.npy")

X_val = np.load(DATA / "X_validation.npy", mmap_mode="r")
y_val = np.load(DATA / "y_validation.npy")

print("Train shape:", X_train.shape)
print("Validation shape:", X_val.shape)
print("Train label counts:", np.unique(y_train, return_counts=True))
print("Validation label counts:", np.unique(y_val, return_counts=True))

assert X_train.shape == (303971, 2381)
assert len(y_train) == 303971
assert X_val.shape == (96846, 2381)
assert len(y_val) == 96846
assert set(np.unique(y_train)) == {0, 1}
assert set(np.unique(y_val)) == {0, 1}

# LightGBM nhận toàn bộ mẫu train.
# Chỉ sử dụng 2 luồng và giới hạn bin để giảm bộ nhớ.
model = lgb.LGBMClassifier(
    objective="binary",
    n_estimators=150,
    learning_rate=0.05,
    num_leaves=31,
    max_bin=31,
    min_child_samples=100,
    colsample_bytree=0.8,
    reg_lambda=1.0,
    random_state=SEED,
    n_jobs=2,
    force_col_wise=True,
    verbosity=-1,
)

print("\nBat dau huan luyen tren TOAN BO 303,971 mau...")
train_start = time.time()

try:
    model.fit(X_train, y_train)
except Exception:
    print("\nHUAN LUYEN THAT BAI. Kiem tra traceback ben tren.")
    raise

train_seconds = time.time() - train_start
print(f"Huan luyen hoan tat sau {train_seconds:.1f} giay")

# Lưu model ngay sau khi huấn luyện.
model_path = OUT / "lightgbm_baseline.joblib"
joblib.dump(model, model_path)
print("Da luu model:", model_path)

# Dự đoán validation theo từng lô.
print("\nDanh gia tren toan bo validation...")
probabilities = np.empty(len(y_val), dtype=np.float32)

for start in range(0, len(y_val), BATCH_SIZE):
    end = min(start + BATCH_SIZE, len(y_val))
    probabilities[start:end] = model.predict_proba(
        X_val[start:end]
    )[:, 1]
    print(f"Validation: {end:,}/{len(y_val):,}")

predictions = (probabilities >= 0.5).astype(np.int8)

fpr, tpr, _ = roc_curve(y_val, probabilities)
eligible = np.where(fpr <= 0.01)[0]

tn, fp, fn, tp = confusion_matrix(
    y_val, predictions, labels=[0, 1]
).ravel()

results = {
    "experiment": "LightGBM full-train baseline",
    "seed": SEED,
    "training_samples": int(len(y_train)),
    "validation_samples": int(len(y_val)),
    "features": int(X_train.shape[1]),
    "n_estimators": 150,
    "max_bin": 31,
    "threshold": 0.5,
    "training_seconds": round(train_seconds, 2),
    "accuracy": float(accuracy_score(y_val, predictions)),
    "precision": float(precision_score(
        y_val, predictions, zero_division=0
    )),
    "recall": float(recall_score(
        y_val, predictions, zero_division=0
    )),
    "f1": float(f1_score(y_val, predictions, zero_division=0)),
    "roc_auc": float(roc_auc_score(y_val, probabilities)),
    "average_precision": float(
        average_precision_score(y_val, probabilities)
    ),
    "tpr_at_fpr_le_0_01": float(np.max(tpr[eligible])),
    "confusion_matrix": {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    },
}

with (OUT / "results_baseline.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

np.save(OUT / "validation_probabilities.npy", probabilities)

print("\n=== VALIDATION RESULTS ===")
for key, value in results.items():
    print(f"{key}: {value}")

print("\nModel:", model_path)
print("Metrics:", OUT / "results_baseline.json")
print("BASELINE COMPLETE")

del X_train, X_val, y_train, y_val, probabilities, predictions
gc.collect()
