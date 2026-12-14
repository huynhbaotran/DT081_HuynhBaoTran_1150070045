# ĐÁNH GIÁ TIẾN ĐỘ ĐỀ TÀI DT081 SO VỚI YÊU CẦU

> Ngày đánh giá: 13/12/2026
> Căn cứ: file yêu cầu `DT081.docx` và nội dung thư mục `D:\DT081`.
> Phạm vi kiểm tra: chỉ đọc mã nguồn `.py` và các file kết quả trong `artifacts/`. **Không mở, không chạy** các file trong `powershell_data/benign` và `powershell_data/malicious`. Cũng không chạy lại script nào, nên mọi số liệu dưới đây lấy từ các file JSON đã lưu sẵn.

Ký hiệu: ✅ Đã làm · ⚠️ Mới làm một phần · ❌ Chưa làm

---

## 1. Tóm tắt nhanh

**Đã làm được:**
- Toàn bộ pipeline lõi trên EMBER 2018:
  - tải dữ liệu;
  - vector hóa 2381 đặc trưng;
  - temporal split (train 01–06/2018 · validation 07–08 · drift 09–10 · test chính thức);
  - baseline LightGBM;
  - đánh giá AUC và TPR@FPR≤1% trên 3 tập;
  - báo cáo feature drift bằng PSI.
- Một bản tái lập thô phương pháp của bài báo (AST → đồ thị → L-moments → Logistic Regression L1 + SMOTE) trên 137 script PowerShell.

**Còn thiếu (phần lớn là các yêu cầu “bắt buộc”):**
- Biến thể/cải tiến so với baseline.
- Calibration.
- Chạy nhiều lần (≥3 lần) hoặc cross-validation.
- Confidence interval / kiểm định thống kê.
- Phân tích lỗi, ablation, SHAP.
- Lưu log và cấu hình.
- Bộ tái lập gồm README, requirements lock, checksum/manifest.
- Phiếu tái lập bài báo.
- Bảng ánh xạ kết quả với paper.
- Unit/negative tests đúng nghĩa.
- Báo cáo 20–30 trang, slide/video, demo.

Ước lượng thô: phần **thực nghiệm lõi** đã xong khoảng **45–50%**. Phần **tài liệu, tái lập và báo cáo** gần như **chưa bắt đầu**.

---

## 2. Kết quả hiện có (lấy từ `artifacts/baseline_v1/*.json`)

Mô hình: LightGBM, 150 cây, `num_leaves=31`, `max_bin=31`, seed 42. Thời gian train 93,5 giây. Ngưỡng quyết định 0.5.

| Tập | Số mẫu | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC | TPR @ FPR≤1% |
|---|---|---|---|---|---|---|---|---|
| Validation (07–08/2018) | 96.846 | 0,9428 | 0,9524 | 0,9321 | 0,9422 | 0,9877 | 0,9883 | 0,8174 |
| Drift (09–10/2018) | 149.183 | 0,8946 | 0,9455 | 0,8828 | 0,9131 | 0,9623 | — | 0,6167 |
| Test chính thức EMBER | 200.000 | 0,9100 | 0,9075 | 0,9130 | 0,9102 | 0,9690 | — | 0,6334 |

Mức suy giảm theo thời gian (temporal degradation), so Validation với Drift:
- ROC-AUC giảm khoảng 0,025.
- TPR@1%FPR giảm khoảng **0,20** (từ 81,7% xuống 61,7%).

Feature drift (PSI, so 30.000 mẫu train với 30.000 mẫu drift):
- PSI trung bình 0,0365; trung vị 0,0033.
- 413/2381 đặc trưng có PSI ≥ 0,1.
- 12 đặc trưng có PSI ≥ 0,2.

Phần tái lập paper (`run_paper_results.py`) **không lưu kết quả ra file**, chỉ in ra màn hình. Hiện không có số liệu nào để đưa vào báo cáo.

---

## 3. Đối chiếu từng yêu cầu chi tiết

### 3.1. Phạm vi: câu hỏi nghiên cứu, giả thuyết, đối tượng đánh giá — ❌
- Chưa có tài liệu nào nêu câu hỏi nghiên cứu (RQ), giả thuyết hay đối tượng đánh giá.
- Thiết kế split trong code đã ngầm trả lời câu hỏi “mô hình suy giảm thế nào theo thời gian?”, nhưng chưa được viết ra.
- **Cần làm:** viết 2–3 RQ. Ví dụ:
  - RQ1: Baseline LightGBM suy giảm bao nhiêu khi dữ liệu trôi theo thời gian?
  - RQ2: Những nhóm đặc trưng nào trôi mạnh nhất, và có liên quan tới lỗi của mô hình không?
  - RQ3: Biến thể X có giảm được mức suy giảm không?

  Kèm theo giả thuyết và tiêu chí thành công đặt ra **trước khi** chạy.

