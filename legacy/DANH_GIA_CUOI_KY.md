# ĐÁNH GIÁ TIẾN ĐỘ CUỐI KỲ — ĐỀ TÀI DT081

> Ngày: 14/12/2026
> Căn cứ:
> - Yêu cầu `DT081.docx`
> - Slide giữa kỳ `11_TMĐT_1150070045_HuynhBaoTran.pptx`
> - Bài báo Rose et al., *Computers & Security* 148 (2025) 104082
> - Nội dung hiện có trong `D:\DT081`
>
> Phạm vi kiểm tra: chỉ đọc mã nguồn và các file kết quả. **Không mở, không chạy** file nào trong `powershell_data/`. Không chạy lại thực nghiệm nào. Mọi số liệu lấy từ các file JSON đã lưu và từ bài báo.
>
> Từ lần đánh giá trước (`DANH_GIA_TIEN_DO.md`, ngày 13/12) đến nay, **thư mục chưa có thay đổi nào** về code hay kết quả.

Ký hiệu: ✅ Đã có · ⚠️ Mới một phần · ❌ Chưa có

---

## 0. Kết luận nhanh

**Hướng đi có đúng không?** Về cơ bản là đúng. Ba hạn chế bạn chọn đều có căn cứ rõ trong bài báo:
- Bảng 8, Bảng 9 và Hình 6(c) cho thấy thời gian phân tích lớn.
- Mục 5 cho thấy bài báo chia ngẫu nhiên 80/20.
- Mục 2.3 cho thấy bài báo chỉ xét PowerShell.

Hướng xử lý cũng khớp với kế hoạch trên slide 8: chuyển sang EMBER, chia theo thời gian, dùng LightGBM, giải thích bằng SHAP.

**Nhưng hiện mới có khoảng 40% phần thực nghiệm cuối kỳ.** Cụ thể:

| Hạn chế cần cải thiện | Đã có gì | Đã có bằng chứng "cải thiện" chưa? |
|---|---|---|
| 1. Thời gian phân tích chậm | Có thời gian train (93 s) và thời gian dự đoán (4,5 s cho 200k mẫu) trên EMBER | ❌ **Chưa đo** thời gian trích đặc trưng. **Chưa so sánh** cùng điều kiện với pipeline của bài báo |
| 2. Chia ngẫu nhiên, dễ "biết trước đề" | Đã chia train/validation/drift/test theo tháng; đã đo được suy giảm theo thời gian | ⚠️ Mới **chỉ ra** vấn đề, chưa có cơ chế **khắc phục** (ví dụ retrain, cập nhật mô hình). Chưa có kết quả so sánh "chia ngẫu nhiên vs chia theo thời gian" trên cùng dữ liệu, mà đây chính là bằng chứng trực tiếp cho hạn chế 2 |
| 3. Đối tượng nghiên cứu hẹp | Đã chạy trọn pipeline trên ~750k file PE của EMBER 2018 | ✅ Có. Nhưng cần lập luận rõ trong báo cáo, xem mục 4, rủi ro R1 |

**Rủi ro lớn nhất:** bài báo dùng AST của script, còn EMBER là file nhị phân PE và không có AST. Nếu chỉ "đổi sang EMBER + LightGBM" thì giảng viên dễ nhận xét là *đổi bài toán chứ không cải thiện phương pháp*. Mình đề xuất bổ sung **một cải tiến ngay trên chính phương pháp của bài báo** cho hạn chế 1: tính centrality trên cây với độ phức tạp O(n), xem mục 1.3.

---

## 1. Hạn chế 1: Thời gian phân tích chậm

