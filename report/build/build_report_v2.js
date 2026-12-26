// Dung bao cao 7 phan: node build_report_v2.js -> ../DT081_BaoCao_CuoiKy_7Phan.docx
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, TableOfContents, ImageRun,
  TabStopType } = require("docx");
const L = require("./v2_common");
const A = require("./v2_part1_4"), B = require("./v2_part4_7");
const ROOT = path.resolve(__dirname, "..", "..");
const load = (...p) => JSON.parse(fs.readFileSync(path.join(ROOT, "artifacts", ...p), "utf8"));
const e4 = load("e4_model_comparison", "results.json");
const avg = m => [0, 1, 2].reduce((s, k) => s + e4[`${m}_s${k}`].train_s, 0) / 3;
const S = load("report", "summary.json"), runsJ = load("e3_ember_temporal", "results_runs.json");
const t01 = [0, 1, 2].map(k => runsJ[`temporal_baseline_s${k}`].eval.test["tpr_at_fpr_0.001"]);
const e10 = load("e10_lightgbm_capacity", "results.json"), e11 = load("e11_compare_mlp_lightgbm", "results.json");
const D = { S, e10, e11, e8: load("e8_calibration_threshold", "results.json"), time: { mlp: avg("mlp"), lr_l1: avg("lr_l1") },
  tpr01: { min: Math.min(...t01), max: Math.max(...t01) }, text: require("./v2_text"),
  FIG: f => path.join(ROOT, "artifacts", "report_v2", f) };

const line = (t, o = {}) => new Paragraph({ alignment: o.align || AlignmentType.CENTER, spacing: { before: o.before || 0, after: o.after ?? 120, line: 300 },
  indent: o.indent ? { left: o.indent } : undefined, tabStops: o.tabs, children: Array.isArray(t) ? t : [new TextRun({ text: t, bold: o.bold !== false, size: o.size || 28, font: L.FONT })] });
const info = (k, v, before) => line([new TextRun({ text: k + ":\t", size: 28, font: L.FONT }), new TextRun({ text: v, size: 28, bold: true, font: L.FONT })],
  { align: AlignmentType.LEFT, indent: 1500, tabs: [{ type: TabStopType.LEFT, position: 4500 }], before });
const cover = [
  line("TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP.HCM"), line("KHOA CÔNG NGHỆ THÔNG TIN", { size: 26, after: 300 }),
  line([new ImageRun({ type: "png", data: fs.readFileSync(path.join(__dirname, "assets", "logo_truong.png")), transformation: { width: 150, height: 150 },
    altText: { title: "Logo trường", description: "Logo trường", name: "logo" } })], { after: 400 }),
  line("BÁO CÁO CUỐI KỲ", { size: 36 }), line("MÔN AN TOÀN BẢO MẬT HỆ THỐNG THÔNG TIN", { after: 500 }),
  line("ĐỀ TÀI DT081", { size: 32 }), line("PHÁT HIỆN MÃ ĐỘC CÓ XÉT ĐẾN YẾU TỐ THỜI GIAN", { size: 32 }), line("TRÊN BỘ DỮ LIỆU EMBER 2018", { size: 32, after: 900 }),
  info("Giảng viên hướng dẫn", "ThS. Phạm Trọng Huynh"), info("Sinh viên thực hiện", "Huỳnh Bảo Trân"), info("Mã số sinh viên", "1150070045"), info("Lớp", "11_ĐH_TMĐT"),
  line("TP. Hồ Chí Minh, tháng 12 năm 2026", { size: 26, bold: false, before: 1500 }),
];
const title = (t, brk) => new Paragraph({ pageBreakBefore: brk, alignment: AlignmentType.CENTER, spacing: { after: 200 },
  children: [new TextRun({ text: t, bold: true, size: 30, font: L.FONT, color: "1F3864" })] });
const abbr = [
  ["AST", "Abstract Syntax Tree, cây cú pháp trừu tượng"], ["AUC", "Diện tích dưới đường cong, đo khả năng xếp hạng của mô hình"],
  ["Bootstrap", "Lấy mẫu lại nhiều lần để ước lượng khoảng tin cậy"], ["Brier", "Bình phương sai lệch trung bình giữa xác suất và nhãn"],
  ["Drift", "Dữ liệu thay đổi theo thời gian so với lúc huấn luyện"], ["ECE", "Expected Calibration Error, sai lệch giữa xác suất dự đoán và tỷ lệ thực tế"],
  ["EMBER", "Bộ dữ liệu đặc trưng tĩnh của tệp PE do Elastic công bố"], ["F1", "Trung bình điều hòa của Precision và Recall"],
  ["FPR", "False Positive Rate, tỷ lệ tệp lành tính bị báo nhầm"], ["LightGBM", "Thư viện cây quyết định tăng cường"],
  ["L-moments", "Các thống kê mô tả hình dạng của một phân phối"], ["PE", "Portable Executable, định dạng tệp thực thi của Windows"],
  ["PSI", "Population Stability Index, chỉ số ổn định phân phối"], ["Seed", "Số khởi tạo ngẫu nhiên của một lần chạy"],
  ["SHAP", "Phương pháp tính đóng góp của từng đặc trưng vào dự đoán"], ["TPR", "True Positive Rate, tỷ lệ mã độc bị phát hiện, cùng nghĩa với Recall"],
  ["R1, R2, R3, R4", "Bốn cấu hình huấn luyện, xem Bảng 3.4"], ["TN", "Thí nghiệm"]];
const front = [title("MỤC LỤC"), new TableOfContents("Mục lục", { hyperlink: true, headingStyleRange: "1-2" }),
  title("DANH MỤC TỪ VIẾT TẮT VÀ THUẬT NGỮ", true), ...L.table("", ["Từ viết tắt", "Ý nghĩa"], abbr, [2, 7], { size: 23 }).slice(1)];
const body = [...A.part1(), ...A.part2(), ...A.part3(D), ...B.part4(D), ...B.part5(D), ...B.part6(D), ...B.part7()];
const page = { size: { width: L.PAGE_W, height: L.PAGE_H }, margin: L.MARGIN };
const cfg = JSON.parse(JSON.stringify(L.numberingConfig)); cfg.config[0].levels[1].text = "-";
const doc = new Document({ creator: "Huỳnh Bảo Trân", title: "DT081 - Báo cáo cuối kỳ", styles: { ...L.styles, paragraphStyles: [...L.styles.paragraphStyles, ...["TOC1", "TOC2"].map((id, i) => ({ id, name: `toc ${i + 1}`, basedOn: "Normal", next: "Normal",
    run: { font: L.FONT, size: 24 }, paragraph: { spacing: { before: 0, after: 30 }, indent: { left: 260 * i }, tabStops: [{ type: TabStopType.RIGHT, position: L.TEXT_W, leader: "dot" }] } }))] }, numbering: cfg,
  sections: [{ properties: { page }, children: cover },
    { properties: { page: { ...page, pageNumbers: { start: 1 } } }, children: [...front, ...body],
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: L.FONT, size: 22 })] })] }) } }] });
Packer.toBuffer(doc).then(b => { const o = path.join(ROOT, "report", "DT081_BaoCao_CuoiKy_7Phan.docx"); fs.writeFileSync(o, b); console.log("Da ghi", o); });
