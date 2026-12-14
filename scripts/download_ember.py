import os
import requests

URL = "https://ember.elastic.co/ember_dataset_2018_2.tar.bz2"
import pathlib
OUTPUT = str(pathlib.Path(__file__).resolve().parents[1] / "dataset" / "ember2018" / "ember_dataset_2018_2.tar.bz2")
pathlib.Path(OUTPUT).parent.mkdir(parents=True, exist_ok=True)
CHUNK_SIZE = 1024 * 1024  # 1 MB

existing_size = os.path.getsize(OUTPUT) if os.path.exists(OUTPUT) else 0

headers = {}
if existing_size > 0:
    headers["Range"] = f"bytes={existing_size}-"
    print(f"Tiếp tục từ {existing_size / (1024**3):.2f} GB")
else:
    print("Bắt đầu tải từ đầu...")

with requests.get(URL, headers=headers, stream=True, timeout=60) as r:
    r.raise_for_status()

    if existing_size > 0 and r.status_code == 200:
        print("Server không hỗ trợ resume. Xóa file cũ và tải lại từ đầu.")
        raise SystemExit(1)

    total = int(r.headers.get("Content-Length", 0)) + existing_size

    with open(OUTPUT, "ab" if existing_size > 0 else "wb") as f:
        downloaded = existing_size

        for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)

                percent = downloaded / total * 100 if total else 0
                print(
                    f"\rĐã tải: {downloaded / (1024**3):.2f} GB "
                    f"/ {total / (1024**3):.2f} GB "
                    f"({percent:.1f}%)",
                    end=""
                )

print("\nTải hoàn tất.")