### 1.1. Bài báo nói gì
- Bảng 8 (script lành tính): tổng thời gian trung bình **14,29 s**, lớn nhất 760 s.
- Bảng 9 (script độc hại): tổng trung bình **40,26 s**, lớn nhất **8.689 s (khoảng 2,4 giờ)**. Phần lớn thời gian nằm ở bước *network analysis* (trung bình 32,57 s).
- Phần cứng dùng trong bài báo: Ryzen 9 5950X, 128 GB RAM, không dùng GPU.
- Nguyên nhân: betweenness và closeness được tính bằng thuật toán tổng quát cho mọi đồ thị (Brandes, BFS từ từng node), độ phức tạp **O(n·m)**, xấp xỉ O(n²) trên cây. Hình 6(c) cho thấy thời gian tăng rất nhanh theo số node.

### 1.2. Hiện trạng trong DT081
| Mục | Trạng thái | Ghi chú |
|---|---|---|
| Thời gian train LightGBM | ✅ | 93,48 s cho 303.971 mẫu (`results_baseline.json`) |
| Thời gian dự đoán | ✅ | Drift 3,58 s / 149k mẫu; test 4,51 s / 200k mẫu, tức **khoảng 0,02 ms mỗi mẫu** |
| Thời gian **trích đặc trưng** mỗi mẫu | ❌ | Chưa đo. Bài báo tính cả bước sinh AST và tính centrality, nên muốn so công bằng thì phải đo bước này |
| Thời gian pipeline bài báo trên 137 XML | ❌ | `run_paper_results.py` không đo thời gian |
| Thời gian theo kích thước (số node) | ❌ | Chưa có biểu đồ tương tự Hình 6(c) |
| Bảng so sánh thời gian | ❌ | |

**Lưu ý so sánh công bằng:** EMBER cung cấp sẵn đặc trưng thô dạng JSON. Bước dùng LIEF để phân tích file PE gốc **không có** trong project, và cũng không nên làm vì phải xử lý mã độc thật. Vì vậy báo cáo phải ghi rõ đang so sánh **"vector hóa từ đặc trưng thô + dự đoán"** với **"tính đồ thị + centrality + L-moments + dự đoán"**. Không được ghi là "nhanh hơn X lần toàn bộ hệ thống".

### 1.3. Cần làm
1. **(Đề xuất chính) Tính centrality chính xác trong O(n) cho cây AST.** Đây là cải tiến trực tiếp trên phương pháp của bài báo. Vì AST là cây nên:
   - degree: đếm số cạnh, O(n);
   - closeness: tổng khoảng cách từ mọi node tính bằng kỹ thuật *rerooting* qua kích thước cây con, O(n);
   - betweenness: số cặp node có đường đi qua v = ((n−1)² − Σ cᵢ²) / 2, trong đó cᵢ là kích thước các nhánh khi bỏ v, O(n).

   Kết quả cho ra **cùng giá trị** với networkx, nên phải có test chứng minh sai lệch nhỏ hơn 1e-9, nhưng chạy nhanh hơn rất nhiều. Đo trên 137 XML thật và trên cây sinh ngẫu nhiên kích thước 10² đến 10⁵ node (an toàn vì không dùng mã độc). Vẽ biểu đồ thời gian theo số node, so với Hình 6(c) của bài báo.
2. Đo thời gian vector hóa EMBER mỗi mẫu (lấy ngẫu nhiên khoảng 10.000 dòng JSON) và thời gian dự đoán mỗi mẫu.
3. Lập **bảng chi phí**: thời gian/mẫu (trung bình, trung vị, p95, max), RAM, kích thước model, cấu hình máy. Ghi rõ là *chạy trên máy khác với bài báo*.

---

## 2. Hạn chế 2: Chia tập ngẫu nhiên, dễ "biết trước đề"