### 3.2. Tài liệu nền: bài báo “Malware classification through AST and L-moments” — ⚠️
- **Đã có:** code trong `run_paper_results.py` cài đặt lại pipeline của paper:
  - AST → đồ thị vô hướng;
  - 3 độ đo trung tâm (degree, closeness, betweenness) × 4 L-moments, cộng số nút, ra 13 đặc trưng;
  - chia 80/20 phân tầng;
  - SMOTE;
  - Logistic Regression L1 với C=10.
- **Chưa có:**
  - Bản trích phương pháp, dữ liệu, metric của paper.
  - **Ít nhất 5 hạn chế hoặc điểm cần tái lập.**
- Cần kiểm tra lại với paper: các tham số trong code (13 đặc trưng, C=10, cách đánh chỉ số trong công thức L-moments, đồ thị vô hướng) có đúng như paper mô tả không. Hiện chỉ có comment “theo đúng bài báo”, chưa có trích dẫn trang/bảng.

### 3.3. Dữ liệu EMBER — ⚠️
| Mục | Trạng thái | Ghi chú |
|---|---|---|
| Dùng EMBER | ✅ | EMBER 2018 (feature version 2), file `ember_dataset_2018_2.tar.bz2`, ~1,7 GB nén |
| Script tải dữ liệu | ✅ | `dataset/ember2018/download_ember.py` (có resume) |
| Ghi phiên bản / ngày tải | ❌ | Ngày file là 08/10, nhưng chưa ghi vào tài liệu nào |
| Điều khoản sử dụng | ❌ | Đã có sẵn `ember-master/LICENSE.txt` và `licenses/`, nhưng chưa trích vào báo cáo |
| Checksum / manifest | ❌ | Chưa có SHA-256 cho file nén, các file `.jsonl` và các file `.npy` dẫn xuất |
| Schema, thống kê chất lượng dữ liệu | ⚠️ | Có các script `check_labels.py`, `check_monthly_labels.py`, `check_temporal.py`, `check_test_temporal.py`, `estimate_data.py`, nhưng **output không được lưu**. Cần chạy lại và lưu thành bảng |
| Loại bỏ trùng lặp | ⚠️ | `check_dataset.py` và `check_temporal_duplicates.py` **chỉ kiểm tra** trùng SHA-256 trong từng tập và giữa các tập. `vectorize_dataset.py` **không lọc trùng**. Kết quả kiểm tra không được lưu nên không chứng minh được là “không trùng” |
| Ngăn rò rỉ train–test | ⚠️ | Split theo tháng `appeared` là cách đúng. Mẫu không nhãn (-1) và mẫu ngoài 2018-01..10 đã bị loại. Còn thiếu: bằng chứng đã lưu rằng không có SHA giao nhau giữa các tập, và lưu ý rằng không dùng tập drift/test để chọn siêu tham số |

### 3.4. Triển khai cốt lõi — ⚠️
| Thành phần | Trạng thái | File |
|---|---|---|
| Load features | ✅ | `test_vectorize.py`: nạp `features.py` của EMBER, stub thư viện LIEF, không đọc byte PE |
| Temporal split | ✅ | `vectorize_dataset.py` → `artifacts/vectorized_v1/` |
| Train baseline | ✅ | `train_baseline.py` → `lightgbm_baseline.joblib` |
| **Calibrate** | ❌ | Chưa có calibration (Platt hoặc isotonic), chưa có reliability diagram, Brier score hay ECE. Ngưỡng đang cố định 0.5, chưa chọn ngưỡng theo FPR mục tiêu trên validation |
| Drift report | ✅ (cơ bản) | `analyze_feature_drift.py` → `feature_drift_psi.csv`, `feature_drift_summary.json`. Chưa ánh xạ chỉ số đặc trưng sang tên nhóm (byte histogram, header, section, imports…) |
| **Ít nhất một biến thể/cải tiến** | ❌ | Chưa có. Phần paper (AST/L-moments) là tái lập, không phải biến thể của baseline EMBER |

