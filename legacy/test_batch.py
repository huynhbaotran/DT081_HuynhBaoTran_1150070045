
import json
import time
import numpy as np
from pathlib import Path

# Nap script kiem tra mot mau de tai su dung extractor
from test_vectorize import extractor

DATA = Path(
    r"D:\DT081\dataset\ember2018\ember2018\train_features_0.jsonl"
)

N = 100
labels = []
vectors = []
start = time.time()

with DATA.open("r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i >= N:
            break

        sample = json.loads(line)
        label = sample["label"]

        # Chi kiem tra mau co nhan supervised hop le
        if label not in (0, 1):
            continue

        vector = extractor.process_raw_features(sample)

        if vector.shape != (2381,):
            raise ValueError(f"Mau {i}: shape sai {vector.shape}")

        if not np.isfinite(vector).all():
            raise ValueError(f"Mau {i}: co NaN/Inf")

        vectors.append(vector)
        labels.append(label)

elapsed = time.time() - start

print("So dong da doc toi da:", N)
print("So mau nhan 0/1:", len(labels))
print("Shape:", np.asarray(vectors).shape)
print("Phan bo nhan:", {
    0: labels.count(0),
    1: labels.count(1)
})
print("Thoi gian (giay):", round(elapsed, 2))
print("Kiem tra vector batch: THANH CONG")
