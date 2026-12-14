// Dung bao cao cuoi ky DT081: node build_report.js -> ../DT081_BaoCao_CuoiKy.docx
const fs = require("fs");
const path = require("path");
const { Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, TableOfContents,
  PageBreak, BorderStyle, Table, TableRow, TableCell, WidthType } = require("docx");
const L = require("./lib");
const A = require("./content_a");
const B = require("./content_b");

const ROOT = path.resolve(__dirname, "..", "..");
const S = JSON.parse(fs.readFileSync(path.join(ROOT, "artifacts", "report", "summary.json"), "utf8"));
S.env = JSON.parse(fs.readFileSync(path.join(ROOT, "artifacts", "e3_ember_temporal", "environment.json"), "utf8"));
S.psi = JSON.parse(fs.readFileSync(path.join(ROOT, "artifacts", "baseline_v1", "feature_drift_summary.json"), "utf8"));
const FIG = (f) => path.join(ROOT, "artifacts", "report", f);

const { center, P } = L;

function cover() {
  const c = (t, size, opt = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: opt.before || 0, after: opt.after ?? 60, line: 300 },
    children: [new TextRun({ text: t, bold: opt.bold, size, font: L.FONT, color: opt.color })] });
  const info = [["Giảng viên hướng dẫn", "ThS. Phạm Trọng Huynh"], ["Sinh viên thực hiện", "Huỳnh Bảo Trân"],
    ["Mã số sinh viên", "1150070045"], ["Lớp", "11_ĐH_TMĐT"]];
  const noBorder = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
  const nb = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder };
  const tbl = new Table({ width: { size: 7000, type: WidthType.DXA }, columnWidths: [3200, 3800], alignment: AlignmentType.CENTER,
    rows: info.map(([k, v]) => new TableRow({ children: [
      new TableCell({ borders: nb, width: { size: 3200, type: WidthType.DXA }, children: [new Paragraph({ children: [new TextRun({ text: k + ":", size: 26, font: L.FONT })] })] }),
      new TableCell({ borders: nb, width: { size: 3800, type: WidthType.DXA }, children: [new Paragraph({ children: [new TextRun({ text: v, bold: true, size: 26, font: L.FONT })] })] })] })) });
  return [
    c("[CƠ QUAN CHỦ QUẢN – SINH VIÊN ĐIỀN]", 26, { bold: true }),
    c("[TÊN TRƯỜNG – SINH VIÊN ĐIỀN]", 26, { bold: true }),
    c("[TÊN KHOA – SINH VIÊN ĐIỀN]", 26, { bold: true, after: 1400 }),
    c("BÁO CÁO CUỐI KỲ", 36, { bold: true, color: "1F3864", after: 200 }),
    c("MÔN: AN TOÀN BẢO MẬT HỆ THỐNG THÔNG TIN", 28, { bold: true, after: 500 }),
    c("ĐỀ TÀI DT081", 28, { bold: true, after: 120 }),
    c("PHÁT HIỆN MÃ ĐỘC CÓ TÍNH ĐẾN YẾU TỐ THỜI GIAN:", 32, { bold: true, color: "1F3864" }),
    c("KHẮC PHỤC HẠN CHẾ CỦA PHƯƠNG PHÁP AST – L-MOMENTS", 32, { bold: true, color: "1F3864" }),
    c("TRÊN BỘ DỮ LIỆU EMBER 2018", 32, { bold: true, color: "1F3864", after: 1400 }),
    tbl,
    c("TP. Hồ Chí Minh, tháng 12 năm 2026", 26, { before: 2200 }),
  ];
}

