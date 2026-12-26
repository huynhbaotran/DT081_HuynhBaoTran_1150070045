// Ham dung chung cho bao cao v2 (7 phan)
const L = require("./lib");
const { Paragraph, TextRun, HeadingLevel, AlignmentType } = require("docx");
const fmt = (x, d = 3) => Number(x).toFixed(d).replace(".", ",");
const pct = (x, d = 1) => (100 * x).toFixed(d).replace(".", ",") + "%";
const int = (x) => String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
const ms = (m, d = 4) => `${fmt(m.mean, d)} ± ${fmt(m.std, d)}`;
const pms = (m, d = 1) => `${fmt(100 * m.mean, d)} ± ${fmt(100 * m.std, d)}`;
const H1 = (text) => {
  L.H1(text); // tang so phan, dat lai so bang va hinh
  H1.n += 1;
  return new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
    children: [new TextRun({ text: `PHẦN ${H1.n}. ${text.toUpperCase()}`, font: L.FONT })] });
};
H1.n = 0;
const formula = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 120, line: L.LINE },
  children: [new TextRun({ text: t, italics: true, font: L.FONT, size: L.SIZE })] });
// Bang ngan khong bi cat qua hai trang
const table = (cap, head, rows, w, opt = {}) => L.table(cap, head, rows, w, { keepTogether: rows.length <= 13 && cap !== "Tóm tắt 10 nghiên cứu liên quan", ...opt });
module.exports = { ...L, table, H1, formula, fmt, pct, int, ms, pms, C: AlignmentType.CENTER };
