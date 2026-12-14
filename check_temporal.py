
import json
from collections import Counter
from pathlib import Path

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")

for i in range(6):
    path = DATA_DIR / f"train_features_{i}.jsonl"
    months = Counter()
    missing = 0
    unknown = 0

    print(f"Dang doc {path.name}...")

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)

            if obj.get("label") == -1:
                unknown += 1
                continue

            appeared = obj.get("appeared")

            if appeared:
                months[str(appeared)[:7]] += 1
            else:
                missing += 1

    print("So mau co nhan:", sum(months.values()) + missing)
    print("Thieu appeared:", missing)
    print("So mau unknown:", unknown)

    if months:
        print("Thang som nhat:", min(months))
        print("Thang muon nhat:", max(months))
        print("10 thang co nhieu mau nhat:")
        for month, count in months.most_common(10):
            print(f"  {month}: {count:,}")

    print("-" * 45)

print("Kiem tra temporal hoan tat.")