### 2.1. Bài báo nói gì
- Mục 5: chia phân tầng (stratified) 80% train / 20% test **ngẫu nhiên**, không quan tâm thời điểm xuất hiện của mẫu.
- Bảng 5–7: cùng một script (Invoke-Assembly, Invoke-DllInjection…) xuất hiện cả bản gốc lẫn bản obfuscate. Chia ngẫu nhiên thì các biến thể của cùng một script có thể rơi vào cả train và test, gây **rò rỉ dữ liệu**. Bài báo không kiểm tra điều này.
- Mục 7.1: dùng grid search có CV để chọn C. Mục 7.2: chọn ngưỡng theo Youden (0,67) và theo hàm chi phí. **Không rõ ngưỡng được chọn trên tập nào**; nếu chọn trên chính tập test thì đó cũng là "biết trước đề".

### 2.2. Hiện trạng trong DT081
| Mục | Trạng thái | Ghi chú |
|---|---|---|
| Chia theo thời gian | ✅ | Train 01–06/2018 (303.971) · Validation 07–08 (96.846) · Drift 09–10 (149.183) · Test chính thức (200.000) |
| Loại mẫu không nhãn và mẫu ngoài giai đoạn | ✅ | Trong `vectorize_dataset.py` |
| Kiểm tra SHA trùng giữa các tập | ⚠️ | Có `check_temporal_duplicates.py` nhưng **kết quả không được lưu**, nên chưa chứng minh được |
| Đo suy giảm theo thời gian | ✅ | AUC 0,988 → 0,962; **TPR@1%FPR 0,817 → 0,617** |
| Feature drift (PSI) | ✅ | 413 đặc trưng có PSI ≥ 0,1; 12 đặc trưng có PSI ≥ 0,2 |
| **So sánh chia ngẫu nhiên với chia theo thời gian trên cùng dữ liệu** | ❌ | Đây là **bằng chứng trực tiếp** cho hạn chế 2: chia ngẫu nhiên cho điểm cao "ảo" hơn bao nhiêu |
| Suy giảm theo **từng tháng** | ❌ | Mới có theo khối 2 tháng |
| Chọn ngưỡng trên validation rồi áp sang drift/test | ❌ | Đang cố định ngưỡng 0,5 |
| **Cơ chế khắc phục drift** | ❌ | Mới đo được suy giảm, chưa có biến thể nào cải thiện được nó |
| SHAP | ❌ | Chưa cài thư viện `shap` |
| Nhiều lần chạy / khoảng tin cậy | ❌ | Mới chạy 1 lần với seed 42 |

### 2.3. Cần làm
1. **Thí nghiệm A: chia ngẫu nhiên vs chia theo thời gian.** Gộp các tháng 01–10, chia ngẫu nhiên phân tầng (giống bài báo), rồi so với cách chia theo tháng. Cùng mô hình, cùng số lượng mẫu train. Kỳ vọng: cách chia ngẫu nhiên cho AUC và TPR cao hơn, chứng tỏ đánh giá kiểu bài báo bị lạc quan.
2. **Đường suy giảm theo tháng** 07 → 12/2018 cho AUC, TPR@0,1%/1% FPR, Recall.
3. **Chọn ngưỡng trên validation** theo 3 cách (Youden, chi phí như bài báo, FPR mục tiêu 1%), rồi áp nguyên ngưỡng đó sang drift/test. Có thể làm thêm calibration (isotonic).
4. **Thí nghiệm B: biến thể khắc phục drift.** Chọn 1–2 cách:
   - (a) Retrain có thêm dữ liệu 07–08, rồi đánh giá trên 09–10 và test.
   - (b) Sliding window: chỉ dùng 6 tháng gần nhất.
   - (c) Bỏ các đặc trưng có PSI cao rồi đo lại.

   So với baseline xem mức suy giảm có giảm không.
5. **SHAP** trên validation và drift: tìm đặc trưng quan trọng và đặc trưng thay đổi đóng góp nhiều nhất; đối chiếu với top PSI. Đây là mục 4 trong kế hoạch slide 8.
6. Chạy **≥3 seed** (hoặc bootstrap tập đánh giá 1.000 lần), báo cáo mean ± std và CI 95%.
7. Chạy lại kiểm tra trùng SHA và **lưu kết quả** làm bằng chứng không rò rỉ.