function frontMatter() {
  const out = [];
  out.push(new Paragraph({ children: [new PageBreak()] }));
  out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "MỤC LỤC", bold: true, size: 30, font: L.FONT, color: "1F3864" })] }));
  out.push(new TableOfContents("Mục lục", { hyperlink: true, headingStyleRange: "1-3" }));
  out.push(new Paragraph({ children: [new PageBreak()] }));
  out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "DANH MỤC TỪ VIẾT TẮT", bold: true, size: 30, font: L.FONT, color: "1F3864" })] }));
  const abbr = [["AST", "Abstract Syntax Tree – cây cú pháp trừu tượng"], ["AUC", "Area Under the ROC Curve – diện tích dưới đường ROC"],
    ["EMBER", "Elastic Malware Benchmark for Empowering Researchers"], ["FPR / TPR", "Tỷ lệ dương tính giả / tỷ lệ dương tính thật (tỷ lệ phát hiện)"],
    ["GBDT", "Gradient Boosted Decision Trees – cây quyết định tăng cường theo gradient"], ["LR-L1", "Hồi quy Logistic với phạt L1 (Lasso)"],
    ["PE", "Portable Executable – định dạng tệp thực thi của Windows (.exe, .dll)"], ["PSI", "Population Stability Index – chỉ số ổn định phân phối"],
    ["SHAP", "SHapley Additive exPlanations – giải thích đóng góp của đặc trưng"], ["TN", "Thí nghiệm"],
    ["R1–R4", "Bốn cấu hình huấn luyện: baseline theo thời gian, chia ngẫu nhiên, cộng dồn, cửa sổ trượt"]];
  out.push(...L.table("Từ viết tắt", ["Viết tắt", "Ý nghĩa"], abbr, [1.6, 7], { size: 22 }).slice(1));
  return out;
}

function references() {
  const out = [...L.H1plain("Chương 7. Tài liệu tham khảo")];
  const refs = [
    "Arp, D., Quiring, E., Pendlebury, F., Warnecke, A., Pierazzi, F., Wressnegger, C., Cavallaro, L., & Rieck, K. (2024). Pitfalls in machine learning for computer security. *Communications of the ACM, 67*(11), 104–112. [https://doi.org/10.1145/3643456](https://doi.org/10.1145/3643456)",
    "Barbero, F., Pendlebury, F., Pierazzi, F., & Cavallaro, L. (2022). Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift. In *2022 IEEE Symposium on Security and Privacy (SP)* (pp. 805–823). IEEE. [https://doi.org/10.1109/SP46214.2022.9833659](https://doi.org/10.1109/SP46214.2022.9833659)",
    "Brandes, U. (2001). A faster algorithm for betweenness centrality. *The Journal of Mathematical Sociology, 25*(2), 163–177. [https://doi.org/10.1080/0022250X.2001.9990249](https://doi.org/10.1080/0022250X.2001.9990249)",
    "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. [https://doi.org/10.1613/jair.953](https://doi.org/10.1613/jair.953)",
    "Galen, C., & Steele, R. (2020). Evaluating performance maintenance and deterioration over time of machine learning-based malware detection models on the EMBER PE dataset. In *2020 Seventh International Conference on Social Networks Analysis, Management and Security (SNAMS)* (pp. 1–7). IEEE. [https://doi.org/10.1109/SNAMS52053.2020.9336538](https://doi.org/10.1109/SNAMS52053.2020.9336538)",
    "Galen, C., & Steele, R. (2021). Empirical measurement of performance maintenance of gradient boosted decision tree models for malware detection. In *2021 International Conference on Artificial Intelligence in Information and Communication (ICAIIC)* (pp. 193–198). IEEE. [https://doi.org/10.1109/ICAIIC51459.2021.9415220](https://doi.org/10.1109/ICAIIC51459.2021.9415220)",
    "Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys, 46*(4), 1–37. [https://doi.org/10.1145/2523813](https://doi.org/10.1145/2523813)",
    "Hendler, D., Kels, S., & Rubin, A. (2018). Detecting malicious PowerShell commands using deep neural networks. In *Proceedings of the 2018 Asia Conference on Computer and Communications Security (ASIACCS '18)* (pp. 187–197). ACM. [https://doi.org/10.1145/3196494.3196511](https://doi.org/10.1145/3196494.3196511)",
    "Hendler, D., Kels, S., & Rubin, A. (2020). AMSI-based detection of malicious PowerShell code using contextual embeddings. In *Proceedings of the 15th ACM Asia Conference on Computer and Communications Security (ASIA CCS '20)* (pp. 679–693). ACM. [https://doi.org/10.1145/3320269.3384742](https://doi.org/10.1145/3320269.3384742)",
    "Hosking, J. R. M. (1990). L-moments: Analysis and estimation of distributions using linear combinations of order statistics. *Journal of the Royal Statistical Society: Series B (Methodological), 52*(1), 105–124. [https://doi.org/10.1111/j.2517-6161.1990.tb01775.x](https://doi.org/10.1111/j.2517-6161.1990.tb01775.x)",
    "Kinable, J., & Kostakis, O. (2011). Malware classification based on call graph clustering. *Journal in Computer Virology, 7*(4), 233–245. [https://doi.org/10.1007/s11416-011-0151-y](https://doi.org/10.1007/s11416-011-0151-y)",
    "Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56–67. [https://doi.org/10.1038/s42256-019-0138-9](https://doi.org/10.1038/s42256-019-0138-9)",
    "Rose, A. J., Schubert Kabban, C. M., Graham, S. R., Henry, W. C., & Rondeau, C. M. (2025). Malware classification through Abstract Syntax Trees and L-moments. *Computers & Security, 148*, 104082. [https://doi.org/10.1016/j.cose.2024.104082](https://doi.org/10.1016/j.cose.2024.104082)",
    "Rusak, G., Al-Dujaili, A., & O'Reilly, U.-M. (2018). AST-based deep learning for detecting malicious PowerShell. In *Proceedings of the 2018 ACM SIGSAC Conference on Computer and Communications Security (CCS '18)* (pp. 2276–2278). ACM. [https://doi.org/10.1145/3243734.3278496](https://doi.org/10.1145/3243734.3278496)",
    "Saxe, J., & Berlin, K. (2015). Deep neural network based malware detection using two dimensional binary program features. In *2015 10th International Conference on Malicious and Unwanted Software (MALWARE)* (pp. 11–20). IEEE. [https://doi.org/10.1109/MALWARE.2015.7413680](https://doi.org/10.1109/MALWARE.2015.7413680)",
    "Tsai, M.-H., Lin, C.-C., He, Z.-G., Yang, W.-C., & Lei, C.-L. (2023). PowerDP: De-obfuscating and profiling malicious PowerShell commands with multi-label classifiers. *IEEE Access, 11*, 256–270. [https://doi.org/10.1109/ACCESS.2022.3232505](https://doi.org/10.1109/ACCESS.2022.3232505)",
    "Ucci, D., Aniello, L., & Baldoni, R. (2019). Survey of machine learning techniques for malware analysis. *Computers & Security, 81*, 123–147. [https://doi.org/10.1016/j.cose.2018.11.001](https://doi.org/10.1016/j.cose.2018.11.001)",
    "Yang, L., Ciptadi, A., Laziuk, I., Ahmadzadeh, A., & Wang, G. (2021). BODMAS: An open dataset for learning based temporal analysis of PE malware. In *2021 IEEE Security and Privacy Workshops (SPW)* (pp. 78–84). IEEE. [https://doi.org/10.1109/SPW53761.2021.00020](https://doi.org/10.1109/SPW53761.2021.00020)",
  ];
  refs.forEach((r, i) => out.push(new Paragraph({ children: L.runs(`[${i + 1}] ` + r, { size: 24 }), alignment: AlignmentType.LEFT,
    spacing: { after: 100, line: 276 }, indent: { left: 567, hanging: 567 } })));
  out.push(P("**Nguồn dữ liệu và mã nguồn:** EMBER – Elastic Malware Benchmark for Empowering Researchers, [https://github.com/elastic/ember](https://github.com/elastic/ember) (tệp `ember_dataset_2018_2.tar.bz2`, truy cập 08/10/2026).", { noIndent: true }));
  return out;
}

