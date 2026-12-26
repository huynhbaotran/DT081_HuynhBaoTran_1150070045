const { P, H1, H2, H3, bullet, numbered, table, figure, runs, LINE, fmt, pct, int, ms, pms, C } = require("./v2_common");
const { Paragraph, AlignmentType } = require("docx");

const R = (D, run, set) => D.S.runs_mean_std.find(r => r.run === run && r.set === set);
const cellM = (r, c, d = 4, k = 1) => `${fmt(k * r[c + "_mean"], d)} ± ${fmt(k * r[c + "_std"], d)}`;
const pp = (x, d = 1) => fmt(100 * x, d);
const NAME = { lr_l1: "Hồi quy Logistic L1", mlp: "Mạng nơ-ron", forest: "Rừng ngẫu nhiên", temporal_baseline: "LightGBM (R1)" };

function part4(D) {
  const M = D.e8.models, B = D.e8.bootstrap_vs_R1, T = D.time;
  return [
    H1("Huấn luyện và thực nghiệm"),
    H2(1, "Môi trường và khả năng chạy lại"),
    ...table("Môi trường thực nghiệm", ["Thành phần", "Đề tài", "Bài báo gốc"], [
      ["CPU", "Intel Core i5-12450H, 8 nhân", "AMD Ryzen 9 5950X"], ["RAM", "7,7 GB", "128 GB"],
      ["Công cụ", "Python 3.12, LightGBM 4.7, scikit-learn 1.9", "Python, scikit-learn, NetworkX"],
    ], [1.8, 4, 3.3], { size: 22 }),
    P("Phiên bản của mọi thư viện được khóa trong một tệp cấu hình. Mỗi thí nghiệm tự lưu tham số, thông tin máy, nhật ký chạy và dự đoán thô vào thư mục riêng, nên từng con số trong báo cáo đều truy lại được nguồn. Mã nguồn có 31 kiểm thử tự động, kiểm tra cách tính chỉ số, cách chọn ngưỡng, thuật toán độ đo trung tâm và các trường hợp tệp đầu vào bị hỏng. Cả 31 kiểm thử đều đạt."),
    H2(2, "Các thí nghiệm đã thực hiện"),
    ...table("Danh sách thí nghiệm", ["Mã", "Nội dung", "Câu hỏi"], [
      ["TN1", "Kiểm tra dữ liệu: SHA-256, nhãn, trùng lặp, thống kê theo tháng", "Phần 3"],
      ["TN2", "Huấn luyện R1, R2, R3, R4 với 3 seed, đánh giá theo từng tháng, bootstrap", "RQ1, RQ2, RQ3"],
      ["TN3", "So sánh LightGBM với ba loại mô hình đối chứng, mỗi loại 3 seed", "RQ4"],
      ["TN4", "Bỏ lần lượt từng nhóm đặc trưng rồi huấn luyện lại, 7 nhóm, mỗi nhóm 3 seed", "RQ2"],
      ["TN5", "Tính PSI, SHAP và tỷ lệ phát hiện theo từng họ mã độc", "RQ2"],
      ["TN6", "Hiệu chỉnh xác suất và cập nhật ngưỡng theo tháng", "RQ3"],
      ["TN7", "Tăng số cây của LightGBM từ 150 lên 1.000, so lại với mạng nơ-ron, 3 seed", "RQ4"],
      ["TN8", "Đo chi phí mỗi mẫu và tốc độ tính độ đo trung tâm", "RQ4"],
    ], [0.9, 6.6, 1.7], { size: 22, align: [C] }),
    H2(3, "Quy trình huấn luyện và đánh giá"),
    numbered("Đọc dữ liệu theo từng khối từ ổ đĩa để không vượt quá RAM của máy.", "numbers4"),
    numbered("Huấn luyện từng cấu hình với seed 0, 1 và 2.", "numbers4"),
    numbered("Chấm điểm tập validation, chọn ngưỡng có FPR 1%.", "numbers4"),
    numbered("Giữ nguyên mô hình và ngưỡng, chấm điểm tập drift, tập test và từng tháng riêng.", "numbers4"),
    numbered("Tính trung bình, độ lệch chuẩn và khoảng tin cậy. Mọi seed đều được báo cáo, không chọn riêng lần chạy tốt nhất.", "numbers4"),
    P(`Mỗi lần huấn luyện LightGBM trên 303.971 mẫu mất từ 88 đến 102 giây. Một lần huấn luyện mạng nơ-ron mất trung bình ${fmt(T.mlp / 60, 1)} phút và Hồi quy Logistic mất ${fmt(T.lr_l1 / 60, 1)} phút khi chạy cùng lúc với thí nghiệm khác trên máy.`),
    H2(4, "So sánh với các loại mô hình đã khảo sát"),
    P("Các bài báo ở Bảng 1.1 dùng dữ liệu khác nhau nên không thể so trực tiếp con số của họ với đề tài. Thay vào đó, đề tài chạy lại các loại mô hình tương ứng trên cùng tập train tháng 01-06, cùng đặc trưng và cùng cách đánh giá. Kết quả ở Bảng 4.3."),
    ...table("So sánh bốn loại mô hình trên cùng dữ liệu (trung bình ± độ lệch chuẩn, 3 seed)", ["Tập", "Mô hình", "ROC-AUC", "TPR tại FPR 1% (%)", "TPR tại FPR 0,1% (%)", "F1 tại ngưỡng 0,5"],
      [["validation", "Validation"], ["drift", "Drift"], ["test", "Test"]].flatMap(([s, n]) => Object.keys(NAME).map((m, i) => [i ? "" : n, NAME[m],
        ms(M[m][s].roc_auc), pms(M[m][s]["tpr_at_fpr_0.01"]), pms(M[m][s]["tpr_at_fpr_0.001"]), ms(M[m][s].f1_05)])),
      [1.3, 2.2, 1.9, 1.7, 1.7, 1.9], { size: 20, align: [undefined, undefined, C, C, C, C], highlightRows: [3, 7, 11] }),
    ...figure(D.FIG("fig_models.png"), "TPR tại FPR 1% của bốn loại mô hình", 15.5),
    ...D.text.models(M, B, { P, bullet, pp, fmt }),
    ...D.text.capacity(D, { P, H3, bullet, table, figure, C, pp, fmt }),
    H2(5, "Đối chiếu với kết quả đã công bố"),
    P("Bảng 4.5 đặt kết quả của đề tài cạnh các con số đã công bố. Bảng này chỉ để tham khảo vì dữ liệu và cách đánh giá khác nhau."),
    ...table("Kết quả đã công bố và kết quả của đề tài", ["Nghiên cứu", "Dữ liệu", "Cách chia", "Kết quả"], [
      ["Rose và cs. (2025)", "7.014 script PowerShell", "Ngẫu nhiên", "AUC 0,84"],
      ["Saxe và Berlin (2015)", "Hơn 400.000 tệp PE", "Kiểm định chéo", "TPR 95% tại FPR 0,1%"],
      ["Saxe và Berlin (2015)", "Hơn 400.000 tệp PE", "Theo thời gian", "TPR 67,7% tại FPR 0,1%"],
      ["Đề tài, R2", "EMBER 2018", "Ngẫu nhiên", `AUC ${fmt(R(D, "random_split", "random_holdout").roc_auc_mean)}, TPR ${pct(R(D, "random_split", "random_holdout")["tpr_at_fpr_0.001_mean"])} tại FPR 0,1%`],
      ["Đề tài, R1 trên test", "EMBER 2018", "Theo thời gian", `AUC ${fmt(R(D, "temporal_baseline", "test").roc_auc_mean)}, TPR ${pct(R(D, "temporal_baseline", "test")["tpr_at_fpr_0.001_mean"])} tại FPR 0,1%`],
    ], [2.3, 2.5, 1.8, 3.3], { size: 22 }),
    P("Điểm chung giữa Saxe và Berlin (2015) và đề tài là TPR giảm mạnh khi chuyển từ cách chia không xét thời gian sang cách chia theo thời gian. Hai nghiên cứu dùng dữ liệu và mô hình khác nhau nhưng cùng cho một xu hướng."),
  ];
}

