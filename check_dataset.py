import json
import glob

DATASET = r"D:\DT081\dataset\ember2018\ember2018"

train_hashes = set()
train_duplicates = 0
test_hashes = set()
test_duplicates = 0

print("=== KIỂM TRA DUPLICATE SHA-256 ===")

# Đọc train
for filepath in sorted(glob.glob(DATASET + r"\train_features_*.jsonl")):
    print("Đang kiểm tra:", filepath)

    with open(filepath, encoding="utf-8") as f:
        for line in f:
            x = json.loads(line)
            sha = x["sha256"]

            if sha in train_hashes:
                train_duplicates += 1
            else:
                train_hashes.add(sha)

# Đọc test
print("\nĐang kiểm tra test...")

with open(DATASET + r"\test_features.jsonl", encoding="utf-8") as f:
    for line in f:
        x = json.loads(line)
        sha = x["sha256"]

        if sha in test_hashes:
            test_duplicates += 1
        else:
            test_hashes.add(sha)

# Kiểm tra giao nhau train-test
leakage = len(train_hashes & test_hashes)

print("\n=== KẾT QUẢ ===")
print("Unique SHA train:", len(train_hashes))
print("Duplicate trong train:", train_duplicates)
print("Unique SHA test:", len(test_hashes))
print("Duplicate trong test:", test_duplicates)
print("SHA xuất hiện cả train và test:", leakage)