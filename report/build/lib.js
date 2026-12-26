// Thu vien nho dung file Word cho bao cao (docx-js).
const fs = require("fs");
const path = require("path");
const {
  Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, BorderStyle, ShadingType, ImageRun, PageBreak, ExternalHyperlink,
  LevelFormat, TableOfContents, VerticalAlign,
} = require("docx");

const FONT = "Times New Roman";
const SIZE = 26; // 13 pt
const LINE = 312; // 1.3 dong
const PAGE_W = 11906, PAGE_H = 16838; // A4 (DXA)
const MARGIN = { top: 1134, bottom: 1134, left: 1701, right: 1134 }; // 2 / 2 / 3 / 2 cm
const TEXT_W = PAGE_W - MARGIN.left - MARGIN.right; // ~ 9071 DXA

let chapter = 0, tableNo = 0, figNo = 0;

// "**dam**", "*nghieng*" va link [text](url) trong mot chuoi
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)]+\))/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, size: base.size || SIZE, ...base }));
    const tok = m[0];
    if (tok.startsWith("**")) out.push(new TextRun({ text: tok.slice(2, -2), bold: true, font: FONT, size: base.size || SIZE, ...base }));
    else if (tok.startsWith("[")) {
      const mm = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(tok);
      out.push(new ExternalHyperlink({ link: mm[2], children: [new TextRun({ text: mm[1], style: "Hyperlink", font: FONT, size: base.size || SIZE })] }));
    } else out.push(new TextRun({ text: tok.slice(1, -1), italics: true, font: FONT, size: base.size || SIZE, ...base }));
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, size: base.size || SIZE, ...base }));
  return out;
}

const P = (text, opt = {}) => new Paragraph({
  children: runs(text, opt.run || {}),
  alignment: opt.align || AlignmentType.JUSTIFIED,
  spacing: { line: LINE, before: 0, after: opt.after ?? 100 },
  indent: opt.noIndent ? undefined : { firstLine: 567 },
  keepNext: opt.keepNext,
});

const center = (text, opt = {}) => new Paragraph({
  children: runs(text, opt.run || {}), alignment: AlignmentType.CENTER,
  spacing: { line: opt.line || LINE, before: opt.before || 0, after: opt.after ?? 80 },
});

function H1(text) {
  chapter += 1; tableNo = 0; figNo = 0;
  return [new Paragraph({ children: [new PageBreak()] }),
    new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: `CHƯƠNG ${chapter}. ${text.toUpperCase()}`, font: FONT })] })];
}
const H1plain = (text) => [new Paragraph({ children: [new PageBreak()] }),
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: text.toUpperCase(), font: FONT })] })];
const H2 = (num, text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: `${chapter}.${num}. ${text}`, font: FONT })] });
const H3 = (num, text) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: `${chapter}.${num}. ${text}`, font: FONT })] });

const bullet = (text, level = 0) => new Paragraph({
  children: runs(text), numbering: { reference: "bullets", level },
  alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 40 },
});
const numbered = (text, ref = "numbers") => new Paragraph({
  children: runs(text), numbering: { reference: ref, level: 0 },
  alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 40 },
});

const border = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const borders = { top: border, bottom: border, left: border, right: border };

function cell(text, width, opt = {}) {
  return new TableCell({
    borders, width: { size: width, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
    shading: opt.head ? { fill: "D9E2F3", type: ShadingType.CLEAR, color: "auto" } : (opt.fill ? { fill: opt.fill, type: ShadingType.CLEAR, color: "auto" } : undefined),
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: String(text).split("\n").map(line => new Paragraph({
      children: runs(line, { size: opt.size || 22, bold: opt.head }),
      alignment: opt.align || (opt.head ? AlignmentType.CENTER : AlignmentType.LEFT),
      spacing: { line: 264, after: 0 }, keepNext: opt.keepNext,
    })),
  });
}

// widths: ty le (tong bat ky) -> quy ra DXA theo be rong trang
function table(caption, headers, rows, widths, opt = {}) {
  tableNo += 1;
  const total = widths.reduce((a, b) => a + b, 0);
  const w = widths.map(x => Math.floor(x / total * TEXT_W));
  w[w.length - 1] += TEXT_W - w.reduce((a, b) => a + b, 0);
  const align = opt.align || [];
  const tRows = [new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, w[i], { head: true, size: opt.size, keepNext: opt.keepTogether })) })];
  rows.forEach((r, ri) => tRows.push(new TableRow({
    cantSplit: true,
    children: r.map((c, i) => cell(c, w[i], { size: opt.size, align: align[i], keepNext: opt.keepTogether && ri < rows.length - 1, fill: opt.highlightRows && opt.highlightRows.includes(ri) ? "FFF2CC" : undefined })),
  })));
  const cap = new Paragraph({
    children: runs(`**Bảng ${chapter}.${tableNo}.** ${caption}`, { size: 24 }), alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 60, line: 276 }, keepNext: true,
  });
  const t = new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w, rows: tRows });
  const src = opt.source ? [new Paragraph({ children: runs(`*Nguồn: ${opt.source}*`, { size: 22 }), alignment: AlignmentType.RIGHT, spacing: { after: 120 } })] : [new Paragraph({ spacing: { after: 80 }, children: [] })];
  return [cap, t, ...src];
}
const tableRef = () => `Bảng ${chapter}.${tableNo + 1}`;
const figRef = () => `Hình ${chapter}.${figNo + 1}`;

function figure(file, caption, widthCm = 16) {
  figNo += 1;
  const buf = fs.readFileSync(file);
  // doc kich thuoc PNG tu header
  const wpx = buf.readUInt32BE(16), hpx = buf.readUInt32BE(20);
  const wpt = widthCm / 2.54 * 96;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 40 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpt, height: wpt * hpx / wpx },
        altText: { title: caption, description: caption, name: path.basename(file) } })] }),
    new Paragraph({ children: runs(`**Hình ${chapter}.${figNo}.** ${caption}`, { size: 24 }), alignment: AlignmentType.CENTER, spacing: { after: 160, line: 276 } }),
  ];
}

const numberingConfig = {
  config: [
    { reference: "bullets", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1080, hanging: 360 } } } }] },
    ...["numbers", "numbers2", "numbers3", "numbers4", "numbers5"].map(ref => ({ reference: ref, levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] })),
  ],
};

const styles = {
  default: { document: { run: { font: FONT, size: SIZE } } },
  paragraphStyles: [
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 30, bold: true, color: "1F3864" },
      paragraph: { spacing: { before: 120, after: 240 }, alignment: AlignmentType.CENTER, keepNext: true, outlineLevel: 0 } },
    { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 27, bold: true, color: "1F3864" },
      paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } },
    { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 26, bold: true, italics: true },
      paragraph: { spacing: { before: 140, after: 80 }, keepNext: true, outlineLevel: 2 } },
  ],
};

module.exports = { P, center, H1, H1plain, H2, H3, bullet, numbered, table, figure, tableRef, figRef,
  runs, numberingConfig, styles, FONT, SIZE, LINE, PAGE_W, PAGE_H, MARGIN, TEXT_W, TableOfContents, PageBreak };