function part5(D) {
  const r = (a, b) => R(D, a, b), v = r("temporal_baseline", "validation"), d = r("temporal_baseline", "drift"), t = r("temporal_baseline", "test");
  const h = r("random_split", "random_holdout"), rt = r("random_split", "test");
  const c1 = "tpr_at_fpr_0.01", c0 = "tpr_at_fpr_0.001";
  const bt = D.S.bootstrap, ci = (x, k, dd) => `${fmt(k * x.point, dd)} (${fmt(k * x.ci_low, dd)} đến ${fmt(k * x.ci_high, dd)})`;
  const e6 = D.S.e6_shap_errors_cost, sh = e6.shap, er = e6.errors, U = D.e8.threshold_update, K = D.e8.calibration.metrics;
  const fam = (s, f) => er[s].top_families.find(x => x.avclass === f);
  const e1 = D.S.e1_centrality_speed;
  const famRow = f => { const a = fam("test", f); return [f, int(a.n_train), int(a.n), pct(a.recall)]; };
  const u = (k, m, c) => pp(U[k][m][c].mean, 2);
  return [
    H1("Kết quả và thảo luận"),
    H2(1, "Mức suy giảm theo thời gian (RQ2)"),
    ...table("Kết quả của mô hình cơ sở R1 (trung bình ± độ lệch chuẩn, 3 seed)", ["Tập", "ROC-AUC", "PR-AUC", "TPR tại FPR 1% (%)", "TPR tại FPR 0,1% (%)"],
      [["Validation 07-08", v], ["Drift 09-10", d], ["Test 11-12", t]].map(([n, x]) => [n, cellM(x, "roc_auc"), cellM(x, "pr_auc"), cellM(x, c1, 1, 100), cellM(x, c0, 1, 100)]),
      [2, 2, 2, 1.9, 1.9], { size: 21, align: [undefined, C, C, C, C] }),
    P(`Từ validation sang test, ROC-AUC chỉ giảm từ ${fmt(v.roc_auc_mean, 4)} xuống ${fmt(t.roc_auc_mean, 4)}. Nếu chỉ nhìn AUC thì mô hình gần như không đổi. Tuy nhiên TPR tại FPR 1% giảm từ ${pct(v[c1 + "_mean"])} xuống ${pct(t[c1 + "_mean"])}, tức mất ${pp(v[c1 + "_mean"] - t[c1 + "_mean"])} điểm phần trăm. Khoảng tin cậy 95% của TPR trên test với seed 0 là ${pct(bt.test.temporal_baseline["tpr_at_fpr_0.01"].ci_low)} đến ${pct(bt.test.temporal_baseline["tpr_at_fpr_0.01"].ci_high)}, thấp hơn hẳn giá trị trên validation. Như vậy AUC che khuất phần giảm ở vùng ít báo nhầm, là vùng quan trọng khi dùng thật.`),
    ...figure(D.FIG("fig_degradation.png"), "Kết quả của R1 theo từng tháng sau huấn luyện (vạch dọc là độ lệch chuẩn qua 3 seed)", 16),
    P(`Hình 5.1a cho thấy TPR tại FPR 1% giảm ngay từ tháng thứ hai: tháng 07 đạt ${pct(r("temporal_baseline", "month_2018-07")[c1 + "_mean"])}, tháng 08 còn ${pct(r("temporal_baseline", "month_2018-08")[c1 + "_mean"])}, đến tháng 12 còn ${pct(r("temporal_baseline", "month_2018-12")[c1 + "_mean"])}. Mức giảm không đều. Tháng 10 thấp hơn tháng 11 có thể do các họ khó phát hiện tăng lên trong giai đoạn 09-10, được phân tích ở mục 5.4.`),
    P(`TPR tại FPR 0,1% cần đọc thận trọng. Trên tập test, ba seed cho kết quả từ ${pct(D.tpr01.min)} đến ${pct(D.tpr01.max)}. Ở mức này chỉ có 100 tệp lành tính được phép báo nhầm, nên vài chục tệp có điểm rất cao là đủ làm kết quả thay đổi. Vì vậy đề tài dùng TPR tại FPR 1% làm chỉ số chính.`),
    H3("1.1", "Ngưỡng cảnh báo bị lệch"),
    P(`Khi giữ nguyên ngưỡng đã chọn trên validation, FPR thực tế tăng từ 1,00% lên ${pct(d["fpr_at_val_thr_0.01_mean"], 2)} ở tập drift và ${pct(t["fpr_at_val_thr_0.01_mean"], 2)} ở tập test (Hình 5.1b). Số tệp lành tính bị báo nhầm tăng hơn gấp đôi dù mô hình không thay đổi. Với 10.000 tệp lành tính mỗi ngày, số cảnh báo sai tăng từ khoảng 100 lên khoảng 223. Cách đánh giá một lần của bài báo gốc không phát hiện được điều này.`),
    H2(2, "Chia ngẫu nhiên so với chia theo thời gian (RQ1)"),
    ...table("Kết quả lúc đánh giá và kết quả thực tế ở tháng 11-12", ["Cách chia", "Chỉ số", "Lúc đánh giá", "Thực tế", "Mức giảm"], [
      ["Ngẫu nhiên (R2)", "ROC-AUC", fmt(h.roc_auc_mean, 4), fmt(rt.roc_auc_mean, 4), fmt(h.roc_auc_mean - rt.roc_auc_mean, 4)],
      ["", "TPR tại FPR 1%", pct(h[c1 + "_mean"]), pct(rt[c1 + "_mean"]), pp(h[c1 + "_mean"] - rt[c1 + "_mean"]) + " điểm"],
      ["", "TPR tại FPR 0,1%", pct(h[c0 + "_mean"]), pct(rt[c0 + "_mean"]), fmt(+(100 * h[c0 + "_mean"]).toFixed(1) - +(100 * rt[c0 + "_mean"]).toFixed(1), 1) + " điểm"],
      ["Theo thời gian (R1)", "ROC-AUC", fmt(v.roc_auc_mean, 4), fmt(t.roc_auc_mean, 4), fmt(v.roc_auc_mean - t.roc_auc_mean, 4)],
      ["", "TPR tại FPR 1%", pct(v[c1 + "_mean"]), pct(t[c1 + "_mean"]), pp(v[c1 + "_mean"] - t[c1 + "_mean"]) + " điểm"],
      ["", "TPR tại FPR 0,1%", pct(v[c0 + "_mean"]), pct(t[c0 + "_mean"]), pp(v[c0 + "_mean"] - t[c0 + "_mean"]) + " điểm"],
    ], [2.3, 2.1, 1.6, 1.6, 1.7], { size: 22, align: [undefined, undefined, C, C, C] }),
    ...figure(D.FIG("fig_random.png"), "TPR tại FPR 1% lúc đánh giá và trên dữ liệu tương lai", 13),
    P(`Chia ngẫu nhiên cho TPR ${pct(h[c1 + "_mean"])} lúc đánh giá. Khi chính mô hình này gặp dữ liệu tháng 11-12, TPR còn ${pct(rt[c1 + "_mean"])}, thấp hơn ${pp(h[c1 + "_mean"] - rt[c1 + "_mean"])} điểm. Lý do là tập đánh giá ngẫu nhiên có cùng giai đoạn và cùng các đợt phát tán với tập huấn luyện.`),
    P(`Cần đọc đúng hai mức giảm trong Bảng 5.2. R2 đã được học dữ liệu đến tháng 10 nên chỉ cách tập test một đến hai tháng. R1 dừng ở tháng 06 nên cách bốn đến sáu tháng và giảm nhiều hơn. Do đó mức giảm lớn của R1 không có nghĩa là chia theo thời gian ước lượng kém hơn. Ý nghĩa của nó là một mô hình không được cập nhật trong gần nửa năm chỉ còn TPR ${pct(t[c1 + "_mean"])}, trong khi con số từ cách chia ngẫu nhiên là ${pct(h[c1 + "_mean"])}, chênh khoảng 20 điểm. Chỉ khi chia theo tháng mới thấy được tốc độ giảm này. Giả thuyết H1 được ủng hộ.`),
    H2(3, "Nguyên nhân từ đặc trưng (RQ2)"),
    H3("3.1", "Mức thay đổi và tầm quan trọng của đặc trưng"),
    P(`PSI được tính cho cả 2.381 đặc trưng trên 30.000 mẫu train và 30.000 mẫu drift. Có 413 đặc trưng có PSI từ 0,1 trở lên, trong đó 12 đặc trưng từ 0,2 trở lên. Trung vị chỉ là 0,003. Như vậy đa số đặc trưng ổn định, thay đổi tập trung ở một phần nhỏ. SHAP được tính trên 5.000 mẫu mỗi tập và cho thấy mô hình thực sự dùng ${sh.n_features_used_by_model} đặc trưng.`),
    ...figure(D.FIG("fig_shap.png"), "Tầm quan trọng theo nhóm và quan hệ giữa PSI với SHAP của từng đặc trưng", 16),
    ...table("Mức thay đổi và tầm quan trọng theo nhóm đặc trưng", ["Nhóm", "Số đặc trưng", "SHAP trên train", "SHAP trên drift", "Số đặc trưng PSI ≥ 0,1", "PSI trung bình"],
      sh.groups.map(g => [g.group, int(g.n_features), fmt(g.mean_abs_shap_train), fmt(g.mean_abs_shap_drift), String(g.n_psi_ge_0_1), fmt(g.mean_psi)]),
      [2, 1.4, 1.5, 1.5, 1.7, 1.4], { size: 21, align: [undefined, C, C, C, C, C] }),
    P(`Các nhóm mô tả nội dung tệp như histogram, strings và byteentropy thay đổi nhiều nhất. Nhóm header được mô hình dựa vào nhiều nhất nhưng ít đặc trưng thay đổi. Hệ số tương quan hạng Spearman giữa PSI và SHAP là ${fmt(sh.spearman_psi_vs_importance.rho, 2)}, tức là quan hệ yếu. Trong 100 đặc trưng thay đổi nhiều nhất chỉ có ${sh.overlap_top100_psi_top100_shap} đặc trưng cũng thuộc nhóm 100 đặc trưng quan trọng nhất. Nếu chỉ cảnh báo theo PSI thì phần lớn cảnh báo sẽ rơi vào đặc trưng ít ảnh hưởng đến kết quả.`),
    ...table("Các đặc trưng vừa thay đổi vừa quan trọng, cần theo dõi trước", ["Đặc trưng", "Nhóm", "PSI", "SHAP trên train", "SHAP trên drift"],
      sh.drivers_high_psi_and_important.slice(0, 6).map(g => [g.feature, g.group, fmt(g.psi), fmt(g.mean_abs_shap_train), fmt(g.mean_abs_shap_drift)]),
      [2.4, 2.2, 1.3, 1.6, 1.6], { size: 22, align: [undefined, undefined, C, C, C] }),
    P("Đặc trưng header[0] có PSI cao nhất, 0,822. Đây là thời điểm biên dịch ghi trong tệp, nên thay đổi theo tháng là điều tự nhiên. Vì mô hình có dựa vào đặc trưng này, một phần quyết định của mô hình gắn với thời gian và dễ lỗi thời."),
    H3("3.2", "Ảnh hưởng khi bỏ từng nhóm đặc trưng"),
    ...D.text.ablation(D, { P, table, C, ms, pms, pp, fmt }),
    H2(4, "Nguyên nhân từ họ mã độc (RQ2)"),
    P(`Đề tài dùng tên họ có sẵn trong EMBER để xem mô hình bỏ sót loại nào. Một họ được coi là đã gặp nếu có ít nhất 10 mẫu trong tập train. Trên tập test, R1 với seed 0 phát hiện ${pct(er.test.recall_seen_families)} mẫu của các họ đã gặp nhưng chỉ ${pct(er.test.recall_new_families)} mẫu của các họ mới. Tuy vậy họ mới chỉ chiếm ${pct(er.test.share_malware_from_new_families)} số mã độc, nên không phải là nguồn lỗi chính.`),
    ...figure(D.FIG("fig_family.png"), "Tỷ lệ phát hiện của 12 họ mã độc nhiều mẫu nhất (màu cam: dưới 60%)", 16),
    ...table("Một số họ mã độc trên tập test", ["Họ", "Số mẫu train", "Số mẫu test", "Tỷ lệ phát hiện"], ["ramnit", "sality", "zbot", "xtrat"].map(famRow), [2, 2, 2, 2], { size: 22, align: [undefined, C, C, C] }),
    P("Phần lớn lỗi đến từ những họ có ít mẫu lúc huấn luyện rồi tăng mạnh về cuối năm. Ramnit và sality là mã độc lây nhiễm tệp, chúng chèn mã vào chương trình bình thường nên phần lớn đặc trưng của tệp vẫn giống tệp lành tính. Xtrat cũng có rất ít mẫu train nhưng gần như được phát hiện hết. Vì vậy số mẫu ít không phải lý do duy nhất, cách hoạt động của họ mã độc cũng quyết định độ khó."),
    P(`Trong các mẫu bị bỏ sót trên tập test, một nửa có điểm trên ${fmt(er.test.fn_score_quantiles[1], 2)}, trong khi ngưỡng là ${fmt(er["threshold_val_fpr_0.01"], 2)}. Nhiều mẫu nằm không xa ngưỡng, cho thấy cách chọn ngưỡng ảnh hưởng lớn đến kết quả.`),
    H2(5, "Ứng phó với suy giảm (RQ3)"),
    H3("5.1", "Học lại bằng dữ liệu mới hơn"),
    ...table("Kết quả của các cách học lại (trung bình ± độ lệch chuẩn, 3 seed)", ["Tập", "Cấu hình", "ROC-AUC", "TPR tại FPR 1% (%)", "TPR tại FPR 0,1% (%)"],
      [["drift", "Drift"], ["test", "Test"]].flatMap(([s, n]) => [["temporal_baseline", "R1: 01-06"], ["cumulative_01_08", "R3: 01-08"], ["sliding_03_08", "R4: 03-08"]]
        .map(([m, l], i) => [i ? "" : n, l, cellM(r(m, s), "roc_auc"), cellM(r(m, s), c1, 1, 100), cellM(r(m, s), c0, 1, 100)])),
      [1.2, 2, 2.2, 2.1, 2.1], { size: 21, align: [undefined, undefined, C, C, C] }),
    ...table("Mức thay đổi so với R1 và khoảng tin cậy 95% (seed 0, 1.000 lần bootstrap)", ["Tập", "So sánh", "Thay đổi ROC-AUC", "Thay đổi TPR tại FPR 1% (điểm)"],
      [["drift", "Drift"], ["test", "Test"]].flatMap(([s, n]) => [["cumulative_01_08", "R3 so với R1"], ["sliding_03_08", "R4 so với R1"]]
        .map(([m, l], i) => { const b = bt[s][m + "_minus_baseline"]; return [i ? "" : n, l, ci(b.delta_roc_auc, 1, 4), ci(b["delta_tpr_at_fpr_0.01"], 100, 1)]; })),
      [1.2, 2, 3.2, 3.2], { size: 22, align: [undefined, undefined, C, C] }),
    P(`Cả hai cách học lại đều tăng TPR so với R1 và mọi khoảng tin cậy đều nằm trên 0. Trên tập test, TPR tại FPR 1% trung bình tăng từ ${pct(t[c1 + "_mean"])} lên ${pct(r("cumulative_01_08", "test")[c1 + "_mean"])} với R3 và ${pct(r("sliding_03_08", "test")[c1 + "_mean"])} với R4. R4 có ít mẫu hơn R1 nhưng vẫn tốt hơn, nên phần cải thiện đến từ dữ liệu mới chứ không phải từ số lượng mẫu.`),
    P(`Hai cách khác nhau ở độ ổn định. TPR tại FPR 0,1% trên test của R3 có độ lệch chuẩn ${pp(r("cumulative_01_08", "test")[c0 + "_std"])} điểm, của R4 là ${pp(r("sliding_03_08", "test")[c0 + "_std"])} điểm. Nếu có đủ chỗ lưu trữ thì nên học cộng dồn. Tuy nhiên cả hai cách vẫn thấp hơn mức ${pct(v[c1 + "_mean"])} ban đầu, nên học lại một lần chỉ bù được một phần.`),
    H3("5.2", "Cập nhật ngưỡng theo tháng"),
    P("Cách này không học lại mô hình. Mỗi tháng, ngưỡng có FPR 1% được tính lại từ mẫu lành tính của tháng trước."),
    ...figure(D.FIG("fig_threshold.png"), "FPR thực tế của R1 khi giữ nguyên ngưỡng và khi cập nhật ngưỡng", 13.5),
    ...table("Kết quả trung bình tháng 10-12 của ba cách vận hành (3 seed)", ["Cách vận hành", "FPR thực tế (%)", "TPR thực tế (%)"], [
      ["R1, ngưỡng cố định", "R1 co_dinh"], ["R1, ngưỡng cập nhật theo tháng", "R1 thang_truoc"], ["R3, ngưỡng cập nhật theo tháng", "R3 thang_truoc"],
    ].map(([n, k]) => [n, pms(U[k].mean_10_12.fpr, 2), pms(U[k].mean_10_12.tpr, 1)]), [4, 2.4, 2.4], { size: 22, align: [undefined, C, C] }),
    P(`Cập nhật ngưỡng đưa FPR trung bình từ ${u("R1 co_dinh", "mean_10_12", "fpr")}% về ${u("R1 thang_truoc", "mean_10_12", "fpr")}%, gần mức đặt ra. Đổi lại TPR giảm từ ${pp(U["R1 co_dinh"].mean_10_12.tpr.mean)}% xuống ${pp(U["R1 thang_truoc"].mean_10_12.tpr.mean)}%, vì ngưỡng mới cao hơn. Nói cách khác, TPR cao của ngưỡng cố định có được một phần nhờ báo nhầm nhiều hơn. Khi kết hợp học lại (R3) với cập nhật ngưỡng, FPR là ${u("R3 thang_truoc", "mean_10_12", "fpr")}% và TPR là ${pp(U["R3 thang_truoc"].mean_10_12.tpr.mean)}%. Đây là cách cân bằng nhất trong ba cách đã thử.`),
    P(`Cách cập nhật ngưỡng có độ trễ một tháng. Ở tháng 10, khi dữ liệu thay đổi mạnh, FPR vẫn là ${u("R1 thang_truoc", "2018-10", "fpr")}%. Cách này cũng cần có một số tệp đã xác nhận là lành tính của tháng trước.`),
    H3("5.3", "Hiệu chỉnh xác suất"),
    ...table("Chất lượng xác suất của R1 trước và sau hiệu chỉnh (3 seed)", ["Cách hiệu chỉnh", "Brier trên drift", "Brier trên test", "ECE trên drift", "ECE trên test"],
      [["Không hiệu chỉnh", "raw"], ["Platt", "platt"], ["Isotonic", "isotonic"]].map(([n, k]) => [n, ...["brier", "ece"].flatMap(c => ["drift", "test"].map(s => fmt(K[k][s][c].mean, 4)))]),
      [2.4, 1.7, 1.7, 1.7, 1.7], { size: 22, align: [undefined, C, C, C, C] }),
    P(`Hiệu chỉnh trên validation làm ECE trên test giảm từ ${fmt(K.raw.test.ece.mean)} xuống ${fmt(K.platt.test.ece.mean)} với Platt và ${fmt(K.isotonic.test.ece.mean)} với isotonic. Điểm Brier cải thiện ít hơn. Hiệu chỉnh giúp điểm số gần với xác suất thật hơn nhưng không làm mô hình phân biệt tốt hơn, vì thứ tự xếp hạng giữa các mẫu gần như giữ nguyên.`),
    H2(6, "Chi phí tính toán (RQ4)"),
    ...table("Thời gian xử lý mỗi mẫu", ["Bước", "Đề tài (tệp PE)", "Bài báo gốc (PowerShell)"], [
      ["Đọc đặc trưng thô", "0,11 mili giây", "Không áp dụng"], ["Tạo vector hoặc tạo AST và đồ thị", "0,76 mili giây", "6,30 đến 7,68 giây"],
      ["Tính độ đo trung tâm và L-moments", "Không cần", "7,99 đến 32,57 giây"], ["Dự đoán theo lô 20.000 mẫu", "0,007 mili giây", "Không nêu"],
      ["Tổng trung bình", "khoảng 0,87 mili giây", "14,29 đến 40,26 giây"],
    ], [3.6, 2.7, 3], { size: 22, align: [undefined, C, C] }),
    P("Với bài báo gốc, số đầu là trung bình của script lành tính, số sau là của script độc hại. Hai cột không cùng phạm vi: thời gian của đề tài bắt đầu từ đặc trưng thô mà EMBER cung cấp, chưa gồm bước đọc tệp PE để lấy đặc trưng. Vì vậy số liệu chỉ cho biết phần học máy của đề tài không phải là điểm nghẽn, chưa thể kết luận cả hệ thống nhanh hơn bao nhiêu lần. Tệp mô hình có dung lượng khoảng 606 KB."),
    H3("6.1", "Rút ngắn bước chậm nhất của bài báo gốc"),
    P("Đề tài cũng xử lý trực tiếp điểm nghẽn của phương pháp gốc. AST là một cây nên giữa hai nút chỉ có đúng một đường đi. Nhờ tính chất này, ba độ đo trung tâm có thể tính bằng cách đếm số nút của từng nhánh trong hai lượt duyệt cây, thay vì tìm đường đi ngắn nhất từ mọi nút như thư viện NetworkX. Thời gian tính khi đó tăng tỷ lệ thuận với số nút."),
    ...figure(D.FIG("fig_speed.png"), "Thời gian tính ba độ đo trung tâm theo số nút của cây (hai trục theo thang logarit)", 13),
    P(`Trên cây giả lập 10.000 nút, NetworkX mất 278,7 giây còn thuật toán của đề tài mất khoảng 0,005 giây. Ở mọi kích thước cây mà NetworkX chạy xong, kết quả của hai cách trùng nhau, sai số dưới một phần tỷ. Cách tính này có thể thay vào phương pháp của Rose và cộng sự (2025) mà không làm đổi giá trị đặc trưng.`),
    H2(7, "Tổng hợp và đối chiếu với bài báo gốc"),
    ...table("Kết luận về bốn giả thuyết", ["Giả thuyết", "Bằng chứng", "Kết luận"], [
      ["H1. Chia ngẫu nhiên cho kết quả cao hơn thực tế", `TPR ${pct(h[c1 + "_mean"])} lúc đánh giá, ${pct(rt[c1 + "_mean"])} trên tháng 11-12`, "Ủng hộ"],
      ["H2. TPR giảm theo tháng, ngưỡng bị lệch", `TPR từ ${pct(v[c1 + "_mean"])} xuống ${pct(t[c1 + "_mean"])}, FPR từ 1% lên ${pct(t["fpr_at_val_thr_0.01_mean"], 2)}`, "Ủng hộ"],
      ["H3. Học lại và cập nhật ngưỡng có ích", `TPR tăng 5,9 đến 7,4 điểm trên test với seed 0, FPR trung bình tháng 10-12 về ${u("R1 thang_truoc", "mean_10_12", "fpr")}%`, "Ủng hộ, nhưng chưa trở lại mức ban đầu"],
      ["H4. LightGBM hợp lý về chất lượng và chi phí", D.text.h4(D, { pp }), D.text.h4verdict()],
    ], [3, 4.3, 2], { size: 21 }),
    ...table("Đối chiếu đề tài với bài báo gốc", ["Khía cạnh", "Rose và cs. (2025)", "Đề tài"], [
      ["Dữ liệu", "7.014 script PowerShell, cung cấp khi có yêu cầu", "750.000 tệp PE, công khai, có mã kiểm tra"],
      ["Đặc trưng", "13 đặc trưng từ AST", "2.381 đặc trưng tĩnh"], ["Mô hình", "Hồi quy Logistic L1", "LightGBM, có chạy lại Hồi quy Logistic L1 để đối chứng"],
      ["Cách chia", "Ngẫu nhiên, 20% để kiểm thử", "Theo tháng, có đối chứng với chia ngẫu nhiên"], ["Ngưỡng", "Chỉ số Youden, một lần", "Chọn trên validation, theo dõi và cập nhật theo tháng"],
      ["Độ tin cậy", "Một lần chia dữ liệu", "3 seed, bootstrap 1.000 lần"], ["Giải thích", "Hệ số của mô hình", "PSI, SHAP, lỗi theo họ mã độc, bỏ từng nhóm đặc trưng"],
    ], [1.6, 3.5, 4.2], { size: 21 }),
    P("Do khác dữ liệu, đề tài không kết luận mô hình của mình tốt hơn mô hình của bài báo gốc. Phần phát triển so với bài báo gốc nằm ở cách đánh giá và theo dõi mô hình:"),
    bullet("Đo được mức chênh giữa kết quả của cách chia ngẫu nhiên và kết quả trên dữ liệu tương lai."),
    bullet("Chỉ ra ngưỡng cố định làm số cảnh báo sai tăng hơn gấp đôi và thử một cách cập nhật ngưỡng không cần học lại."),
    bullet("Kết hợp PSI, SHAP và phân tích theo họ để tìm nguyên nhân suy giảm."),
    bullet("Đề xuất cách tính độ đo trung tâm trên cây cho cùng kết quả với thời gian ngắn hơn nhiều."),
  ];
}

