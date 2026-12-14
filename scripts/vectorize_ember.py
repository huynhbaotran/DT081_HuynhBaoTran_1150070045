"""Vector hoa EMBER 2018 va chia theo thoi gian -> artifacts/vectorized_v1/ (X_*.npy, y_*.npy).

Tuong duong legacy/vectorize_dataset.py (ban giua ky) nhung dung duong dan tuong doi va cau
hinh chung. Chi doc dac trung tho dang JSON; khong doc byte PE, khong chay file ma doc.
Chay mot lan (~30-60 phut); cac thi nghiem sau doc memmap nen khong can nap het vao RAM.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from dt081.config import CFG, path
from dt081.ember_data import SPLITS, ember_extractor, month_to_split


def main():
    out = path("vectorized")
    out.mkdir(parents=True, exist_ok=True)
    ext = ember_extractor()
    expected = CFG["expected_counts"]
    X = {s: np.lib.format.open_memmap(out / f"X_{s}.npy", mode="w+", dtype=np.float32,
                                      shape=(expected[s], CFG["n_features"])) for s in SPLITS}
    y = {s: np.empty(expected[s], dtype=np.int8) for s in SPLITS}
    count = {s: 0 for s in SPLITS}
    files = [(path("ember_raw") / f"train_features_{i}.jsonl", False) for i in range(6)]
    files.append((path("ember_raw") / "test_features.jsonl", True))
    t0 = time.time()
    for f, is_test in files:
        print("Dang xu ly", f.name)
        with f.open(encoding="utf-8") as fh:
            for line in fh:
                obj = json.loads(line)
                if obj.get("label") not in (0, 1):
                    continue
                split = month_to_split(str(obj.get("appeared", ""))[:7], is_test)
                if split is None:
                    continue
                v = np.asarray(ext.process_raw_features(obj), dtype=np.float32)
                if v.shape != (CFG["n_features"],) or not np.isfinite(v).all():
                    raise ValueError(f"Vector loi: {obj.get('sha256')}")
                i = count[split]
                X[split][i] = v
                y[split][i] = obj["label"]
                count[split] += 1
    for s in SPLITS:
        if count[s] != expected[s]:
            raise RuntimeError(f"{s}: {count[s]} != {expected[s]}")
        X[s].flush()
        np.save(out / f"y_{s}.npy", y[s])
    print(f"Xong trong {time.time() - t0:.0f}s:", count)


if __name__ == "__main__":
    main()