### 3.5. Thực nghiệm — ⚠️
| Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| ≥3 lần chạy hoặc cross-validation | ❌ | Baseline chỉ chạy 1 lần (seed 42). Phần paper chỉ 1 lần chia 80/20 |
| Cố định seed | ✅ | `SEED = 42` / `random_state=42` |
| Lưu cấu hình | ⚠️ | Một số tham số nằm trong file JSON kết quả, nhưng chưa có file config riêng (yaml/json) |
| Lưu log | ❌ | Log chỉ in ra console, không ghi file |
| Lưu artifact | ✅ | Có model, xác suất dự đoán và metric JSON |
| Không chỉ báo cáo Accuracy | ✅ | Đã có Precision, Recall, F1, ROC-AUC, PR-AUC, TPR@1%FPR và confusion matrix |

### 3.6. Đánh giá — ⚠️
| Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| AUC | ✅ | |
| TPR at low FPR | ⚠️ | Mới có mức FPR ≤ 1%. Nên bổ sung 0,1% và 0,5%, và chọn ngưỡng trên validation rồi áp sang drift/test |
| Temporal degradation | ⚠️ | Số liệu đã có nhưng chưa có bảng/biểu đồ chính thức. Chưa có đường suy giảm **theo từng tháng** (07, 08, 09, 10, 11, 12) |
| **Phân tích lỗi** | ❌ | Đã lưu xác suất dự đoán (`*_probabilities.npy`) nhưng chưa phân tích FP/FN: theo tháng, theo họ mã độc (trường `avclass`), theo mức tin cậy |
| **Độ ổn định** | ❌ | Cần nhiều seed hoặc bootstrap để có độ lệch chuẩn hoặc khoảng tin cậy |
| **Giới hạn** | ❌ | Chưa viết |
| **Chi phí tính toán/triển khai** | ⚠️ | Đã ghi thời gian train và thời gian suy luận. Chưa ghi RAM, kích thước model (~620 KB), dung lượng đĩa (~6,7 GB vector, ~11 GB dữ liệu) và cấu hình phần cứng |
| Kiểm định / CI, ablation | ❌ | |
| SHAP | ❌ | Thư viện `shap` **chưa được cài** trong `.venv`, dù đề bài yêu cầu |

### 3.7. Tái lập — ❌
| Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| Mã nguồn sạch | ⚠️ | Code đọc được, nhưng còn nằm phẳng ở thư mục gốc, có nhiều script thử nghiệm lẻ, **đường dẫn `D:\DT081` bị ghi cứng** và các số mẫu bị hard-code trong `assert` |
| requirements / environment lock | ❌ | Chưa có `requirements.txt` hay lock. `.venv` hiện có Python 3.12.10, lightgbm 4.7.0, scikit-learn 1.9.1, numpy 2.5.3, pandas 3.0.6, imbalanced-learn 0.14.2, networkx 3.7. Thiếu `shap` |
| README chạy từ đầu | ❌ | |
| Script tải/chuẩn bị dữ liệu | ⚠️ | Có script tải EMBER. Thiếu script giải nén và **thiếu script tạo XML từ `.ps1`**: thư mục `powershell_xml/` đã có sẵn nhưng không có code sinh ra nó trong project |
| Bảng ánh xạ kết quả với paper | ❌ | |

### 3.8. Báo cáo — ❌
- Chưa có báo cáo 20–30 trang.
- Chưa có phần mô tả đóng góp riêng.
- Lưu ý khi viết: **không tuyên bố vượt paper** nếu chưa có kiểm định thống kê.

### 3.9. Ràng buộc an toàn/đạo đức — ⚠️ (về thực hành thì đang ổn, nhưng chưa ghi thành văn bản)
- EMBER chỉ chứa đặc trưng đã trích xuất. `test_vectorize.py` stub LIEF và không đọc byte PE, như vậy là an toàn.
- `powershell_data/malicious` chứa **86 script độc hại thật** ở dạng `.ps1` không nén, không đặt mật khẩu. Cần:
  - ghi rõ nguồn công khai và giấy phép của bộ dữ liệu này;
  - lưu trữ trong máy ảo hoặc archive có mật khẩu;
  - **không đưa vào bản nộp hoặc repo công khai** (chỉ nộp phần XML/đặc trưng dẫn xuất);
  - ghi rõ quy trình xử lý an toàn trong báo cáo.
- Cần thêm mục threat model và đạo đức vào báo cáo.

---

