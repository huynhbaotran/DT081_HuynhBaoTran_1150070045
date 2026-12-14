
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"D:\DT081")
from test_vectorize import extractor

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")
OUT_DIR = Path(r"D:\DT081\artifacts\vectorized_v1")

FEATURES = 2381

# So luong mau da kiem tra tu cac buoc truoc
EXPECTED = {
    "train": 303971,
    "validation": 96846,
    "drift": 149183,
    "test": 200000,
}

OUT_DIR.mkdir(parents=True, exist_ok=True)

print("Thu muc dau ra:", OUT_DIR)
print("Tong so mau du kien:", sum(EXPECTED.values()))
print("So dac trung moi mau:", FEATURES)

X = {}
y = {}
counts = {name: 0 for name in EXPECTED}

for name, n in EXPECTED.items():
    X[name] = np.lib.format.open_memmap(
        OUT_DIR / f"X_{name}.npy",
        mode="w+",
        dtype=np.float32,
        shape=(n, FEATURES),
    )
    y[name] = np.empty(n, dtype=np.int8)


def get_split(month, is_test=False):
    if is_test:
        return "test"

    if "2018-01" <= month <= "2018-06":
        return "train"
    if "2018-07" <= month <= "2018-08":
        return "validation"
    if "2018-09" <= month <= "2018-10":
        return "drift"

    # Bo qua cac mau ngoai giai doan nghien cuu
    return None


def process_file(path, is_test=False):
    global_processed = 0

    print(f"\nDang xu ly: {path.name}")
    start_file = time.time()

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            label = obj.get("label")

            if label not in (0, 1):
                continue

            month = str(obj.get("appeared", ""))[:7]
            split = get_split(month, is_test)

            if split is None:
                continue

            idx = counts[split]

            if idx >= EXPECTED[split]:
                raise RuntimeError(
                    f"Vuot so mau du kien o {split}: {idx + 1}"
                )

            vector = extractor.process_raw_features(obj)
            vector = np.asarray(vector, dtype=np.float32)

            if vector.shape != (FEATURES,):
                raise ValueError(
                    f"Vector sai kich thuoc: {vector.shape}"
                )

            if not np.isfinite(vector).all():
                raise ValueError(
                    f"Gia tri khong huu han: {obj.get('sha256')}"
                )

            X[split][idx] = vector
            y[split][idx] = label
            counts[split] += 1
            global_processed += 1

            if global_processed % 10000 == 0:
                print(
                    f"  {path.name}: {global_processed:,} mau "
                    f"| train={counts['train']:,} "
                    f"val={counts['validation']:,} "
                    f"drift={counts['drift']:,} "
                    f"test={counts['test']:,}"
                )

    print(
        f"Hoan tat {path.name} trong "
        f"{time.time() - start_file:.1f} giay"
    )


start = time.time()

try:
    for i in range(6):
        process_file(
            DATA_DIR / f"train_features_{i}.jsonl"
        )

    process_file(
        DATA_DIR / "test_features.jsonl",
        is_test=True,
    )

    print("\nKIEM TRA SO LUONG SAU VECTOR HOA")

    for name, expected in EXPECTED.items():
        actual = counts[name]
        print(f"{name}: {actual:,} / {expected:,}")

        if actual != expected:
            raise RuntimeError(
                f"So luong mau khong khop o {name}"
            )

    print("\nLUU NHAN VA HOAN TAT")

    for name in EXPECTED:
        X[name].flush()
        np.save(OUT_DIR / f"y_{name}.npy", y[name])

    print("Tong thoi gian:", round(time.time() - start, 1), "giay")
    print("Du lieu da luu tai:", OUT_DIR)
    print("VECTOR HOA TOAN BO DU LIEU THANH CONG")

finally:
    for matrix in X.values():
        matrix.flush()

    X.clear()
