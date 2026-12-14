
import json
import sys
import time
from pathlib import Path

import numpy as np
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score

sys.path.insert(0, r"D:\DT081")
from test_vectorize import extractor

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")
SAMPLES_PER_CLASS = 200

samples = {0: [], 1: []}
start = time.time()

print("Dang tim 200 mau cho moi nhan...")

for i in range(6):
    path = DATA_DIR / f"train_features_{i}.jsonl"
    print(f"Dang doc {path.name}...")

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            label = obj.get("label")

            if label not in (0, 1):
                continue

            if len(samples[label]) < SAMPLES_PER_CLASS:
                vector = extractor.process_raw_features(obj)
                samples[label].append(vector)

            if all(len(samples[y]) >= SAMPLES_PER_CLASS for y in (0, 1)):
                break

    if all(len(samples[y]) >= SAMPLES_PER_CLASS for y in (0, 1)):
        break

print(f"Nhãn 0: {len(samples[0])} mẫu")
print(f"Nhãn 1: {len(samples[1])} mẫu")

if not all(len(samples[y]) >= SAMPLES_PER_CLASS for y in (0, 1)):
    raise RuntimeError("Khong tim du mau cho ca hai nhan.")

X = np.asarray(samples[0] + samples[1], dtype=np.float32)
y = np.asarray(
    [0] * len(samples[0]) + [1] * len(samples[1]),
    dtype=np.int32,
)

print("Kich thuoc X:", X.shape)
print("Du lieu hop le:", np.isfinite(X).all())

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

model = lgb.LGBMClassifier(
    n_estimators=100,
    learning_rate=0.1,
    num_leaves=31,
    random_state=42,
    n_jobs=-1,
    verbosity=-1,
)

print("Bat dau huan luyen LightGBM...")
model.fit(X_train, y_train)

pred = model.predict(X_val)
prob = model.predict_proba(X_val)[:, 1]

print("Accuracy:", round(accuracy_score(y_val, pred), 4))
print("ROC-AUC:", round(roc_auc_score(y_val, prob), 4))
print("Thoi gian tong:", round(time.time() - start, 2), "giay")
print("SMOKE TEST THANH CONG")
