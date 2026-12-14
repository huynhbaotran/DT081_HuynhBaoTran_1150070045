
import json
from pathlib import Path
from collections import Counter

ROOT = Path(r"D:\DT081\dataset\ember2018\ember2018")

PARTITIONS = {
    "train": set(),
    "validation": set(),
    "drift": set(),
    "test": set(),
}

COUNTS = Counter()
MISSING_SHA = Counter()


def get_partition(appeared, is_test=False):
    if is_test:
        return "test"

    if not appeared or len(appeared) < 7:
        return None

    # EMBER appeared format: YYYY-MM
    try:
        year, month = map(int, appeared[:7].split("-"))
    except (ValueError, AttributeError):
        return None

    if year != 2018:
        return None

    if 1 <= month <= 6:
        return "train"
    if 7 <= month <= 8:
        return "validation"
    if 9 <= month <= 10:
        return "drift"

    return None


def scan_file(path, is_test=False):
    print("Scanning:", path.name)

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                COUNTS["invalid_json"] += 1
                continue

            label = record.get("label")

            # Ignore unlabeled and invalid labels
            if label not in (0, 1):
                continue

            partition = get_partition(
                record.get("appeared"), is_test
            )

            if partition is None:
                continue

            sha = record.get("sha256")

            if not sha:
                MISSING_SHA[partition] += 1
                continue

            COUNTS[f"{partition}_labeled"] += 1
            PARTITIONS[partition].add(sha)


# Scan train feature files; old records outside 2018
# and unlabeled records are excluded.
for i in range(6):
    path = ROOT / f"train_features_{i}.jsonl"
    if path.exists():
        scan_file(path)

# The official test file represents the final test period.
test_path = ROOT / "test_features.jsonl"
if test_path.exists():
    scan_file(test_path, is_test=True)

print("\n=== PARTITION COUNTS ===")
for name, hashes in PARTITIONS.items():
    print(
        f"{name}: {COUNTS[name + '_labeled']:,} labeled records, "
        f"{len(hashes):,} unique SHA256"
    )

print("\n=== CROSS-PARTITION OVERLAP ===")
names = list(PARTITIONS)

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        overlap = PARTITIONS[a] & PARTITIONS[b]
        print(f"{a} vs {b}: {len(overlap):,} shared SHA256")

print("\n=== MISSING SHA256 ===")
for name, count in MISSING_SHA.items():
    print(f"{name}: {count:,}")

print("\nDUPLICATE CHECK COMPLETE")
