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
tests/                    31 kiểm thử pytest (đơn vị và âm tính)
report/build/             mã dựng báo cáo Word và slide (tệp .docx nộp riêng)
legacy/                   mã giữa kỳ, giữ nguyên để đối chiếu
artifacts/                kết quả: mô hình, JSON, CSV, log, hình (hình trong báo cáo: artifacts/report_v2; tệp .npy/.joblib lớn không đưa vào git)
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
   | `experiments\e4_model_comparison.py` | Logistic L1 và mạng nơ-ron × 3 seed, cùng cách chia với R1 | khoảng 24 phút |
   | `experiments\e5_ablation_forest.py` | Rừng ngẫu nhiên và bỏ từng nhóm đặc trưng × 3 seed | khoảng 22 phút |
   | `experiments\e6_shap_errors_cost.py` | Chi phí, SHAP + PSI, phân tích lỗi theo họ | khoảng 5 phút |
   | `experiments\e7_figures_tables.py` | Vẽ hình và lập `artifacts/report/summary.json` | dưới 1 phút |
   | `experiments\e8_calibration_threshold.py` | Hiệu chỉnh xác suất, cập nhật ngưỡng, bootstrap so sánh (cần e3, e4, e5) | khoảng 3 phút |
   | `experiments\e10_lightgbm_capacity.py` | LightGBM 150, 300, 600, 1.000 cây × 3 seed | khoảng 12 phút |
   | `experiments\e11_compare_mlp_lightgbm.py` | So LightGBM với mạng nơ-ron theo họ mã độc (cần e3, e4, e10) | khoảng 1 phút |
   | `experiments\e9_report_figures.py` | Hình cho báo cáo 7 phần (cần e7, e8, e10) | dưới 1 phút |

   Thời gian của e4 và e5 đo khi hai lệnh chạy cùng lúc. Mã TN1 đến TN8 trong báo cáo tương ứng với: TN1 = e0, TN2 = e3, TN3 = e4 và e5, TN4 = e5, TN5 = e6, TN6 = e8, TN7 = e10 và e11, TN8 = e6 và e1.

   Demo: `scripts\demo_predict.py 6 1` chấm điểm 6 mẫu và in lý do.

   Mỗi lệnh chạy theo dạng `.venv\Scripts\python <tên script>`.

4. **Báo cáo** (cần Node.js):
   ```powershell
   cd report\build; npm install; node build_report_v2.js
   ```

Mỗi thư mục `artifacts/<thí nghiệm>/` chứa `run.log`, `config_snapshot.json` và `environment.json`, đủ để biết kết quả được tạo bằng cấu hình và phiên bản thư viện nào.

## An toàn và đạo đức

- Chỉ dùng **đặc trưng đã trích xuất** của EMBER. Không tải, không mở và không thực thi tệp mã độc.
- Bộ trích xuất của EMBER được nạp với thư viện LIEF đã thay bằng mô-đun rỗng, nên không có byte PE nào bị đọc.
- Thư mục `powershell_data/` (script giữa kỳ, có mã độc thật) **bị loại khỏi git** và không được đưa vào bản nộp.

## Giấy phép dữ liệu

Mã nguồn EMBER dùng giấy phép MIT và AGPL-3.0 (xem `ember-master/licenses/`). Dữ liệu được tải từ https://github.com/elastic/ember.