## 4. Đối chiếu 8 bước thực hiện

| Bước | Nội dung | Trạng thái |
|---|---|---|
| 1 | Phiếu tái lập bài báo DOI 10.1016/j.cose.2024.104082 | ❌ Có code tái lập, chưa có phiếu |
| 2 | Tải/chuẩn bị EMBER, ghi nguồn, giấy phép, phiên bản, checksum, schema, thống kê chất lượng | ⚠️ Đã tải và vector hóa; thiếu tài liệu và checksum |
| 3 | Môi trường Python + LightGBM + **SHAP**, khóa phiên bản, cấu trúc thư mục, seed, phần cứng | ⚠️ Có venv và seed; thiếu SHAP, lock file và mô tả phần cứng |
| 4 | EDA / threat model; leakage, class imbalance, privacy, trust boundary, tiêu chí thành công | ⚠️ Có script kiểm tra nhãn, tháng và trùng lặp (output chưa lưu); chưa có threat model hay tiêu chí thành công |
| 5 | Baseline → load features, temporal split, train/calibrate, drift report; **unit/integration/negative tests** | ⚠️ Thiếu calibrate. `test_*.py` chỉ là script chạy thử, chưa phải test pytest; chưa có negative test (ví dụ vector sai kích thước, NaN, nhãn -1, tháng ngoài phạm vi) |
| 6 | Ma trận thí nghiệm có kiểm soát, lưu raw results, thời gian, tài nguyên, tham số | ⚠️ Mới có 1 cấu hình duy nhất |
| 7 | AUC, TPR@low FPR, temporal degradation, so sánh với paper, CI/kiểm định, phân tích lỗi, ablation | ⚠️ Mới có các metric cơ bản |
| 8 | Đóng gói demo, mã nguồn, dữ liệu dẫn xuất, báo cáo, slide/video, hướng dẫn tái lập; làm sạch secret/PII | ❌ |

---

## 5. Vấn đề cần lưu ý về phương pháp

1. **Paper và EMBER không khớp nhau.** Paper dùng AST của script (PowerShell). EMBER là đặc trưng tĩnh của file PE, không có AST. Hiện project đang chạy 2 nhánh tách rời. Báo cáo cần giải thích rõ:
   - “Tái lập có chọn lọc” = tái lập pipeline AST/L-moments trên dữ liệu PowerShell.
   - “Baseline, temporal split, drift” = làm trên EMBER.
   - Hoặc tìm cách nối hai nhánh, ví dụ áp ý tưởng L-moments để tóm tắt các nhóm đặc trưng EMBER và dùng làm biến thể.
2. **Bộ PowerShell rất nhỏ** (137 mẫu: 51 lành tính, 86 độc hại). Một lần chia 80/20 chỉ cho khoảng 28 mẫu test, nên kết quả dao động rất mạnh. Cần repeated stratified k-fold (ví dụ 5×10) và báo cáo mean ± std / CI. SMOTE phải nằm **trong** từng fold (dùng `imblearn.pipeline.Pipeline`).
3. **Phần PowerShell không có thông tin thời gian**, nên không đánh giá temporal drift được. Cần nêu đây là một hạn chế.
4. Trong `run_paper_results.py`, khối `except Exception: pass` **bỏ qua lỗi im lặng**. Nếu có file XML lỗi thì số mẫu bị giảm mà không ai biết. Cần log lại các file bị lỗi.
5. Tập test chính thức của EMBER **có cân bằng nhãn nhân tạo** (100k/100k), còn tập drift lệch nhãn (khoảng 56k lành tính và 93k độc hại). Cần lưu ý điều này khi so sánh Precision/Accuracy giữa các tập; nên ưu tiên AUC và TPR@FPR.

---

## 6. Việc cần làm tiếp (đề xuất theo thứ tự ưu tiên)

**Mức A: thiếu thì không đạt yêu cầu bắt buộc**
1. Thêm ít nhất 1 **biến thể/cải tiến** trên EMBER. Gợi ý (chọn 1–2):
   - (a) Calibration (isotonic/Platt) + chọn ngưỡng theo FPR mục tiêu trên validation.
   - (b) Retrain định kỳ hoặc sliding window (thêm dữ liệu 07–08 rồi đánh giá trên 09–10).
   - (c) Loại bỏ các đặc trưng có PSI cao rồi đo lại mức suy giảm.
   - (d) Cân lại trọng số mẫu gần đây.
