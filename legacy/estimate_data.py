
import json
from collections import Counter
from pathlib import Path

DATA_DIR = Path(r"D:\DT081\dataset\ember2018\ember2018")

counts = Counter()

for i in range(6):
    path = DATA_DIR / f"train_features_{i}.jsonl"
    print(f"Scanning {path.name}...")

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            label = obj.get("label")
            appeared = str(obj.get("appeared", ""))

            if label in (0, 1):
                if appeared.startswith("2018-01") or appeared.startswith("2018-02"):
                    period = "train_2018_01_02"
                elif appeared.startswith(("2018-03", "2018-04", "2018-05", "2018-06")):
                    period = "train_2018_03_06"
                elif appeared.startswith(("2018-07", "2018-08")):
                    period = "validation_2018_07_08"
                elif appeared.startswith(("2018-09", "2018-10")):
                    period = "drift_test_2018_09_10"
                else:
                    period = "other"

                counts[(period, label)] += 1

print("\nSAMPLE COUNTS")
for period in sorted({k[0] for k in counts}):
    benign = counts[(period, 0)]
    malware = counts[(period, 1)]
    total = benign + malware

    print(
        f"{period:25s} benign={benign:>8,} "
        f"malware={malware:>8,} total={total:>8,}"
    )

print("\nDONE")
