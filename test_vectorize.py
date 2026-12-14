
import sys
import json
import importlib.util
import types
from pathlib import Path

import numpy as np

# Duong dan source EMBER va dataset
SOURCE = Path(r"D:\DT081\ember-master\ember\features.py")
DATA = Path(
    r"D:\DT081\dataset\ember2018\ember2018\train_features_0.jsonl"
)

# Chi stub LIEF de import phan xu ly feature da co san.
# Khong doc byte PE va khong thuc thi file malware.
lief_stub = types.ModuleType("lief")
lief_stub.__version__ = "0.9.0"
sys.modules["lief"] = lief_stub

# Nap truc tiep file features.py, khong import ca package ember
spec = importlib.util.spec_from_file_location(
    "ember_features_standalone", SOURCE
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

# Doc dung mot mau JSONL
with DATA.open("r", encoding="utf-8") as f:
    sample = json.loads(next(f))

print("SHA256:", sample.get("sha256"))
print("Label:", sample.get("label"))
print("Appeared:", sample.get("appeared"))

# Chuyen raw features thanh vector theo source EMBER
extractor = module.PEFeatureExtractor(
    feature_version=2,
    print_feature_warning=False
)
vector = extractor.process_raw_features(sample)

print("So chieu theo source:", extractor.dim)
print("Shape vector:", vector.shape)
print("Kieu du lieu:", vector.dtype)
print("Tat ca gia tri huu han:", bool(np.isfinite(vector).all()))
print("10 gia tri dau:", vector[:10])

assert vector.shape == (2381,), (
    f"Can 2381 chieu, nhung nhan duoc {vector.shape}"
)
assert vector.dtype == np.float32
assert np.isfinite(vector).all()

print("\nTHANH CONG: Da vector hoa mot mau EMBER.")
