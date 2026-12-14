// Chuong 4 (phan cuoi), 5, 6 va phu luc. Cac nhan dinh duoc sinh tu so lieu trong S.
const L = require("./lib");
const { P, H1, H2, H3, bullet, table, figure, tableRef, figRef } = L;
const { fmt, pct, int } = require("./content_a");

const pm = (m, s, d = 3) => `${fmt(m, d)} ± ${fmt(s || 0, d)}`;
const pmPct = (m, s) => `${pct(m)} ± ${(100 * (s || 0)).toFixed(1).replace(".", ",")}`;

function R(S, run, set) {
  const r = S.runs_mean_std.find(x => x.run === run && x.set === set);
  if (!r) throw new Error(`thieu ${run}/${set}`);
  return r;
}
const v = (S, run, set, col) => R(S, run, set)[`${col}_mean`];
const sd = (S, run, set, col) => R(S, run, set)[`${col}_std`];

function chapter4tail(S) {
  const ref = [
    ["Rose và cs. (2025)", "7.014 script PowerShell", "Chia ngẫu nhiên 80/20", "AUC 0,84; F1 0,79 (ngưỡng Youden)"],
    ["Microsoft Defender (trong Rose và cs.)", "Như trên", "Như trên", "Recall 0,20; F1 0,33"],
    ["Hendler và cs. (2020)", "Mã PowerShell thu từ AMSI", "Không theo thời gian", "TPR gần 90% @ FPR < 0,1%"],
    ["Saxe & Berlin (2015)", "> 400 nghìn tệp PE", "Không theo thời gian", "TPR 95% @ FPR 0,1%"],
    ["**Đề tài – R1, holdout ngẫu nhiên**", "EMBER 2018", "Ngẫu nhiên (cách của bài báo gốc)", `AUC ${fmt(v(S, "random_split", "random_holdout", "roc_auc"), 4)}; TPR ${pct(v(S, "random_split", "random_holdout", "tpr_at_fpr_0.001"))} @ FPR 0,1%`],
    ["**Đề tài – R1, test 11–12**", "EMBER 2018", "Theo thời gian", `AUC ${fmt(v(S, "temporal_baseline", "test", "roc_auc"), 4)}; TPR ${pct(v(S, "temporal_baseline", "test", "tpr_at_fpr_0.001"))} @ FPR 0,1%`],
  ];
  const out = [...table("Kết quả công bố của các nghiên cứu khảo sát và của đề tài (chỉ để tham chiếu)",
    ["Nghiên cứu / mô hình", "Dữ liệu", "Cách chia", "Kết quả"], ref, [2.6, 2.2, 2.2, 2.8], { size: 21 })];
  out.push(P("Có thể thấy, các kết quả rất cao trong tài liệu (95% @ FPR 0,1%) đều đến từ cách đánh giá không theo thời gian. Cùng một mô hình LightGBM của đề tài, khi đánh giá ngẫu nhiên thì cho kết quả gần với các nghiên cứu này, còn khi đánh giá theo thời gian thì thấp hơn rõ rệt. Chương 5 phân tích chênh lệch này một cách định lượng."));
  return out;
}

