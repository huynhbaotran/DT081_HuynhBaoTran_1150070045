# DT081 – Phát hiện mã độc có tính đến thời gian trên EMBER 2018

Đồ án môn An toàn bảo mật hệ thống thông tin. Đề tài tái lập có chọn lọc và mở rộng bài báo:

> Rose, A. J., et al. (2025). Malware classification through Abstract Syntax Trees and L-moments. *Computers & Security, 148*, 104082. https://doi.org/10.1016/j.cose.2024.104082

Phần cuối kỳ khắc phục 3 hạn chế của bài báo:
1. **Thời gian phân tích chậm**: đo chi phí trên từng mẫu; bổ trợ thêm thuật toán centrality O(n) cho cây AST.
2. **Chia dữ liệu ngẫu nhiên, dễ "biết trước đề"**: chia theo tháng xuất hiện, chọn ngưỡng trên validation, so sánh trực tiếp với cách chia ngẫu nhiên.
3. **Đối tượng nghiên cứu hẹp**: mở rộng sang tệp PE Windows với EMBER 2018 (750.000 mẫu).

## Cấu trúc thư mục

```
configs/default.json      cấu hình chung: đường dẫn, seed, tham số LightGBM, cách chia tập
src/dt081/                mã dùng chung (dữ liệu, metric, centrality O(n), L-moments, log)
scripts/                  tải, giải nén (kiểm tra SHA-256), vector hóa EMBER
experiments/              mỗi thí nghiệm một script, ghi kết quả vào artifacts/<tên>/
tests/                    27 kiểm thử pytest (đơn vị và âm tính)
report/                   báo cáo Word và mã dựng báo cáo (report/build)
legacy/                   mã giữa kỳ, giữ nguyên để đối chiếu
artifacts/                kết quả: dự đoán, mô hình, JSON, log, hình (không đưa vào git)
```

## Chạy lại từ đầu

Yêu cầu: Python 3.12, khoảng 25 GB đĩa trống, tối thiểu 8 GB RAM. Mọi lệnh chạy ở thư mục gốc của dự án.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
```

1. **Dữ liệu** (khoảng 1,7 GB nén, 11 GB sau giải nén). Bước giải nén có kiểm tra SHA-256 với giá trị công bố trong README của EMBER:
   ```powershell
   .venv\Scripts\python scripts\download_ember.py
   .venv\Scripts\python scripts\extract_ember.py
   .venv\Scripts\python scripts\vectorize_ember.py
   ```
2. **Kiểm thử**:
   ```powershell
   .venv\Scripts\python -m pytest -q tests
   ```
3. **Thí nghiệm** (thời gian đo trên i5-12450H, 7,7 GB RAM):

   | Lệnh | Nội dung | Thời gian |
   |---|---|---|
   | `experiments\e0_data_audit.py` | Checksum, metadata, kiểm tra trùng SHA, thống kê | khoảng 1 phút |
   | `experiments\e1_centrality_speed.py` | (Bổ trợ) Centrality O(n) so với NetworkX | khoảng 6 phút |
   | `experiments\e3_ember_temporal.py` | R1–R4 × 3 seed, đánh giá theo tháng, ngưỡng, bootstrap | khoảng 60 phút |
   | `experiments\e6_shap_errors_cost.py` | Chi phí, SHAP + PSI, phân tích lỗi theo họ | khoảng 5 phút |
   | `experiments\e7_figures_tables.py` | Vẽ hình và lập `artifacts/report/summary.json` | dưới 1 phút |

   Mỗi lệnh chạy theo dạng `.venv\Scripts\python <tên script>`.

4. **Báo cáo** (cần Node.js):
   ```powershell
   cd report\build; npm install; node build_report.js
   ```

Mỗi thư mục `artifacts/<thí nghiệm>/` chứa `run.log`, `config_snapshot.json` và `environment.json`, đủ để biết kết quả được tạo bằng cấu hình và phiên bản thư viện nào.

## An toàn và đạo đức

- Chỉ dùng **đặc trưng đã trích xuất** của EMBER. Không tải, không mở và không thực thi tệp mã độc.
- Bộ trích xuất của EMBER được nạp với thư viện LIEF đã thay bằng mô-đun rỗng, nên không có byte PE nào bị đọc.
- Thư mục `powershell_data/` (script giữa kỳ, có mã độc thật) **bị loại khỏi git** và không được đưa vào bản nộp.

## Giấy phép dữ liệu

Mã nguồn EMBER dùng giấy phép MIT và AGPL-3.0 (xem `ember-master/licenses/`). Dữ liệu được tải từ https://github.com/elastic/ember.