---

## 3. Hạn chế 3: Đối tượng nghiên cứu hẹp

### 3.1. Bài báo nói gì
- Chỉ dùng 7.014 script PowerShell (5.085 độc hại, 1.929 lành tính).
- Phần "Future work" tự nhận cần mở rộng sang *"any binary, script, or library"*.

### 3.2. Hiện trạng trong DT081
| Mục | Trạng thái | Ghi chú |
|---|---|---|
| Mở rộng sang file PE Windows (EMBER 2018) | ✅ | 750.000 mẫu có nhãn, 2381 đặc trưng tĩnh |
| Tái lập trên PowerShell | ⚠️ | 137 script (nguồn: `wikijm/PowerShell-AdminScripts`, `samratashok/nishang`). Slide giữa kỳ ghi Accuracy 96,43%, F1 97,30%, nhưng **không có file kết quả lưu lại**. Tập test chỉ khoảng 28 mẫu, chia một lần |
| Ghi chú nguồn và giấy phép dữ liệu | ❌ | Có trên slide 9, chưa có trong project |
| Script tạo XML từ `.ps1` | ❌ | Không có trong project. Format XML hiện tại (`<Node Type="…">`) cũng khác với Listing 1 của bài báo (tên thẻ là loại node, có thuộc tính Name/TypeName/Operator) |

### 3.3. Cần làm
1. Trong báo cáo, nói rõ: mở rộng **đối tượng** (script → file nhị phân) và **quy mô** (137 / 7.014 → khoảng 750k), chứ **không** phải áp nguyên phương pháp AST lên file PE. Cách này giữ khung đánh giá (temporal split, TPR@FPR thấp, chi phí, giải thích) và đổi biểu diễn đặc trưng.
2. (Tùy chọn, làm "cầu nối" giữa hai phần) **Áp ý tưởng L-moments của bài báo lên EMBER:** dùng L-moments tóm tắt các phân bố có sẵn trong EMBER (byte histogram, byte-entropy, entropy/kích thước section), huấn luyện LR và LightGBM rồi so với baseline 2381 đặc trưng. Kết quả cho biết ý tưởng của bài báo có tổng quát được sang file PE không.
3. Làm lại phần PowerShell bằng **repeated stratified 5-fold × 10 lần**, SMOTE đặt trong từng fold, lưu JSON. Thêm ngưỡng Youden như bài báo để có thể đặt vào bảng ánh xạ.

---

## 4. Rủi ro và điểm cần sửa để "đúng hướng"

| # | Rủi ro | Cách xử lý |
|---|---|---|
| R1 | Bị nhận xét "đổi bài toán, không cải thiện phương pháp" | Thêm cải tiến O(n) ở mục 1.3 (cải tiến trực tiếp trên bài báo), và tùy chọn thêm L-moments trên EMBER ở mục 3.3 |
| R2 | **So sánh số liệu khác dữ liệu.** EMBER đạt AUC 0,97, bài báo đạt 0,84, nhưng hai bộ dữ liệu khác hẳn nhau | Đề bài cấm *"tuyên bố vượt paper nếu chưa có kiểm định phù hợp"*. Chỉ so trên cùng dữ liệu (PowerShell 137 mẫu, hoặc EMBER khi chia ngẫu nhiên và chia theo thời gian) |
| R3 | Kết quả PowerShell 96% dễ bị hiểu là "tái lập tốt hơn bài báo" | Slide đã giải thích đúng (dữ liệu nhỏ, hai nguồn tách biệt). Cần thêm CV và CI để thấy độ dao động |
| R4 | So sánh thời gian không công bằng | Ghi rõ bước nào được đo, máy nào, xem mục 1.2 |
| R5 | Bài báo ghi dùng Newton-Cholesky + L1, nhưng scikit-learn **không hỗ trợ L1 với solver này**. Code hiện tại dùng `saga` | Nêu đây là một điểm không tái lập được chính xác, và giải thích lý do chọn `saga` |
| R6 | Code hiện tại tính L-moments bằng công thức tự viết; bài báo dùng thư viện `lmoments3` | Thêm test so sánh với `lmoments3` (hoặc với công thức Hosking) |
| R7 | `run_paper_results.py` có `except: pass` | Log lại các file lỗi; báo cáo số file đọc được và số file lỗi |
| R8 | 86 script độc hại để dạng thô | Không đưa vào bản nộp; chỉ nộp XML/đặc trưng; ghi rõ quy trình xử lý an toàn |