async function main() {
  const body = [
    ...A.chapter1(S, FIG), ...A.chapter2(S), ...A.chapter3(S, FIG), ...A.chapter4(S), ...B.chapter4tail(S),
    ...B.chapter5(S, FIG), ...B.chapter6(S), ...references(), ...B.appendix(S, FIG),
  ];
  const doc = new Document({
    creator: "Huỳnh Bảo Trân", title: "DT081 – Báo cáo cuối kỳ", description: "Phát hiện mã độc có tính đến thời gian trên EMBER 2018",
    styles: L.styles, numbering: L.numberingConfig, features: { updateFields: true },
    sections: [
      { properties: { page: { size: { width: L.PAGE_W, height: L.PAGE_H }, margin: L.MARGIN } }, children: cover() },
      { properties: { page: { size: { width: L.PAGE_W, height: L.PAGE_H }, margin: L.MARGIN, pageNumbers: { start: 1 } } },
        footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
          children: [new TextRun({ children: [PageNumber.CURRENT], font: L.FONT, size: 22 })] })] }) },
        children: [...frontMatter().slice(1), ...body] },
    ],
  });
  const buf = await Packer.toBuffer(doc);
  const out = path.join(ROOT, "report", "DT081_BaoCao_CuoiKy.docx");
  fs.writeFileSync(out, buf);
  console.log("Da ghi", out);
}
main();
