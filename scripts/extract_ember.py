"""Giai nen EMBER 2018 va kiem tra SHA-256 so voi gia tri cong bo trong README cua EMBER."""
import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "configs" / "default.json").read_text(encoding="utf-8"))
arch = ROOT / CFG["paths"]["ember_archive"]
h = hashlib.sha256()
with arch.open("rb") as f:
    for chunk in iter(lambda: f.read(8 << 20), b""):
        h.update(chunk)
assert h.hexdigest() == CFG["ember_archive_sha256"], "SHA-256 khong khop - file tai ve bi loi"
print("SHA-256 khop:", h.hexdigest())
with tarfile.open(arch, "r:bz2") as t:
    t.extractall(arch.parent, filter="data")  # filter='data' chan duong dan doc hai
print("Da giai nen vao", arch.parent / "ember2018")