---

## 5. Các yêu cầu chung của đề bài còn thiếu

| Yêu cầu | Trạng thái |
|---|---|
| Câu hỏi nghiên cứu, giả thuyết, tiêu chí thành công | ❌ Gợi ý 3 RQ bám theo 3 hạn chế: RQ1 chi phí, RQ2 đánh giá theo thời gian, RQ3 tổng quát hóa |
| Phiếu tái lập bài báo + ≥5 hạn chế | ⚠️ Đã có trên slide (2 hạn chế + kết quả). Cần đủ ≥5 hạn chế. Có thể thêm: rò rỉ biến thể obfuscate, ngưỡng có thể chọn trên tập test, không công bố dữ liệu (*"available on request"*), mâu thuẫn solver/L1, chỉ dùng đặc trưng cấu trúc, so với Defender không cùng điều kiện |
| Checksum / manifest, phiên bản, giấy phép EMBER | ❌ |
| requirements / lock môi trường, README chạy từ đầu | ❌ |
| Cấu hình + log lưu ra file | ❌ |
| Unit / integration / negative tests | ❌ (ví dụ: so centrality O(n) với networkx, L-moments, split đúng tháng, không trùng SHA, XML hỏng) |
| Bảng ánh xạ kết quả với bài báo | ❌ |
| Phân tích lỗi (FP/FN theo tháng, theo họ mã độc `avclass`) | ❌ |
| Báo cáo 20–30 trang, slide, video, demo | ❌ |

---

## 6. Kế hoạch đề xuất (theo thứ tự ưu tiên)

**Đợt 1: tạo kết quả cho 3 hạn chế** (phần quan trọng nhất)
1. Centrality O(n) + test đúng + benchmark thời gian (hạn chế 1).
2. Đo thời gian/mẫu cho pipeline EMBER, lập bảng chi phí (hạn chế 1).
3. Thí nghiệm chia ngẫu nhiên vs chia theo thời gian trên EMBER (hạn chế 2).
4. Đường suy giảm theo tháng + chọn ngưỡng trên validation (hạn chế 2).
5. Biến thể retrain / sliding window (hạn chế 2, phần "cải thiện").
6. SHAP + đối chiếu với PSI (kế hoạch slide 8, mục 4).
7. Chạy 3 seed hoặc bootstrap CI cho tất cả các thí nghiệm trên.

**Đợt 2: củng cố tái lập**

8. Làm lại PowerShell bằng CV + ngưỡng Youden, lưu JSON, lập bảng ánh xạ với bài báo (hạn chế 3, R3).
9. (Tùy chọn) L-moments trên EMBER.
10. Lưu kết quả kiểm tra trùng SHA, tính checksum, viết `requirements.txt`, README, config, log, test.

**Đợt 3: nộp bài**

11. Báo cáo 20–30 trang, slide, demo; dọn thư mục trước khi nộp.

Ước lượng thời gian chạy trên máy hiện tại:
- Mỗi lần train LightGBM khoảng 1,5 phút, mỗi lần đánh giá vài giây. Đợt 1 có khoảng 10–20 lần train.
- SHAP trên khoảng 10.000 mẫu mất vài phút.
- Phần PowerShell và centrality chỉ mất vài giây.
