
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")

for i in range(6):
    path = DATA_DIR / f"train_features_{i}.jsonl"
    counts = Counter()

    print(f"Dang kiem tra {path.name} ...")

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            counts[obj["label"]] += 1

    print(
        f"{path.name}: "
        f"benign (0)={counts[0]:,}, "
        f"malware (1)={counts[1]:,}, "
        f"unknown (-1)={counts[-1]:,}"
    )

print("Kiem tra nhan hoan tat.")
