"""Doc cau hinh, tao thu muc ket qua, ghi log va thong tin moi truong.

Moi thi nghiem goi `start_run(ten)` de co:
  - thu muc artifacts/<ten>/
  - file log artifacts/<ten>/run.log (vua in man hinh vua ghi file)
  - file environment.json (phien ban thu vien, CPU, RAM) phuc vu tai lap
"""
from __future__ import annotations

import json
import logging
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "default.json"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return json.load(f)


CFG = load_config()


def path(key: str) -> Path:
    """Tra ve duong dan tuyet doi cua mot muc trong cfg['paths']."""
    return ROOT / CFG["paths"][key]


def save_json(obj, file: Path) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("w", encoding="utf-8") as f:
        json.dump(_clean_nan(obj), f, indent=2, ensure_ascii=False, default=_json_default)


def _clean_nan(o):
    """NaN/inf -> None de file JSON hop le (doc duoc bang JavaScript)."""
    import math
    try:
        import numpy as np
        if isinstance(o, np.floating):
            o = float(o)
    except ImportError:
        pass
    if isinstance(o, float) and not math.isfinite(o):
        return None
    if isinstance(o, dict):
        return {k: _clean_nan(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean_nan(v) for v in o]
    return o


def _json_default(o):
    try:
        import numpy as np
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.floating):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
    except ImportError:
        pass
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"Khong serialize duoc {type(o)}")


def environment_info() -> dict:
    info = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    try:
        import psutil
        info["ram_total_gb"] = round(psutil.virtual_memory().total / 2**30, 2)
    except ImportError:
        pass
    for mod in ["numpy", "scipy", "sklearn", "lightgbm", "networkx",
                "imblearn", "pandas", "matplotlib", "lmoments3"]:
        try:
            info[mod] = __import__(mod).__version__
        except Exception:
            pass
    return info


def start_run(name: str) -> tuple[Path, logging.Logger]:
    out = path("artifacts") / name
    out.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for h in (logging.StreamHandler(sys.stdout),
              logging.FileHandler(out / "run.log", mode="w", encoding="utf-8")):
        h.setFormatter(fmt)
        logger.addHandler(h)
    save_json(environment_info(), out / "environment.json")
    save_json(CFG, out / "config_snapshot.json")
    logger.info("Bat dau thi nghiem %s -> %s", name, out)
    return out, logger


def peak_memory_mb() -> float | None:
    """RAM cao nhat cua tien trinh (Windows: peak working set)."""
    try:
        import psutil
        mi = psutil.Process().memory_info()
        peak = getattr(mi, "peak_wset", None) or mi.rss
        return round(peak / 2**20, 1)
    except ImportError:
        return None