2. Chạy **≥3 seed** (hoặc bootstrap tập đánh giá) cho baseline và biến thể. Báo cáo mean ± std và CI 95%.
3. Thêm **calibration** + reliability diagram + Brier/ECE.
4. **Phân tích lỗi**: FP/FN theo tháng và theo họ mã độc (`avclass`), phân bố xác suất của FN.
5. **SHAP**: cài `shap`, vẽ top features; so với top PSI để xem đặc trưng trôi có phải đặc trưng quan trọng không.
6. Đường **degradation theo từng tháng** (07 → 12/2018) cho AUC và TPR@0,1%/1% FPR.
7. Làm lại phần paper bằng **repeated stratified CV**, lưu kết quả ra JSON, và lập **bảng ánh xạ với paper**.

**Mức B: tái lập và tài liệu**
8. Viết `requirements.txt` (hoặc `pip freeze > requirements-lock.txt`), `README.md` chạy từ đầu đến cuối, và file config chung (đường dẫn tương đối, seed, tham số).
9. Tính SHA-256 cho file nén, các file `.jsonl` và `.npy` → `MANIFEST.sha256`. Ghi phiên bản, ngày tải và giấy phép EMBER.
10. Chạy lại các script `check_*` và lưu output ra `artifacts/data_quality/` để làm bằng chứng cho dedup và chống leakage.
11. Bổ sung script hoặc hướng dẫn tạo `powershell_xml/` từ `.ps1` (dùng PowerShell AST parser, chỉ phân tích cú pháp, không thực thi).
12. Ghi log ra file (`logging`) và lưu thông tin phần cứng, RAM, thời gian.
13. Viết test bằng pytest: shape/NaN của vector, split đúng tháng, không giao SHA giữa các tập; negative test cho nhãn -1, tháng ngoài phạm vi, file XML hỏng.
14. Sắp lại cấu trúc thư mục, ví dụ `src/`, `scripts/`, `tests/`, `configs/`, `artifacts/`, `reports/`. Gom các script thử nghiệm lẻ vào `scripts/exploration/`.

**Mức C: nộp bài**
15. Phiếu tái lập paper (bài toán, giả định, pipeline, dữ liệu, metric, kết quả mục tiêu, ≥5 hạn chế).
16. Báo cáo 20–30 trang: RQ, giả thuyết, threat model, đạo đức, kết quả, hạn chế, chi phí, đóng góp riêng.
17. Slide/video ngắn và demo (ví dụ một script nhận vector hoặc file XML và trả về xác suất).
18. Làm sạch trước khi nộp: không kèm `powershell_data/malicious` dạng thô, không kèm `.venv` và dữ liệu 11 GB; kiểm tra không có secret hay thông tin cá nhân.

---

## 7. Danh mục file hiện có và vai trò

| File / thư mục | Vai trò |
|---|---|
| `dataset/ember2018/download_ember.py` | Tải EMBER 2018 |
| `dataset/ember2018/ember2018/*.jsonl` | Dữ liệu đặc trưng thô EMBER (~11 GB) |
| `ember-master/` | Mã nguồn EMBER gốc (trích đặc trưng, LICENSE) |
| `test_vectorize.py` | Nạp extractor EMBER, vector hóa thử 1 mẫu |
| `test_batch.py` | Vector hóa thử 100 dòng |
| `train_smoke_test.py` | Train thử LightGBM trên 400 mẫu |
| `check_dataset.py`, `check_temporal_duplicates.py` | Kiểm tra trùng SHA-256 và giao nhau giữa các tập |
| `check_labels.py`, `check_monthly_labels.py`, `check_temporal.py`, `check_test_temporal.py`, `estimate_data.py` | Thống kê nhãn và phân bố theo tháng |
| `vectorize_dataset.py` | Vector hóa toàn bộ + temporal split → `artifacts/vectorized_v1/` |
| `train_baseline.py` | Train baseline LightGBM, đánh giá validation |
| `evaluate_drift.py`, `evaluate_test.py` | Đánh giá trên tập drift và test |
| `analyze_feature_drift.py` | Tính PSI cho 2381 đặc trưng |
| `artifacts/baseline_v1/` | Model, xác suất dự đoán, metric JSON, báo cáo PSI |
| `powershell_data/` | 51 script lành tính và 86 script độc hại (**không mở**) |
| `powershell_xml/` | AST của các script trên dạng XML |
| `run_paper_results.py` | Tái lập pipeline AST + L-moments + LR-L1 của paper |
