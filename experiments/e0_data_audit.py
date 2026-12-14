"""TN0 - Kiem toan du lieu EMBER (buoc 2 & 4 cua de bai).

1. Checksum SHA-256 file nen so voi gia tri cong bo trong README cua EMBER.
2. Quet metadata (thang, sha256, nhan, avclass) cho 4 tap, doi chieu voi y_*.npy.
3. Kiem tra trung lap SHA-256 trong tung tap va GIUA cac tap (chong ro ri).
4. Thong ke chat luong: so mau theo thang & nhan, ty le mau khong nhan, so ho ma doc.
Ket qua: artifacts/metadata/meta_<tap>.csv, artifacts/e0_data_audit/*.json
"""
import hashlib
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd

from dt081.config import CFG, path, save_json, start_run
from dt081.ember_data import SPLITS, scan_metadata


def sha256_file(f: Path) -> str:
    h = hashlib.sha256()
    with f.open("rb") as fh:
        for chunk in iter(lambda: fh.read(8 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out, log = start_run("e0_data_audit")
    report = {}

    # 1. Checksum
    t = time.time()
    arch = path("ember_archive")
    digest = sha256_file(arch)
    report["archive"] = {
        "file": arch.name, "bytes": arch.stat().st_size, "sha256": digest,
        "expected_sha256": CFG["ember_archive_sha256"],
        "match": digest == CFG["ember_archive_sha256"],
        "download_date_file_mtime": time.strftime("%Y-%m-%d", time.localtime(arch.stat().st_mtime)),
    }
    log.info("Checksum file nen: %s (khop=%s, %.1fs)", digest, report["archive"]["match"], time.time() - t)

    manifest = []
    for f in sorted(path("ember_raw").glob("*")):
        manifest.append({"file": f.name, "bytes": f.stat().st_size})
    for f in sorted(path("vectorized").glob("*.npy")):
        manifest.append({"file": f"vectorized_v1/{f.name}", "bytes": f.stat().st_size})
    report["manifest"] = manifest

    # 2. Metadata
    t = time.time()
    scan = scan_metadata(log)
    log.info("Quet xong trong %.1fs", time.time() - t)
    report["skipped"] = scan["skipped"]
    meta_dir = path("metadata")
    meta_dir.mkdir(parents=True, exist_ok=True)
    metas = {}
    for s in SPLITS:
        df = pd.DataFrame(scan["rows"][s], columns=["sha256", "month", "label", "avclass"])
        y = np.load(path("vectorized") / f"y_{s}.npy")
        assert len(df) == CFG["expected_counts"][s] == len(y), s
        assert np.array_equal(df["label"].to_numpy(), y), f"nhan khong khop o {s}"
        df.to_csv(meta_dir / f"meta_{s}.csv", index=False)
        metas[s] = df
        log.info("%s: %d mau, nhan khop 100%% voi y_%s.npy", s, len(df), s)

    # 3. Trung lap
    dup = {}
    for s, df in metas.items():
        dup[f"within_{s}"] = int(df["sha256"].duplicated().sum())
    names = list(SPLITS)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            dup[f"{a}_vs_{b}"] = int(len(set(metas[a]["sha256"]) & set(metas[b]["sha256"])))
    report["duplicates_sha256"] = dup
    log.info("Trung lap: %s", dup)

    # 4. Thong ke
    stats = {}
    for s, df in metas.items():
        by_month = df.groupby(["month", "label"]).size().unstack(fill_value=0)
        mal = df[df["label"] == 1]
        stats[s] = {
            "n": len(df), "benign": int((df["label"] == 0).sum()), "malware": int(len(mal)),
            "months": {m: {"benign": int(r.get(0, 0)), "malware": int(r.get(1, 0))}
                       for m, r in by_month.iterrows()},
            "n_families": int(mal["avclass"].replace("", np.nan).nunique()),
            "malware_without_family": int((mal["avclass"] == "").sum()),
            "top10_families": mal["avclass"].value_counts().head(10).to_dict(),
        }
    report["stats"] = stats
    save_json(report, out / "data_audit.json")
    log.info("Xong. Ket qua: %s", out / "data_audit.json")


if __name__ == "__main__":
    main()