function part6(D) {
  const v = R(D, "temporal_baseline", "validation"), t = R(D, "temporal_baseline", "test"), U = D.e8.threshold_update, c1 = "tpr_at_fpr_0.01_mean";
  return [
    H1("Giới hạn nghiên cứu và kết luận"),
    H2(1, "Giới hạn nghiên cứu"),
    bullet("**Khác loại dữ liệu với bài báo gốc.** Kết quả trên tệp PE không thay thế được việc kiểm tra lại trên PowerShell. Cách tính độ đo trung tâm nhanh hơn mới được đo thời gian trên cây giả lập, chưa được đánh giá trong bài toán phân loại script."),
    bullet("**Thời gian ngắn.** Dữ liệu có nhãn chỉ gồm 12 tháng của năm 2018. Mã độc hiện nay có thể thay đổi theo cách khác."),
    bullet("**Chưa đo toàn bộ chi phí.** Để bảo đảm an toàn, đề tài không xử lý tệp PE gốc nên chưa đo thời gian trích xuất đặc trưng thô."),
    bullet("**Chưa tinh chỉnh tham số.** Mục 4.4.1 cho thấy riêng số cây đã làm đổi thứ hạng giữa LightGBM và mạng nơ-ron. Mạng nơ-ron cũng đã rút gọn so với bài báo của Saxe và Berlin (2015) và có thể tốt hơn nếu được tinh chỉnh."),
    bullet("**Các phân tích ở Phần 5 dùng LightGBM 150 cây.** Mô hình 1.000 cây suy giảm ít hơn nên các mức giảm trong Phần 5 chỉ đúng cho cấu hình 150 cây. Phần học lại và cập nhật ngưỡng chưa được chạy lại với 1.000 cây."),
    bullet("**Cập nhật ngưỡng giả định có nhãn đúng hạn.** Trong thực tế, xác nhận một tệp là lành tính có thể mất nhiều thời gian."),
    bullet("**Nhãn họ mã độc có thể sai hoặc thiếu**, vì được sinh tự động từ kết quả của các phần mềm chống mã độc."),
    bullet("**Chưa xét tấn công đánh lừa mô hình**, tức là trường hợp kẻ tấn công cố ý sửa tệp để qua mặt bộ phân loại."),
    H2(2, "Kết luận"),
    P("Đề tài đã hoàn thành khung thực nghiệm phát hiện mã độc theo thời gian trên 750.000 mẫu EMBER 2018, từ kiểm tra dữ liệu, huấn luyện, đánh giá theo tháng đến giải thích và cập nhật mô hình. Các kết quả chính gồm:"),
    numbered(`Mô hình không được cập nhật giảm hiệu quả nhanh. TPR tại FPR 1% giảm từ ${pct(v[c1])} xuống ${pct(t[c1])} sau 4 đến 6 tháng, trong khi AUC chỉ giảm nhẹ.`, "numbers5"),
    numbered(`Chia ngẫu nhiên cho kết quả lạc quan hơn thực tế. Ngưỡng cố định làm FPR tăng từ 1% lên ${pct(t["fpr_at_val_thr_0.01_mean"], 2)}.`, "numbers5"),
    numbered("Nguồn lỗi chính là các họ có ít mẫu lúc huấn luyện rồi tăng mạnh sau đó, đặc biệt là loại lây nhiễm tệp. Mức thay đổi của đặc trưng và tầm quan trọng của đặc trưng chỉ liên quan yếu với nhau, nên cần theo dõi cả hai.", "numbers5"),
    numbered(`Học lại kết hợp cập nhật ngưỡng hằng tháng là cách cân bằng nhất đã thử, với FPR ${pp(U["R3 thang_truoc"].mean_10_12.fpr.mean, 2)}% và TPR ${pp(U["R3 thang_truoc"].mean_10_12.tpr.mean)}% trong tháng 10-12.`, "numbers5"),
    numbered(D.text.conclusion(D, { pp }), "numbers5"),
    H2(3, "Hướng nghiên cứu tiếp theo"),
    bullet("Dùng LightGBM 1.000 cây làm mô hình chính và chạy lại phần học lại, cập nhật ngưỡng."),
    bullet("Kiểm tra lại trên bộ dữ liệu có thời gian khác, ví dụ BODMAS của Yang và cộng sự (2021)."),
    bullet("Học lại hằng tháng thay vì một lần và so sánh với cách từ chối dự đoán của Barbero và cộng sự (2022)."),
    bullet("Thu thập đủ script PowerShell có mốc thời gian để áp dụng cách đánh giá này cho phương pháp AST và L-moments."),
  ];
}

