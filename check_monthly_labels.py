
import json
from collections import defaultdict
from pathlib import Path

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")

monthly = defaultdict(lambda: {0: 0, 1: 0, -1: 0})

for i in range(6):
    path = DATA_DIR / f"train_features_{i}.jsonl"
    print(f"Dang doc {path.name}...")

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            month = str(obj.get("appeared", ""))[:7]
            label = obj.get("label")

            if month and label in (0, 1, -1):
                monthly[month][label] += 1

print("\nPHAN BO NHAN THEO THANG")
print(f"{'Thang':<10} {'Benign':>10} {'Malware':>10} {'Unknown':>10} {'Tong':>10}")
print("-" * 54)

for month in sorted(monthly):
    counts = monthly[month]
    total = counts[0] + counts[1] + counts[-1]
    print(
        f"{month:<10} {counts[0]:>10,} "
        f"{counts[1]:>10,} {counts[-1]:>10,} {total:>10,}"
    )

print("\nKiem tra phan bo nhan hoan tat.")