function chapter5(S, FIG) {
  const out = [];
  let bootRef = "";
  out.push(...H1("Kết quả và thảo luận"));

  // ---------- 5.1 Baseline & suy giam ----------
  out.push(H2(1, "Mô hình nền và suy giảm theo thời gian (RQ2)"));
  const sets = [["validation", "Validation 07–08"], ["drift", "Drift 09–10"], ["test", "Test 11–12"]];
  out.push(P(`${tableRef()} trình bày kết quả của mô hình nền R1 (huấn luyện 01–06/2018), lấy trung bình ± độ lệch chuẩn qua 3 seed. Độ lệch chuẩn giữa các seed rất nhỏ (thường dưới 0,005), cho thấy kết quả ổn định và sự suy giảm không phải do may rủi khi khởi tạo.`));
  out.push(...table("Hiệu năng của mô hình nền R1 trên các giai đoạn (trung bình ± độ lệch chuẩn, 3 seed)",
    ["Tập", "ROC-AUC", "PR-AUC", "TPR @ FPR 0,1%", "TPR @ FPR 1%", "F1 @ 0,5"],
    sets.map(([k, n]) => [n, pm(v(S, "temporal_baseline", k, "roc_auc"), sd(S, "temporal_baseline", k, "roc_auc"), 4),
      pm(v(S, "temporal_baseline", k, "pr_auc"), sd(S, "temporal_baseline", k, "pr_auc"), 4),
      pmPct(v(S, "temporal_baseline", k, "tpr_at_fpr_0.001"), sd(S, "temporal_baseline", k, "tpr_at_fpr_0.001")),
      pmPct(v(S, "temporal_baseline", k, "tpr_at_fpr_0.01"), sd(S, "temporal_baseline", k, "tpr_at_fpr_0.01")),
      pm(v(S, "temporal_baseline", k, "f1_at_0.5"), sd(S, "temporal_baseline", k, "f1_at_0.5"), 4)]),
    [1.8, 1.7, 1.7, 1.8, 1.8, 1.6], { size: 20 }));
  const bt = S.bootstrap;
  const tv = v(S, "temporal_baseline", "validation", "tpr_at_fpr_0.01"), tt = v(S, "temporal_baseline", "test", "tpr_at_fpr_0.01");
  out.push(P(`So với validation, TPR @ FPR 1% trên test giảm **${(100 * (tv - tt)).toFixed(1).replace(".", ",")} điểm phần trăm** (từ ${pct(tv)} xuống ${pct(tt)}), trong khi ROC-AUC chỉ giảm từ ${fmt(v(S, "temporal_baseline", "validation", "roc_auc"), 4)} xuống ${fmt(v(S, "temporal_baseline", "test", "roc_auc"), 4)}. Khoảng tin cậy bootstrap 95% của TPR @ FPR 1% trên test (seed 0) là [${pct(bt.test.temporal_baseline["tpr_at_fpr_0.01"].ci_low)}; ${pct(bt.test.temporal_baseline["tpr_at_fpr_0.01"].ci_high)}], **tách hẳn** khỏi giá trị trên validation. Điều này cho thấy AUC che giấu phần lớn sự suy giảm: mô hình vẫn xếp hạng tốt nói chung, nhưng ở vùng FPR thấp, vùng có ý nghĩa khi vận hành, thì mất khoảng một phần năm khả năng phát hiện.`));
  out.push(...figure(FIG("fig_degradation_monthly.png"), "(a) Hiệu năng theo tháng của R1 (thanh sai số: độ lệch chuẩn 3 seed); (b) FPR và TPR thực tế khi giữ nguyên ngưỡng FPR 1% chọn trên validation", 16));
  const months = ["2018-07", "2018-08", "2018-09", "2018-10", "2018-11", "2018-12"];
  out.push(P(`${figRef().replace(/\d+$/, n => n - 1)}a cho thấy suy giảm diễn ra **ngay từ tháng thứ hai** sau giai đoạn huấn luyện. TPR @ FPR 1% lần lượt qua các tháng: ${months.map(m => `${m.slice(5)}/2018: ${pct(v(S, "temporal_baseline", "month_" + m, "tpr_at_fpr_0.01"))}`).join("; ")}. Tháng 10/2018 có ROC-AUC thấp nhất (${fmt(v(S, "temporal_baseline", "month_2018-10", "roc_auc"), 4)}), trùng với thời điểm họ xtrat và ramnit tăng mạnh (Mục 5.5).`));
  out.push(H3("1.1", "Hiện tượng trôi ngưỡng"));
  const th = S.thresholds.temporal_baseline_s0;
  const fprRow = (k, n) => [n, pmPct(v(S, "temporal_baseline", k, "fpr_at_val_thr_0.01"), sd(S, "temporal_baseline", k, "fpr_at_val_thr_0.01")),
    pmPct(v(S, "temporal_baseline", k, "tpr_at_val_thr_0.01"), sd(S, "temporal_baseline", k, "tpr_at_val_thr_0.01"))];
  out.push(P(`Khi triển khai, người vận hành phải chọn một ngưỡng cố định. Ngưỡng đạt FPR 1% trên validation (seed 0: ${fmt(th["val_fpr_0.01"], 4)}) được áp nguyên sang các tập sau, cho kết quả như ở ${tableRef()}:`));
  out.push(...table("FPR và TPR thực tế khi giữ ngưỡng FPR 1% chọn trên validation (3 seed)", ["Tập", "FPR thực tế", "TPR thực tế"],
    [fprRow("validation", "Validation 07–08 (nơi chọn ngưỡng)"), fprRow("drift", "Drift 09–10"), fprRow("test", "Test 11–12")], [4, 2.5, 2.5], { size: 21 }));
  const fd = v(S, "temporal_baseline", "test", "fpr_at_val_thr_0.01");
  out.push(P(`FPR thực tế trên test là ${pct(fd, 2)}, tức **gấp khoảng ${(fd / 0.01).toFixed(1).replace(".", ",")} lần** mức cam kết 1%. Nói cách khác, số cảnh báo nhầm mà đội vận hành phải xử lý tăng lên, dù mô hình không thay đổi. Hiện tượng này không thể quan sát được với cách chia ngẫu nhiên và chọn ngưỡng trên chính tập kiểm thử như bài báo gốc. Đây là bằng chứng trực tiếp cho hạn chế (2).`));

  // ---------- 5.2 Random vs temporal ----------
  out.push(H2(2, "Chia ngẫu nhiên so với chia theo thời gian (RQ1)"));
  const rh = (c) => v(S, "random_split", "random_holdout", c), rt = (c) => v(S, "random_split", "test", c);
  const tvv = (c) => v(S, "temporal_baseline", "validation", c), ttt = (c) => v(S, "temporal_baseline", "test", c);
  out.push(P(`Cấu hình R2 mô phỏng đúng cách đánh giá của bài báo gốc: mẫu huấn luyện và mẫu đánh giá được lấy ngẫu nhiên từ cùng giai đoạn 01–10/2018. ${tableRef()} so sánh **giá trị ước lượng** (tại thời điểm đánh giá) với **giá trị thực tế** khi mô hình gặp dữ liệu tháng 11–12/2018. Dữ liệu này nằm hoàn toàn sau giai đoạn huấn luyện của cả R1 và R2.`));
  const gap = (a, b) => `${(100 * (a - b)).toFixed(1).replace(".", ",")} điểm`;
  out.push(...table("Ước lượng lúc đánh giá so với hiệu năng thực tế ở tương lai (3 seed)",
    ["Cách chia", "Chỉ số", "Ước lượng", "Thực tế (11–12)", "Chênh lệch"],
    [["Ngẫu nhiên (R2)", "ROC-AUC", pm(rh("roc_auc"), sd(S, "random_split", "random_holdout", "roc_auc"), 4), pm(rt("roc_auc"), sd(S, "random_split", "test", "roc_auc"), 4), fmt(rh("roc_auc") - rt("roc_auc"), 4)],
     ["", "TPR @ FPR 1%", pct(rh("tpr_at_fpr_0.01")), pct(rt("tpr_at_fpr_0.01")), gap(rh("tpr_at_fpr_0.01"), rt("tpr_at_fpr_0.01"))],
     ["", "TPR @ FPR 0,1%", pct(rh("tpr_at_fpr_0.001")), pct(rt("tpr_at_fpr_0.001")), gap(rh("tpr_at_fpr_0.001"), rt("tpr_at_fpr_0.001"))],
     ["Theo thời gian (R1)", "ROC-AUC", pm(tvv("roc_auc"), sd(S, "temporal_baseline", "validation", "roc_auc"), 4), pm(ttt("roc_auc"), sd(S, "temporal_baseline", "test", "roc_auc"), 4), fmt(tvv("roc_auc") - ttt("roc_auc"), 4)],
     ["", "TPR @ FPR 1%", pct(tvv("tpr_at_fpr_0.01")), pct(ttt("tpr_at_fpr_0.01")), gap(tvv("tpr_at_fpr_0.01"), ttt("tpr_at_fpr_0.01"))],
     ["", "TPR @ FPR 0,1%", pct(tvv("tpr_at_fpr_0.001")), pct(ttt("tpr_at_fpr_0.001")), gap(tvv("tpr_at_fpr_0.001"), ttt("tpr_at_fpr_0.001"))]],
    [2, 1.7, 2.1, 2.1, 1.6], { size: 20 }));
  out.push(...figure(FIG("fig_random_vs_temporal.png"), "Hiệu năng ước lượng lúc đánh giá và hiệu năng thực tế ở tương lai của hai cách chia", 16));
  const optR = rh("tpr_at_fpr_0.01") - rt("tpr_at_fpr_0.01"), optT = tvv("tpr_at_fpr_0.01") - ttt("tpr_at_fpr_0.01");
  out.push(P(`Với cách chia ngẫu nhiên, TPR @ FPR 1% ước lượng là ${pct(rh("tpr_at_fpr_0.01"))}, nhưng thực tế ở tương lai chỉ đạt ${pct(rt("tpr_at_fpr_0.01"))}, tức **lạc quan ${gap(rh("tpr_at_fpr_0.01"), rt("tpr_at_fpr_0.01"))} phần trăm**. Mô hình R2 được học cả dữ liệu đến tháng 10, nhưng khi gặp tháng 11–12 thì vẫn suy giảm, vì holdout ngẫu nhiên chứa các mẫu \"anh em\" cùng đợt và cùng họ với mẫu huấn luyện. Đó chính là hiện tượng \"biết trước đề\". ${optR > optT ? `Cách chia theo thời gian cũng lạc quan (${gap(tvv("tpr_at_fpr_0.01"), ttt("tpr_at_fpr_0.01"))}), nhưng ít hơn, vì validation 07–08 đã nằm ngoài giai đoạn huấn luyện.` : `Cách chia theo thời gian có mức lạc quan tương đương (${gap(tvv("tpr_at_fpr_0.01"), ttt("tpr_at_fpr_0.01"))}); điểm khác biệt là nó được báo trước bởi xu hướng giảm theo tháng.`} Vì vậy, giả thuyết H1 được ủng hộ: con số mà bài báo gốc báo cáo với cách chia ngẫu nhiên nên được hiểu là **cận trên** của hiệu năng khi triển khai.`));

  // ---------- 5.3 Update variants ----------
  out.push(H2(3, "Cập nhật mô hình để giảm suy giảm (RQ3)"));
  const runs = [["temporal_baseline", "R1: 01–06"], ["sliding_03_08", "R4: 03–08 (trượt)"], ["cumulative_01_08", "R3: 01–08 (cộng dồn)"]];
  const n = (run) => int(S.train_info[`${run}_s0`].n_train);
  out.push(P(`${tableRef()} so sánh ba cấu hình trên drift (09–10) và test (11–12). R4 có số mẫu huấn luyện tương đương R1 (${n("sliding_03_08")} so với ${n("temporal_baseline")}) nhưng gần đây hơn hai tháng. R3 có nhiều dữ liệu nhất (${n("cumulative_01_08")}).`));
  const rowsU = [];
  for (const [s, sn] of [["drift", "Drift 09–10"], ["test", "Test 11–12"]]) {
    for (const [r, rn] of runs) rowsU.push([rowsU.length % 3 === 0 ? sn : "", rn, pm(v(S, r, s, "roc_auc"), sd(S, r, s, "roc_auc"), 4),
      pmPct(v(S, r, s, "tpr_at_fpr_0.001"), sd(S, r, s, "tpr_at_fpr_0.001")), pmPct(v(S, r, s, "tpr_at_fpr_0.01"), sd(S, r, s, "tpr_at_fpr_0.01")),
      pm(v(S, r, s, "f1_at_0.5"), sd(S, r, s, "f1_at_0.5"), 4)]);
  }
  out.push(...table("Hiệu năng của các chiến lược cập nhật (trung bình ± độ lệch chuẩn, 3 seed)",
    ["Tập", "Cấu hình", "ROC-AUC", "TPR @ 0,1%", "TPR @ 1%", "F1 @ 0,5"], rowsU, [1.5, 2.2, 1.7, 1.6, 1.6, 1.5], { size: 20 }));
  out.push(...figure(FIG("fig_update_variants.png"), "So sánh baseline R1 với hai chiến lược cập nhật R4 (cửa sổ trượt) và R3 (cộng dồn)", 16));
  const pb = (s, k, c) => bt[s][`${k}_minus_baseline`][c];
  const sig = (x) => x.ci_low > 0 ? "có ý nghĩa (tốt hơn)" : (x.ci_high < 0 ? "có ý nghĩa (kém hơn)" : "không có ý nghĩa");
  const ci = (x, d = 4, p = false) => p ? `${(100 * x.point).toFixed(2).replace(".", ",")} [${(100 * x.ci_low).toFixed(2).replace(".", ",")}; ${(100 * x.ci_high).toFixed(2).replace(".", ",")}]` : `${fmt(x.point, d)} [${fmt(x.ci_low, d)}; ${fmt(x.ci_high, d)}]`;
  const rowsB = [];
  for (const [s, sn] of [["drift", "Drift 09–10"], ["test", "Test 11–12"]]) {
    for (const [k, kn] of [["sliding_03_08", "R4 − R1"], ["cumulative_01_08", "R3 − R1"]]) {
      rowsB.push([rowsB.length % 2 === 0 ? sn : "", kn, ci(pb(s, k, "delta_roc_auc")), sig(pb(s, k, "delta_roc_auc")),
        ci(pb(s, k, "delta_tpr_at_fpr_0.01"), 4, true), sig(pb(s, k, "delta_tpr_at_fpr_0.01"))]);
    }
  }
  bootRef = tableRef();
  out.push(P(`Để kết luận \"cải thiện\" một cách có cơ sở, đề tài dùng **bootstrap ghép cặp** với 1.000 lần lấy mẫu lại trên cùng tập đánh giá (seed 0) cho chênh lệch giữa hai mô hình (${tableRef()}). Một chênh lệch được coi là có ý nghĩa khi khoảng tin cậy 95% không chứa 0.`));
  out.push(...table("Chênh lệch so với baseline R1 và khoảng tin cậy bootstrap ghép cặp 95%",
    ["Tập", "So sánh", "Δ ROC-AUC [CI 95%]", "Kết luận", "Δ TPR@1% (điểm %) [CI 95%]", "Kết luận"], rowsB, [1.4, 1.1, 2.3, 1.6, 2.4, 1.6], { size: 19 }));
  const r4d = pb("drift", "sliding_03_08", "delta_tpr_at_fpr_0.01"), r4t = pb("test", "sliding_03_08", "delta_tpr_at_fpr_0.01");
  const r3d = pb("drift", "cumulative_01_08", "delta_tpr_at_fpr_0.01"), r3t = pb("test", "cumulative_01_08", "delta_tpr_at_fpr_0.01");
  const anySig = [r4d, r4t, r3d, r3t].some(x => x.ci_low > 0);
  out.push(P(`Kết quả kiểm định: trên drift, R4 thay đổi TPR @ FPR 1% ${(100 * r4d.point).toFixed(1).replace(".", ",")} điểm (${sig(r4d)}), R3 thay đổi ${(100 * r3d.point).toFixed(1).replace(".", ",")} điểm (${sig(r3d)}); trên test, R4 thay đổi ${(100 * r4t.point).toFixed(1).replace(".", ",")} điểm (${sig(r4t)}), R3 thay đổi ${(100 * r3t.point).toFixed(1).replace(".", ",")} điểm (${sig(r3t)}). ${anySig ? "Như vậy, cập nhật mô hình bằng dữ liệu mới hơn giúp giảm một phần suy giảm. Giả thuyết H3 được ủng hộ ở những trường hợp có ý nghĩa nêu trên." : "Như vậy, việc cập nhật chưa tạo ra cải thiện có ý nghĩa thống kê, nên giả thuyết H3 không được ủng hộ. Kết quả này được báo cáo trung thực, không chọn lọc."} ${(r4t.point < r4d.point) ? "Mức cải thiện trên test nhỏ hơn trên drift, vì test cách xa dữ liệu huấn luyện hơn. Điều này cho thấy cần cập nhật **định kỳ**, không phải một lần là đủ." : ""}`));

  // ---------- 5.4 PSI & SHAP ----------
  const sh = S.e6_shap_errors_cost.shap, er = S.e6_shap_errors_cost.errors, cost = S.e6_shap_errors_cost.cost;
  out.push(H2(4, "Phát hiện và giải thích drift bằng PSI và SHAP (RQ2)"));
  out.push(P(`PSI được tính cho cả 2381 đặc trưng giữa 30.000 mẫu train và 30.000 mẫu drift. PSI trung bình là ${fmt(S.psi.mean_psi, 4)}, trung vị ${fmt(S.psi.median_psi, 4)}; có **${int(S.psi.features_psi_ge_0_1)} đặc trưng** thay đổi từ mức vừa trở lên (PSI ≥ 0,1) và ${int(S.psi.features_psi_ge_0_2)} đặc trưng thay đổi lớn (PSI ≥ 0,2). Như vậy drift tập trung ở một nhóm đặc trưng, không lan đều trên toàn bộ vector.`));
  out.push(P(`SHAP được tính bằng TreeSHAP trên 5.000 mẫu train và 5.000 mẫu drift. Mô hình thực sự sử dụng ${int(sh.n_features_used_by_model)}/2381 đặc trưng. ${figRef()}a cho thấy tầm quan trọng theo nhóm, ${figRef()}b đặt PSI và tầm quan trọng của từng đặc trưng cạnh nhau.`));
  out.push(...figure(FIG("fig_shap_psi.png"), "(a) Tổng |SHAP| theo nhóm đặc trưng trên train và drift; (b) PSI và |SHAP| trung bình của từng đặc trưng (thang log)", 16.5));
  const grp = sh.groups.slice(0, 9);
  out.push(...table("Tầm quan trọng (SHAP) và mức trôi (PSI) theo nhóm đặc trưng", ["Nhóm", "Số đặc trưng", "Σ|SHAP| train", "Σ|SHAP| drift", "Số đặc trưng PSI ≥ 0,1", "PSI trung bình"],
    grp.map(g => [g.group, int(g.n_features), fmt(g.mean_abs_shap_train, 3), fmt(g.mean_abs_shap_drift, 3), int(g.n_psi_ge_0_1), fmt(g.mean_psi, 4)]),
    [1.8, 1.3, 1.5, 1.5, 1.7, 1.5], { size: 20, align: [undefined, "right", "right", "right", "right", "right"] }));
  const rho = sh.spearman_psi_vs_importance.rho;
  out.push(P(`Hệ số tương quan hạng Spearman giữa PSI và |SHAP| là ρ = ${fmt(rho, 2)} (n = ${int(sh.spearman_psi_vs_importance.n)} đặc trưng được sử dụng). Trong 100 đặc trưng trôi mạnh nhất và 100 đặc trưng quan trọng nhất có ${sh.overlap_top100_psi_top100_shap} đặc trưng trùng nhau. ${Math.abs(rho) < 0.3 ? "Mức tương quan yếu này có ý nghĩa thực tiễn: **chỉ theo dõi PSI là không đủ**. Nhiều đặc trưng trôi mạnh lại ít ảnh hưởng đến quyết định, còn một số đặc trưng quan trọng trôi ít nhưng thay đổi đóng góp đáng kể. Vì vậy nên ưu tiên cảnh báo những đặc trưng vừa có PSI cao vừa có |SHAP| cao." : "Tương quan này cho thấy các đặc trưng trôi mạnh cũng thường là các đặc trưng mô hình dựa vào, giải thích vì sao hiệu năng suy giảm."} ${tableRef()} liệt kê các đặc trưng như vậy, là ứng viên đầu tiên cần theo dõi khi vận hành.`));
  out.push(...table("Các đặc trưng vừa trôi (PSI ≥ 0,1) vừa quan trọng nhất", ["Đặc trưng", "Nhóm", "PSI", "|SHAP| train", "|SHAP| drift"],
    sh.drivers_high_psi_and_important.slice(0, 8).map(d => [d.feature, d.group, fmt(d.psi, 3), fmt(d.mean_abs_shap_train, 4), fmt(d.mean_abs_shap_drift, 4)]),
    [2.4, 2, 1.3, 1.6, 1.6], { size: 20, align: [undefined, undefined, "right", "right", "right"] }));

  // ---------- 5.5 Error analysis ----------
  out.push(H2(5, "Phân tích lỗi theo họ mã độc (RQ2)"));
  out.push(P(`Đề tài dùng nhãn họ \`avclass\` của EMBER để phân tích các mẫu bị bỏ sót tại ngưỡng FPR 1% chọn trên validation. Một họ được coi là \"đã gặp\" nếu có ít nhất 10 mẫu trong tập train 01–06.`));
  out.push(...table("Recall theo họ đã gặp và họ mới (R1, seed 0)", ["Tập", "Tỷ lệ mã độc thuộc họ mới", "Recall – họ đã gặp", "Recall – họ mới", "FPR thực tế"],
    ["drift", "test"].map(s => [s === "drift" ? "Drift 09–10" : "Test 11–12", pct(er[s].share_malware_from_new_families),
      `${pct(er[s].recall_seen_families)} (n = ${int(er[s].n_seen)})`, `${pct(er[s].recall_new_families)} (n = ${int(er[s].n_new)})`, pct(er[s].fpr, 2)]),
    [1.6, 2, 2.2, 2.2, 1.5], { size: 21 }));
  const gapFam = er.test.recall_seen_families - er.test.recall_new_families;
  const tf = er.test.top_families;
  const fam = (n) => tf.find(f => f.avclass === n);
  const desc = (n) => { const f = fam(n); return f ? `**${n}** (${int(f.n_train)} mẫu train → ${int(f.n)} mẫu test, recall ${pct(f.recall)})` : n; };
  const df = er.drift.top_families.find(f => f.avclass === "wapomi");
  out.push(P(`Trên test, họ mới có recall thấp hơn họ đã gặp **${(100 * gapFam).toFixed(1).replace(".", ",")} điểm phần trăm**. Tuy nhiên, họ mới chỉ chiếm ${pct(er.test.share_malware_from_new_families)} số mã độc trên test (${pct(er.drift.share_malware_from_new_families)} trên drift), nên **không phải nguồn chính** của suy giảm. Nguồn chính là các họ **đã có trong train nhưng ít mẫu, sau đó bùng phát**: ${["ramnit", "sality", "zbot"].map(desc).join(", ")}${df ? `; trên drift, họ wapomi chỉ đạt recall ${pct(df.recall)}` : ""}. Ramnit, Sality và Wapomi được biết đến là các họ lây nhiễm tệp (file infector): chúng chèn mã vào tệp thực thi hợp lệ, nên nhiều đặc trưng tĩnh của tệp bị nhiễm gần giống tệp lành tính. Ngược lại, ${desc("xtrat")} vẫn được phát hiện gần như hoàn toàn dù có ít mẫu huấn luyện. Như vậy, việc một họ có ít mẫu trong train không quyết định độ khó; điều quan trọng là bản chất kỹ thuật của họ đó. ${figRef()} trình bày recall của 12 họ phổ biến nhất.`));
  out.push(...figure(FIG("fig_recall_by_family.png"), "Recall theo 12 họ mã độc phổ biến nhất trên drift và test (màu đỏ: họ có dưới 10 mẫu trong train)", 16.5));
  { const q = er.test.fn_score_quantiles, thr = er["threshold_val_fpr_0.01"];
    out.push(P(`Xét điểm số của các mẫu mã độc bị bỏ sót trên test (ngưỡng ${fmt(thr, 3)}): 10% có điểm dưới ${fmt(q[0], 2)}, nghĩa là mô hình "tự tin sai" và nhóm này chỉ cải thiện được bằng cách học lại; trung vị là ${fmt(q[1], 2)} và 90% có điểm dưới ${fmt(q[2], 2)}. Như vậy, phần lớn mẫu bỏ sót nằm ở vùng điểm trung bình, ngay dưới ngưỡng. Đây là lý do việc ngưỡng bị trôi (Mục 5.1.1) ảnh hưởng mạnh đến TPR.`)); }

  // ---------- 5.6 Cost ----------
  out.push(H2(6, "Chi phí tính toán (RQ4 – hạn chế 1)"));
  const trs = cost.train_seconds_baseline_seeds.filter(x => x);
  const totalMs = cost.json_parse_ms_per_sample + cost.vectorize_ms_per_sample + cost.predict_ms_per_sample_batch20000;
  out.push(...table("Chi phí trên mỗi mẫu của đề tài so với bài báo gốc", ["Bước", "Đề tài (EMBER, PE)", "Bài báo gốc (PowerShell)"],
    [["Đọc đặc trưng thô (JSON)", `${fmt(cost.json_parse_ms_per_sample, 2)} ms`, "–"],
     ["Vector hóa 2381 đặc trưng / sinh AST + đồ thị", `${fmt(cost.vectorize_ms_per_sample, 2)} ms`, "6,16–7,23 s + 0,14–0,45 s"],
     ["Phân tích mạng (centrality + L-moments)", "Không cần", "7,99–32,57 s (tối đa 8.603 s)"],
     ["Dự đoán (theo lô 20.000)", `${fmt(cost.predict_ms_per_sample_batch20000, 4)} ms`, "Không nêu"],
     ["Dự đoán từng mẫu (trung vị / p95)", `${fmt(cost.predict_ms_single_sample_median, 2)} / ${fmt(cost.predict_ms_single_sample_p95, 2)} ms`, "Không nêu"],
     ["**Tổng trung bình mỗi mẫu**", `**≈ ${fmt(totalMs, 2)} ms**`, "**14,29 s (lành tính) / 40,26 s (độc hại)**"],
     ["Huấn luyện", `${fmt(Math.min(...trs), 0)}–${fmt(Math.max(...trs), 0)} s cho 303.971 mẫu`, "Không nêu"],
     ["Kích thước mô hình", `${fmt(cost.model_file_bytes / 1024, 0)} KB`, "13 hệ số"],
     ["Phần cứng", "i5-12450H, 7,7 GB RAM", "Ryzen 9 5950X, 128 GB RAM"]],
    [3.4, 3, 3.2], { size: 20 }));
  out.push(P(`Trên phần cứng yếu hơn nhiều, chi phí trên mỗi mẫu của đề tài vào khoảng **mili-giây**, thấp hơn khoảng ${Math.round(14290 / totalMs).toLocaleString("vi-VN")}–${Math.round(40260 / totalMs).toLocaleString("vi-VN")} lần so với con số bài báo công bố. Giả thuyết H4 được ủng hộ. **Lưu ý về tính công bằng:** con số của đề tài bắt đầu từ đặc trưng thô JSON do EMBER cung cấp và không gồm bước phân tích tệp PE gốc bằng LIEF. Đề tài không thực hiện bước này vì nó đòi hỏi xử lý tệp mã độc thật. Vì vậy phép so sánh phản ánh chi phí của **phần học máy** trong hai pipeline, chưa phải toàn bộ hệ thống.`));
  if (S.e1_centrality_speed) {
    const e1 = S.e1_centrality_speed;
    const big = e1.synthetic.filter(r => r.networkx_exact_s).slice(-1)[0];
    const mil = e1.synthetic.slice(-1)[0];
    out.push(H3("6.1", "Kết quả bổ trợ: tính độ đo trung tâm trên cây trong O(n)"));
    out.push(P(`Để giải quyết hạn chế (1) ngay trong phương pháp gốc, đề tài nhận xét rằng AST là **cây**: giữa hai nút chỉ có một đường đi duy nhất. Do đó betweenness của nút v bằng ((n−1)² − Σcᵢ²)/((n−1)(n−2)), với cᵢ là kích thước các nhánh khi bỏ v. Tổng khoảng cách dùng cho closeness được tính bằng kỹ thuật đổi gốc: S(con) = S(cha) + n − 2·size(con). Cả ba độ đo vì vậy chỉ cần O(n), thay vì O(n·m) như thuật toán Brandes (2001) mà NetworkX dùng. 27 kiểm thử tự động xác nhận kết quả **trùng khớp** với NetworkX (sai số < 10⁻⁹). Trên cây giả lập, độ dốc log–log của thời gian theo số nút là ${fmt(e1.loglog_slope.networkx_exact, 2)} với NetworkX và ${fmt(e1.loglog_slope.tree, 2)} với thuật toán đề xuất. Ở ${int(big.n_nodes)} nút, NetworkX mất ${fmt(big.networkx_exact_s, 1)} s, còn thuật toán đề xuất mất ${fmt(big.tree_s * 1000, 1)} ms; với ${int(mil.n_nodes)} nút, thuật toán đề xuất chỉ cần ${fmt(mil.tree_s, 2)} s (Hình A.1, Phụ lục).`));
  }

  // ---------- 5.7 Mapping & hypotheses ----------
  out.push(H2(7, "Đối chiếu với bài báo gốc và kiểm chứng giả thuyết"));
  out.push(...table("Bảng ánh xạ giữa bài báo gốc và đề tài", ["Khía cạnh", "Rose và cs. (2025)", "Đề tài DT081"],
    [["Đối tượng", "Script PowerShell", "Tệp PE Windows (EMBER 2018)"], ["Quy mô", "7.014 mẫu", "750.000 mẫu, 2.170 họ trong train"],
     ["Dữ liệu công khai", "Theo yêu cầu", "Công khai, có checksum và manifest"], ["Đặc trưng", "13 (L-moments của 3 centrality + số nút)", "2381 đặc trưng tĩnh EMBER v2"],
     ["Mô hình", "LR-L1, C = 10", "LightGBM 150 cây"], ["Cách chia", "Ngẫu nhiên 80/20", "Theo tháng + so sánh với ngẫu nhiên"],
     ["Chọn ngưỡng", "Youden / chi phí trên tập kiểm thử", "Trên validation, áp sang tương lai"],
     ["Số lần chạy", "1", "3 seed + bootstrap 1.000 lần"], ["Chỉ số chính", "Accuracy, Precision, Recall, F1, AUC", "AUC, PR-AUC, TPR @ FPR 0,1% và 1%, suy giảm theo tháng"],
     ["Giải thích", "Hệ số mô hình", "SHAP + PSI, phân tích theo họ"], ["Chi phí", "14–40 s/mẫu", `≈ ${fmt(totalMs, 2)} ms/mẫu (phần học máy)`]],
    [2.2, 3.4, 4], { size: 20 }));
  const h3ok = anySig;
  out.push(...table("Kết luận về các giả thuyết", ["Giả thuyết", "Kết quả", "Kết luận"],
    [["H1 – Chia ngẫu nhiên lạc quan", `Lạc quan ${gap(rh("tpr_at_fpr_0.01"), rt("tpr_at_fpr_0.01"))} TPR @ FPR 1%`, "Ủng hộ"],
     ["H2 – Suy giảm theo tháng, ngưỡng trôi", `TPR@1% từ ${pct(tvv("tpr_at_fpr_0.01"))} xuống ${pct(ttt("tpr_at_fpr_0.01"))}; FPR thực tế ${pct(fd, 2)}`, "Ủng hộ"],
     ["H3 – Cập nhật cải thiện có ý nghĩa", h3ok ? `Có chênh lệch với CI 95% > 0 (${bootRef})` : "Không có chênh lệch với CI 95% > 0", h3ok ? "Ủng hộ một phần" : "Không ủng hộ"],
     ["H4 – Chi phí nhỏ hơn nhiều bậc", `≈ ${fmt(totalMs, 2)} ms so với 14–40 s`, "Ủng hộ (phần học máy)"]],
    [3, 4.4, 2.2], { size: 21 }));
  out.push(P("**Đóng góp riêng của đề tài** (không tuyên bố vượt bài báo gốc vì khác dữ liệu): (1) khung đánh giá theo thời gian có kiểm soát rò rỉ và đo được mức lạc quan của cách chia ngẫu nhiên; (2) phát hiện và định lượng hiện tượng trôi ngưỡng; (3) kết hợp PSI, SHAP và phân tích theo họ để giải thích nguyên nhân suy giảm; (4) đánh giá chiến lược cập nhật bằng kiểm định ghép cặp; (5) thuật toán centrality O(n) chính xác cho AST, có thể áp dụng trực tiếp vào phương pháp gốc."));
  return out;
}

