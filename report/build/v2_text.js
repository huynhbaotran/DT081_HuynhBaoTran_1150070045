// Nhan xet viet sau khi co ket qua TN so sanh mo hinh va ablation
const T1 = "tpr_at_fpr_0.01", T0 = "tpr_at_fpr_0.001";
module.exports = {
  models(M, B, { P, bullet, pp, fmt }) {
    const g = (m, s, k) => pp(M[m][s][k].mean), L = "temporal_baseline";
    const ci = m => { const d = B[m + "|test"].delta_tpr_at_fpr; return `${pp(d.ci_low)} đến ${pp(d.ci_high)}`; };
    return [
      P("Có ba nhận xét từ Bảng 4.3 và Hình 4.1."),
      bullet(`**LightGBM tốt hơn hai mô hình đơn giản hơn.** Trên tập test, TPR tại FPR 1% của LightGBM là ${g(L, "test", T1)}%, của rừng ngẫu nhiên là ${g("forest", "test", T1)}% và của Hồi quy Logistic L1 là ${g("lr_l1", "test", T1)}%.`),
      bullet(`**Mạng nơ-ron tốt hơn LightGBM ở FPR 1%.** Mạng nơ-ron đạt ${g("mlp", "test", T1)}% trên tập test. Mức chênh với LightGBM ở seed 0 có khoảng tin cậy 95% từ ${ci("mlp")} điểm. Ở FPR 0,1% thì ngược lại, mạng nơ-ron đạt ${g("mlp", "test", T0)}% còn LightGBM đạt ${g(L, "test", T0)}%, nhưng kết quả của LightGBM ở mức này dao động lớn giữa các seed nên chưa đủ để kết luận.`),
      bullet(`**Cả bốn mô hình đều giảm theo thời gian.** Từ validation sang test, TPR tại FPR 1% giảm ${pp(M.lr_l1.validation[T1].mean - M.lr_l1.test[T1].mean)} điểm với Hồi quy Logistic, ${pp(M.forest.validation[T1].mean - M.forest.test[T1].mean)} điểm với rừng ngẫu nhiên, ${pp(M[L].validation[T1].mean - M[L].test[T1].mean)} điểm với LightGBM và ${pp(M.mlp.validation[T1].mean - M.mlp.test[T1].mean)} điểm với mạng nơ-ron. Suy giảm vì vậy không phải là lỗi riêng của một thuật toán.`),
    ];
  },
  capacity(D, { P, H3, table, figure, C, pp, fmt }) {
    const m = D.e10.metrics, mlp = D.e8.models.mlp, avg = (r, s, k) => { const v = Object.values(m[r][s]).map(x => x[k]); return v.reduce((a, b) => a + b, 0) / v.length; };
    const q = (r, s, k = T1) => pp(avg(r, s, k)), fx = D.e11.fixed_threshold.test;
    const bs = Object.values(D.e11.bootstrap_mlp_minus_lgb1000_test).map(x => x.delta_tpr_at_fpr);
    const lo = pp(Math.min(...bs.map(b => -b.ci_high))), hi = pp(Math.max(...bs.map(b => -b.ci_low)));
    const row = f => { const x = D.e11.families.test.top.find(t => t.avclass === f); return [f, x.n_train.toLocaleString("de-DE"), pp(x.lgb150), pp(x.lgb1000), pp(x.mlp)]; };
    const sec = Object.values(D.e10.train_s).reduce((a, b) => a + b, 0) / 3;
    return [
      H3("4.1", "Vì sao mạng nơ-ron tốt hơn LightGBM 150 cây"),
      P("Đề tài đặt giả thuyết là LightGBM 150 cây còn quá nhỏ. Mỗi cây có tối đa 31 lá và chỉ sửa một phần nhỏ sai số còn lại, trong khi mạng nơ-ron có hơn 1,3 triệu trọng số và kết hợp cùng lúc cả 2.381 đặc trưng. Để kiểm tra, TN7 giữ nguyên các tham số khác và chỉ tăng số cây."),
      ...figure(D.FIG("fig_capacity.png"), "TPR tại FPR 1% của LightGBM khi tăng số cây, so với mạng nơ-ron", 15.5),
      P(`Hình 4.2 ủng hộ giả thuyết này. Trên tập test, TPR tăng từ ${q(150, "test")}% ở 150 cây lên ${q(300, "test")}% ở 300 cây, ngang với mạng nơ-ron (${pp(mlp.test[T1].mean)}%), và đạt ${q(1000, "test")}% ở 1.000 cây. Với 1.000 cây, LightGBM hơn mạng nơ-ron ở cả ba seed, khoảng tin cậy 95% của mức hơn nằm trong khoảng ${lo} đến ${hi} điểm. Ở FPR 0,1%, LightGBM 1.000 cây đạt ${q(1000, "test", T0)}% còn mạng nơ-ron đạt ${pp(mlp.test[T0].mean)}%. Trên validation, 1.000 cây cũng cho kết quả tốt nhất, nên nếu chọn số cây chỉ bằng validation thì kết luận không đổi.`),
      P("Bản 150 cây trong thí nghiệm này khác R1 ở cách lọc đặc trưng trước khi huấn luyện, nên kết quả lệch khoảng 1 điểm so với Bảng 4.3."),
      ...table("Tỷ lệ phát hiện (%) một số họ mã độc trên tập test tại FPR 1% (3 seed)", ["Họ", "Số mẫu train", "LightGBM 150 cây (R1)", "LightGBM 1.000 cây", "Mạng nơ-ron"], ["ramnit", "sality", "emotet", "kovter", "zbot", "cerber", "azorult"].map(row), [1.8, 1.6, 2.1, 2.1, 1.8], { size: 22, align: [undefined, C, C, C, C] }),
      P("Bảng 4.4 cho biết phần chênh nằm ở đâu. Ngưỡng ở bảng này được lấy đúng tại FPR 1% của tập test nên số liệu khác Bảng 5.6, nơi dùng ngưỡng cố định từ validation. Mạng nơ-ron bắt được nhiều mẫu ramnit, sality, emotet và kovter hơn LightGBM 150 cây, nhưng kém hơn ở zbot và cerber. Khi có 1.000 cây, LightGBM vượt mạng nơ-ron ở sáu trong bảy họ. Riêng azorult, họ chỉ có một mẫu train, mạng nơ-ron vẫn tốt hơn. Hai loại mô hình vì vậy có điểm mạnh khác nhau."),
      P(`Tăng số cây cũng làm giảm mức suy giảm theo thời gian. Từ validation sang test, TPR của LightGBM 1.000 cây giảm ${pp(avg(1000, "validation", T1) - avg(1000, "test", T1))} điểm, so với ${pp(D.e8.models.temporal_baseline.validation[T1].mean - D.e8.models.temporal_baseline.test[T1].mean)} điểm của R1. Tuy vậy khi giữ nguyên ngưỡng, FPR trên test vẫn là ${pp(fx.fpr.mean, 2)}%. Mô hình mạnh hơn không loại bỏ được việc ngưỡng bị lệch.`),
      P(`Từ kết quả này, đề tài không kết luận loại mô hình nào luôn tốt hơn, vì mạng nơ-ron chưa được tinh chỉnh và chỉ học 5 vòng. Đề tài chọn LightGBM vì khi đủ số cây, mô hình này cho kết quả tốt nhất trong các cấu hình đã thử, huấn luyện khoảng ${fmt(sec / 60, 1)} phút trên máy cá nhân, tệp mô hình 3,7 MB và cho phép tính SHAP chính xác trên cây. Các phân tích ở Phần 5 dùng bản 150 cây, là cấu hình được chốt từ đầu cho cả R1, R2, R3 và R4.`),
    ];
  },
  ablation(D, { P, table, C, pms, pp, fmt }) {
    const A = D.e8.ablation, b = D.e8.models.temporal_baseline, B = D.e8.bootstrap_vs_R1;
    const rows = Object.keys(A).map(k => { const d = B[k + "|test"].delta_tpr_at_fpr;
      return [k.slice(3), pms(A[k].validation[T1]), pms(A[k].drift[T1]), pms(A[k].test[T1]), `${pp(d.point)} (${pp(d.ci_low)} đến ${pp(d.ci_high)})`]; });
    const h = A.no_header;
    return [
      P("Đề tài huấn luyện lại LightGBM sau khi bỏ từng nhóm đặc trưng. Hai nhóm general và exports không được thử vì đóng góp SHAP rất nhỏ."),
      ...table("TPR tại FPR 1% (%) khi bỏ từng nhóm đặc trưng (3 seed)", ["Nhóm bị bỏ", "Validation", "Drift", "Test", "Thay đổi trên test so với R1, seed 0 (điểm, khoảng tin cậy 95%)"],
        [["Không bỏ (R1)", pms(b.validation[T1]), pms(b.drift[T1]), pms(b.test[T1]), ""], ...rows], [1.9, 1.6, 1.6, 1.6, 2.9], { size: 21, align: [undefined, C, C, C, C], highlightRows: [0] }),
      P(`Trên validation, bỏ nhóm nào cũng làm trung bình TPR giảm, nhiều nhất là imports (còn ${pp(A.no_imports.validation[T1].mean)}%). Trên tập test, bỏ imports, section hoặc byteentropy làm kết quả giảm từ ${pp(b.test[T1].mean - A.no_byteentropy.test[T1].mean)} đến ${pp(b.test[T1].mean - A.no_section.test[T1].mean)} điểm. Bỏ histogram, strings hoặc datadirectories chỉ làm thay đổi dưới 1 điểm.`),
      P(`Trường hợp đáng chú ý là header. Bỏ nhóm này làm TPR trên validation giảm từ ${pp(b.validation[T1].mean)}% xuống ${pp(h.validation[T1].mean)}% nhưng trên tập test lại tăng từ ${pp(b.test[T1].mean)}% lên ${pp(h.test[T1].mean)}%. Kết quả này phù hợp với nhận xét ở trên về thời điểm biên dịch: đặc trưng gắn với thời gian có ích trong thời gian ngắn nhưng có thể gây hại về sau. Do trên tập drift không có cải thiện (${pp(h.drift[T1].mean)}% so với ${pp(b.drift[T1].mean)}%) và cả nhóm bị bỏ cùng lúc, đề tài chỉ coi đây là dấu hiệu cần kiểm tra thêm. Các bản bỏ nhóm cũng khác R1 ở cách lọc đặc trưng đã nêu ở mục 4.4.1, nên các thay đổi chỉ khoảng 1 điểm không có ý nghĩa.`),
    ];
  },
  h4: (D, { pp }) => { const M = D.e8.models, v = Object.values(D.e10.metrics[1000].test).map(x => x[T1]);
    return `TPR trên test: LightGBM 150 cây ${pp(M.temporal_baseline.test[T1].mean)}%, LightGBM 1.000 cây ${pp(v.reduce((a, b) => a + b) / v.length)}%, Logistic ${pp(M.lr_l1.test[T1].mean)}%, rừng ngẫu nhiên ${pp(M.forest.test[T1].mean)}%, mạng nơ-ron ${pp(M.mlp.test[T1].mean)}%. Chi phí dưới 1 mili giây mỗi mẫu`; },
  h4verdict: () => "Ủng hộ một phần. LightGBM cần đủ số cây mới vượt mạng nơ-ron",
  conclusion: (D, { pp }) => { const M = D.e8.models, v = Object.values(D.e10.metrics[1000].test).map(x => x[T1]);
    return `Trên cùng dữ liệu, LightGBM tốt hơn Hồi quy Logistic L1 của bài báo gốc và rừng ngẫu nhiên. Bản 150 cây kém mạng nơ-ron ở FPR 1% (${pp(M.temporal_baseline.test[T1].mean)}% so với ${pp(M.mlp.test[T1].mean)}%) vì mô hình còn nhỏ. Khi tăng lên 1.000 cây, LightGBM đạt ${pp(v.reduce((a, b) => a + b) / v.length)}%. Cả bốn loại mô hình đều suy giảm theo thời gian.`; },
};