const REFS = [
  ["Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Wressnegger, C., Cavallaro, L., & Rieck, K. (2024). Pitfalls in machine learning for computer security. *Communications of the ACM, 67*(11), 104-112.", "10.1145/3643456"],
  ["Barbero, F., Pendlebury, F., Pierazzi, F., & Cavallaro, L. (2022). Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift. *2022 IEEE Symposium on Security and Privacy*, 805-823.", "10.1109/SP46214.2022.9833659"],
  ["Galen, C., & Steele, R. (2020). Evaluating performance maintenance and deterioration over time of machine learning-based malware detection models on the EMBER PE dataset. *2020 Seventh International Conference on Social Networks Analysis, Management and Security (SNAMS)*, 1-7.", "10.1109/SNAMS52053.2020.9336538"],
  ["Galen, C., & Steele, R. (2021). Empirical measurement of performance maintenance of gradient boosted decision tree models for malware detection. *2021 International Conference on Artificial Intelligence in Information and Communication (ICAIIC)*, 193-198.", "10.1109/ICAIIC51459.2021.9415220"],
  ["Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys, 46*(4), 1-37.", "10.1145/2523813"],
  ["Hendler, D., Kels, S., & Rubin, A. (2020). AMSI-based detection of malicious PowerShell code using contextual embeddings. *Proceedings of the 15th ACM Asia Conference on Computer and Communications Security*, 679-693.", "10.1145/3320269.3384742"],
  ["Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56-67.", "10.1038/s42256-019-0138-9"],
  ["Rose, A. J., Schubert Kabban, C. M., Graham, S. R., Henry, W. C., & Rondeau, C. M. (2025). Malware classification through Abstract Syntax Trees and L-moments. *Computers & Security, 148*, 104082.", "10.1016/j.cose.2024.104082"],
  ["Saxe, J., & Berlin, K. (2015). Deep neural network based malware detection using two dimensional binary program features. *2015 10th International Conference on Malicious and Unwanted Software (MALWARE)*, 11-20.", "10.1109/MALWARE.2015.7413680"],
  ["Tsai, M.-H., Lin, C.-C., He, Z.-G., Yang, W.-C., & Lei, C.-L. (2023). PowerDP: De-obfuscating and profiling malicious PowerShell commands with multi-label classifiers. *IEEE Access, 11*, 256-270.", "10.1109/ACCESS.2022.3232505"],
  ["Yang, L., Ciptadi, A., Laziuk, I., Ahmadzadeh, A., & Wang, G. (2021). BODMAS: An open dataset for learning based temporal analysis of PE malware. *2021 IEEE Security and Privacy Workshops (SPW)*, 78-84.", "10.1109/SPW53761.2021.00020"],
];
function part7() {
  return [H1("Tài liệu tham khảo"),
    ...REFS.map(([t, d], i) => new Paragraph({ children: runs(`[${i + 1}] ${t} [https://doi.org/${d}](https://doi.org/${d})`),
      alignment: AlignmentType.LEFT, spacing: { after: 110, line: LINE }, indent: { left: 567, hanging: 567 } })),
    P("**Nguồn dữ liệu:** Elastic, EMBER 2018, [https://github.com/elastic/ember](https://github.com/elastic/ember), tải ngày 08/10/2026.")];
}
module.exports = { part4, part5, part6, part7 };