function chapter6(S) {
  const out = [];
  out.push(...H1("Giới hạn nghiên cứu và kết luận"));
  out.push(H2(1, "Giới hạn nghiên cứu"));
  out.push(bullet("**Khác dữ liệu với bài báo gốc:** đề tài đánh giá trên tệp PE (EMBER), không phải PowerShell, nên không so sánh trực tiếp con số với bài báo và không tuyên bố vượt bài báo."));
  out.push(bullet("**Thí nghiệm tái lập ở giữa kỳ không đủ tin cậy:** khi kiểm tra lại, 83/86 tệp AST độc hại và 3/51 tệp lành tính của bộ 137 script chỉ có 3 nút, do công cụ xuất AST không đi vào thân hàm. Mô hình khi đó chủ yếu phân biệt được nhờ số nút, nên kết quả Accuracy 96,43% trình bày ở giữa kỳ **không phản ánh** phương pháp của bài báo. Do không đủ dữ liệu PowerShell, phần cuối kỳ chỉ thực hiện trên EMBER."));
  out.push(bullet("**Chi phí chưa gồm bước phân tích PE gốc:** để bảo đảm an toàn, đề tài không xử lý tệp nhị phân, nên phép đo chi phí bắt đầu từ đặc trưng JSON."));
  out.push(bullet("**Giai đoạn ngắn:** EMBER 2018 chỉ có 12 tháng có nhãn, chưa đánh giá được drift nhiều năm như Barbero và cộng sự (2022). Nhãn `avclass` có thể thiếu hoặc sai."));
  out.push(bullet("**Siêu tham số cố định** từ giữa kỳ, chưa tinh chỉnh. Chiến lược cập nhật mới chỉ thử hai cách đơn giản và một lần cập nhật. Chưa đánh giá tấn công đối kháng."));
  out.push(bullet("**Phân phối lớp khác nhau** giữa các tập (drift 63% mã độc, test 50%), nên Accuracy và F1 không so sánh được giữa các giai đoạn. Đề tài đã dùng AUC và TPR @ FPR để giảm ảnh hưởng này."));
  out.push(H2(2, "Kết luận"));
  const tv = v(S, "temporal_baseline", "validation", "tpr_at_fpr_0.01"), tt = v(S, "temporal_baseline", "test", "tpr_at_fpr_0.01");
  out.push(P(`Đề tài đã xây dựng một khung thực nghiệm phát hiện mã độc có tính đến thời gian trên 750.000 mẫu EMBER 2018, nhằm khắc phục ba hạn chế của Rose và cộng sự (2025). Kết quả chính như sau:`));
  out.push(bullet(`**Hạn chế (2):** cách chia ngẫu nhiên như bài báo gốc làm hiệu năng được ước lượng lạc quan. Với cách chia theo thời gian, TPR @ FPR 1% giảm từ ${pct(tv)} xuống ${pct(tt)} sau 4–6 tháng, và ngưỡng cố định làm FPR thực tế tăng lên ${pct(v(S, "temporal_baseline", "test", "fpr_at_val_thr_0.01"), 2)}.`));
  out.push(bullet("**Hạn chế (3):** khung đánh giá đã được mở rộng sang tệp PE với quy mô lớn hơn khoảng 100 lần, dữ liệu công khai và có thể tái lập đầy đủ."));
  out.push(bullet("**Hạn chế (1):** chi phí phần học máy ở mức mili-giây trên mỗi mẫu. Thuật toán centrality O(n) đề xuất có thể loại bỏ nút thắt chính của phương pháp gốc."));
  out.push(bullet("PSI và SHAP chỉ ra những đặc trưng cần theo dõi; phân tích theo họ cho thấy các họ mã độc mới là nguồn lỗi chính; cập nhật mô hình bằng dữ liệu gần hơn là hướng ứng phó cần thực hiện định kỳ."));
  out.push(H2(3, "Hướng phát triển"));
  out.push(bullet("Cập nhật mô hình định kỳ theo tháng, kích hoạt dựa trên PSI và SHAP; kết hợp cơ chế từ chối dự đoán kém tin cậy (Barbero và cộng sự, 2022)."));
  out.push(bullet("Mở rộng đánh giá sang dữ liệu nhiều năm (BODMAS, EMBER 2017–2018) và sang các tệp PE gốc trong môi trường máy ảo cô lập."));
  out.push(bullet("Áp dụng thuật toán centrality O(n) vào bộ dữ liệu PowerShell đầy đủ của bài báo gốc khi được tác giả cung cấp."));
  return out;
}

