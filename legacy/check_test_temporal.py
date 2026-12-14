
import json
from collections import Counter
from pathlib import Path

path = Path(
    r"D:\DT081\dataset\ember2018\ember2018\test_features.jsonl"
)

monthly = Counter()
labels = Counter()
missing_appeared = 0

print("Dang kiem tra test_features.jsonl...")

with path.open("r", encoding="utf-8") as f:
    for line in f:
        obj = json.loads(line)
        labels[obj.get("label")] += 1

        appeared = obj.get("appeared")
        if appeared:
            monthly[str(appeared)[:7]] += 1
        else:
            missing_appeared += 1

print("\nPHAN BO NHAN TEST")
for label in sorted(labels, key=lambda x: str(x)):
    print(f"Nhãn {label}: {labels[label]:,}")

print(f"\nMẫu thiếu appeared: {missing_appeared:,}")

if monthly:
    print("Tháng sớm nhất:", min(monthly))
    print("Tháng muộn nhất:", max(monthly))

    print("\nPhân bố theo tháng:")
    for month in sorted(monthly):
        print(f"{month}: {monthly[month]:,}")

print("\nKiem tra test hoan tat.")