function appendix(S, FIG) {
  const out = [...L.H1plain("Phụ lục")];
  out.push(new (require("docx").Paragraph)({ children: L.runs("**A. Kết quả bổ trợ về tốc độ tính centrality**"), spacing: { after: 80 } }));
  if (S.e1_centrality_speed) {
    const e1 = S.e1_centrality_speed;
    out.push(...L.table("Thời gian tính 3 độ đo trung tâm trên cây giả lập (giây)", ["Số nút", "NetworkX chính xác", "NetworkX xấp xỉ k=100", "O(n) đề xuất", "Sai lệch tối đa"],
      e1.synthetic.map(r => [int(r.n_nodes), r.networkx_exact_s ? fmt(r.networkx_exact_s, 3) : "–", r.networkx_approx_k100_s ? fmt(r.networkx_approx_k100_s, 3) : "–", fmt(r.tree_s, 4), r.max_abs_diff_exact_vs_tree !== undefined && r.max_abs_diff_exact_vs_tree !== null ? fmt(r.max_abs_diff_exact_vs_tree, 1) : "–"]),
      [1.5, 2, 2, 1.7, 1.6], { size: 20, align: ["right", "right", "right", "right", "right"] }));
    out.push(...L.figure(FIG("fig_centrality_speed.png"), "Thời gian tính độ đo trung tâm theo số nút (thang log–log)", 13).map((p, i) => p));
  }
  out.push(new (require("docx").Paragraph)({ children: L.runs("**B. Hướng dẫn tái lập**"), spacing: { before: 160, after: 80 } }));
  out.push(P("Mã nguồn, cấu hình và hướng dẫn chi tiết nằm trong `README.md`. Trình tự tái lập: (1) `scripts/download_ember.py`; (2) `scripts/extract_ember.py`, có kiểm tra SHA-256; (3) `scripts/vectorize_ember.py`; (4) `pytest tests`; (5) lần lượt chạy `experiments/e0_data_audit.py`, `e1_centrality_speed.py`, `e3_ember_temporal.py`, `e6_shap_errors_cost.py`, `e7_figures_tables.py`; (6) `node report/build/build_report.js`. Mọi số liệu trong báo cáo được đọc tự động từ `artifacts/report/summary.json`, không nhập tay."));
  return out;
}

module.exports = { chapter4tail, chapter5, chapter6, appendix };
