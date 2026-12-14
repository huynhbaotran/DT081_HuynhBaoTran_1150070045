"""Tao slide cuoi ky: giu nguyen 9 slide dau cua file giua ky, them slide phuong phap + ket qua
truoc slide "Cam on". File goc KHONG bi sua; ket qua ghi ra report/DT081_Slide_CuoiKy.pptx.

Chay: .venv\\Scripts\\python report\\build\\build_slides.py <duong_dan_pptx_giua_ky>
"""
import copy
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Pt
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1])
OUT = ROOT / "report" / "DT081_Slide_CuoiKy.pptx"
FIG = ROOT / "artifacts" / "report"
S = json.loads((FIG / "summary.json").read_text(encoding="utf-8"))

BLUE = RGBColor(0x18, 0x00, 0xAD)
GRAY = RGBColor(0x3B, 0x3A, 0x3A)
MUTED = RGBColor(0x6B, 0x6B, 0x6B)
BG = RGBColor(0xFB, 0xFB, 0xF9)
CARD = RGBColor(0xEE, 0xF1, 0xFA)
RED = RGBColor(0xC0, 0x1E, 0x2E)
GREEN = RGBColor(0x1E, 0x7B, 0x3A)
HEAD, BODY = "Montserrat Bold", "Montserrat"


def pt(x):
    return Pt(x)


# ---------- so lieu ----------
def R(run, set_, col):
    r = next(x for x in S["runs_mean_std"] if x["run"] == run and x["set"] == set_)
    return r[f"{col}_mean"]


def pct(x, d=1):
    return f"{100 * x:.{d}f}%".replace(".", ",")


def num(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


# ---------- helpers ----------
def text(slide, x, y, w, h, runs, size=24, color=GRAY, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.15, after=6):
    """runs: str | list[str] (moi phan tu 1 doan). Ho tro **dam** trong doan."""
    tb = slide.shapes.add_textbox(pt(x), pt(y), pt(w), pt(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = pt(4)
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = pt(after)
        parts = para.split("**")
        for j, part in enumerate(parts):
            if not part:
                continue
            r = p.add_run()
            r.text = part
            f = r.font
            is_b = bold or j % 2 == 1
            f.name = HEAD if (is_b and font == BODY and not bold) else font
            f.bold = is_b
            f.size = pt(size)
            f.color.rgb = color
    return tb


def title(slide, t, x=81, y=40, w=1280, align=PP_ALIGN.LEFT):
    return text(slide, x, y, w, 70, t, size=44, color=BLUE, font=HEAD, bold=True, align=align)


def picture(slide, file, x, y, w=None, h=None):
    im = Image.open(file)
    ar = im.height / im.width
    if w and h:  # vua khung, giu ty le
        if w * ar > h:
            w = h / ar
        else:
            h = w * ar
    elif w:
        h = w * ar
    else:
        w = h / ar
    return slide.shapes.add_picture(str(file), pt(x), pt(y), pt(w), pt(h))


def card(slide, x, y, w, h, fill=CARD):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, pt(x), pt(y), pt(w), pt(h))
    s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def stat(slide, x, y, w, big, label, color=BLUE, big_size=54):
    card(slide, x, y, w, 170)
    text(slide, x + 10, y + 18, w - 20, 80, big, size=big_size, color=color, font=HEAD, bold=True, align=PP_ALIGN.CENTER)
    text(slide, x + 14, y + 100, w - 28, 66, label, size=18, color=GRAY, align=PP_ALIGN.CENTER, spacing=1.05)


def table(slide, x, y, w, rows, col_w, size=20, row_h=46, first_col=True, highlight=None):
    nr, nc = len(rows), len(rows[0])
    shp = slide.shapes.add_table(nr, nc, pt(x), pt(y), pt(w), pt(row_h * nr))
    tb = shp.table
    tb.first_row = True
    tb.first_col = first_col
    tot = sum(col_w)
    for j, cw in enumerate(col_w):
        tb.columns[j].width = pt(w * cw / tot)
    for i, row in enumerate(rows):
        tb.rows[i].height = pt(row_h)
        for j, val in enumerate(row):
            c = tb.cell(i, j)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = pt(6)
            c.margin_top = c.margin_bottom = pt(3)
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            parts = str(val).split("**")
            for k, part in enumerate(parts):
                if not part:
                    continue
                r = p.add_run()
                r.text = part
                r.font.size = pt(size)
                r.font.bold = (i == 0) or (j == 0 and first_col) or k % 2 == 1
                if highlight and i in highlight and j > 0:
                    r.font.color.rgb = highlight[i]
                    r.font.bold = True
    return tb


def footnote(slide, t, y=770):
    text(slide, 69, y, 1302, 32, t, size=14, color=MUTED)


def new_slide(prs, blank):
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    return s


def move_before_last(prs, n_new):
    """Chuyen n_new slide vua them len truoc slide cuoi cu (Cam on)."""
    lst = prs.slides._sldIdLst
    ids = list(lst)
    thanks = ids[-n_new - 1]
    lst.remove(thanks)
    lst.append(thanks)


# ---------- build ----------
def main():
    prs = Presentation(str(SRC))
    blank = next(l for l in prs.slide_layouts if l.name == "Blank")
    n0 = len(prs.slides)

    # Bo sung (khong xoa) muc 5 vao slide Noi dung
    agenda = prs.slides[1]
    for sh in agenda.shapes:
        if sh.has_text_frame and "Kế hoạch tiếp theo" in sh.text_frame.text:
            tf = sh.text_frame
            last = tf.paragraphs[-1]
            newp = copy.deepcopy(last._p)
            last._p.addnext(newp)
            p = tf.paragraphs[-1]
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            p.runs[0].text = " Phát triển cuối kỳ và kết quả"
            p.runs[0].font.bold = True
            p.runs[0].font.color.rgb = BLUE
            break

    added = 0
    tb_v = R("temporal_baseline", "validation", "tpr_at_fpr_0.01")
    tb_t = R("temporal_baseline", "test", "tpr_at_fpr_0.01")
    rs_h = R("random_split", "random_holdout", "tpr_at_fpr_0.01")
    rs_t = R("random_split", "test", "tpr_at_fpr_0.01")
    fpr_t = R("temporal_baseline", "test", "fpr_at_val_thr_0.01")
    cost = S["e6_shap_errors_cost"]["cost"]
    tot_ms = cost["json_parse_ms_per_sample"] + cost["vectorize_ms_per_sample"] + cost["predict_ms_per_sample_batch20000"]
    bt = S["bootstrap"]

    # 1. Divider
    s = new_slide(prs, blank); added += 1
    text(s, 100, 250, 1240, 120, "PHÁT TRIỂN CUỐI KỲ", size=66, color=BLUE, font=HEAD, bold=True, align=PP_ALIGN.CENTER)
    text(s, 150, 380, 1140, 140, "Khắc phục 3 hạn chế của bài báo trên bộ dữ liệu EMBER 2018 (750.000 tệp PE Windows)",
         size=30, align=PP_ALIGN.CENTER)
    for i, (t, c) in enumerate([("Thời gian phân tích chậm", RED), ("Chia dữ liệu ngẫu nhiên → \"biết trước đề\"", RED),
                                 ("Đối tượng nghiên cứu hẹp", RED)]):
        card(s, 120 + i * 410, 560, 380, 110)
        text(s, 130 + i * 410, 570, 360, 90, f"**Hạn chế {i + 1}:** {t}", size=20, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # 2. Map han che -> giai phap
    s = new_slide(prs, blank); added += 1
    title(s, "Từ hạn chế đến hướng giải quyết")
    table(s, 69, 140, 1302, [
        ["Hạn chế của bài báo", "Hướng giải quyết của đề tài", "Bằng chứng (thí nghiệm)"],
        ["1. Phân tích chậm: ~40 s/mẫu, tối đa > 2 giờ", "Đặc trưng tĩnh EMBER + LightGBM; thuật toán centrality O(n) cho cây AST", "Đo chi phí từng bước (TN6), so tốc độ O(n) với NetworkX (TN1)"],
        ["2. Chia ngẫu nhiên 80/20, chọn ngưỡng trên tập kiểm thử", "Chia theo tháng xuất hiện; chọn ngưỡng trên validation; so sánh trực tiếp với chia ngẫu nhiên", "R1 vs R2, suy giảm theo tháng, trôi ngưỡng (TN3–4)"],
        ["3. Chỉ 7.014 script PowerShell, dữ liệu không công khai", "Mở rộng sang 750.000 tệp PE, dữ liệu công khai, có checksum", "Kiểm toán dữ liệu (TN0), SHAP + PSI, lỗi theo họ (TN6)"],
        ["Không có cơ chế thích nghi", "Cập nhật mô hình: cộng dồn (R3) và cửa sổ trượt (R4)", "Bootstrap ghép cặp 1.000 lần (TN5)"],
    ], [3.2, 4.2, 3.6], size=19, row_h=110)

    # 3. Du lieu
    s = new_slide(prs, blank); added += 1
    title(s, "Dữ liệu: EMBER 2018")
    st = S["stats"]
    stat(s, 69, 140, 300, "750.000", "mẫu có nhãn, 01–12/2018")
    stat(s, 69, 330, 300, "2.381", "đặc trưng tĩnh / tệp")
    stat(s, 69, 520, 300, "0", "mẫu trùng SHA-256 giữa các tập", color=GREEN)
    picture(s, FIG / "fig_data_months.png", 400, 140, w=970, h=560)
    footnote(s, "Chỉ dùng đặc trưng JSON do EMBER công bố – không tải, không mở, không chạy tệp mã độc. Checksum SHA-256 của gói dữ liệu khớp giá trị công bố.", y=740)

    # 4. Kien truc / phuong phap
    s = new_slide(prs, blank); added += 1
    title(s, "Phương pháp: kiến trúc khung thực nghiệm")
    picture(s, FIG / "fig_architecture.png", 69, 130, w=1302, h=440)
    table(s, 69, 590, 1302, [
        ["Train", "Validation", "Drift", "Test"],
        ["01–06/2018 (303.971)", "07–08/2018 (96.846)", "09–10/2018 (149.183)", "11–12/2018 (200.000)"],
    ], [1, 1, 1, 1], size=20, row_h=48, first_col=False)
    footnote(s, "Mô hình: LightGBM 150 cây, 3 seed. Chỉ số chính: ROC-AUC, TPR @ FPR 0,1% và 1% (tỷ lệ phát hiện khi chỉ cho phép 0,1% / 1% báo nhầm).", y=700)

    # 5. Cau hinh thi nghiem
    s = new_slide(prs, blank); added += 1
    title(s, "Thiết kế thực nghiệm")
    table(s, 69, 140, 1302, [
        ["Cấu hình", "Dữ liệu huấn luyện", "Mục đích"],
        ["R1 – Baseline theo thời gian", "01–06/2018", "Đo suy giảm theo tháng, trôi ngưỡng"],
        ["R2 – Chia ngẫu nhiên (như bài báo)", "Ngẫu nhiên từ 01–10/2018", "Đo mức \"lạc quan\" khi chia ngẫu nhiên"],
        ["R3 – Cộng dồn", "01–08/2018", "Cập nhật bằng toàn bộ dữ liệu mới"],
        ["R4 – Cửa sổ trượt", "03–08/2018", "Cập nhật, giữ kích thước dữ liệu"],
    ], [3.4, 2.8, 4.2], size=21, row_h=62)
    for i, (big, lab) in enumerate([("3 seed", "mỗi cấu hình, báo cáo trung bình ± độ lệch chuẩn"),
                                    ("1.000", "lần bootstrap → khoảng tin cậy 95%, kiểm định ghép cặp"),
                                    ("27", "kiểm thử tự động (pytest) đều đạt")]):
        stat(s, 69 + i * 444, 490, 414, big, lab, big_size=44)

    # 6. KQ hạn chế 2 – random vs temporal
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 1: chia ngẫu nhiên \"biết trước đề\"")
    picture(s, FIG / "fig_random_vs_temporal.png", 69, 125, w=1302, h=440)
    stat(s, 69, 590, 330, pct(rs_h), "Chia ngẫu nhiên: ước lượng lúc đánh giá", big_size=44)
    stat(s, 419, 590, 330, pct(rs_t), "Thực tế ở tháng 11–12", color=RED, big_size=44)
    text(s, 780, 595, 590, 170, [f"TPR @ FPR 1% bị **lạc quan {100 * (rs_h - rs_t):.1f} điểm %** vì tập kiểm thử ngẫu nhiên chứa mẫu \"anh em\" với tập huấn luyện".replace(".", ",", 1),
                                 "→ Kết quả của bài báo gốc nên hiểu là **cận trên** của hiệu năng thực tế"], size=19)

    # 7. KQ suy giam theo thang + troi nguong
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 2: mô hình suy giảm theo thời gian")
    picture(s, FIG / "fig_degradation_monthly.png", 69, 130, w=1302, h=470)
    stat(s, 69, 615, 420, f"{pct(tb_v)} → {pct(tb_t)}", "TPR @ FPR 1%: validation → test", big_size=40)
    stat(s, 510, 615, 420, f"1% → {pct(fpr_t, 2)}", "FPR thực tế khi giữ nguyên ngưỡng (trôi ngưỡng)", color=RED, big_size=40)
    stat(s, 951, 615, 420, num(R("temporal_baseline", "test", "roc_auc"), 3), "ROC-AUC trên test: vẫn cao, che giấu suy giảm", big_size=40)

    # 8. KQ cap nhat mo hinh
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 3: cập nhật mô hình giảm suy giảm")
    picture(s, FIG / "fig_update_variants.png", 69, 125, w=1302, h=440)
    rows = [["So với R1 (điểm %)", "Δ TPR@1% drift", "Δ TPR@1% test"]]
    for k, n in [("sliding_03_08", "R4 cửa sổ trượt"), ("cumulative_01_08", "R3 cộng dồn")]:
        cells = [n]
        for set_ in ("drift", "test"):
            d = bt[set_][f"{k}_minus_baseline"]["delta_tpr_at_fpr_0.01"]
            cells.append(f"{100 * d['point']:+.1f} [{100 * d['ci_low']:+.1f}; {100 * d['ci_high']:+.1f}]".replace(".", ","))
        rows.append(cells)
    table(s, 69, 585, 700, rows, [1.6, 1.8, 1.8], size=17, row_h=55)
    sig = all(bt[st_][f"{k}_minus_baseline"]["delta_tpr_at_fpr_0.01"]["ci_low"] > 0
              for st_ in ("drift", "test") for k in ("sliding_03_08", "cumulative_01_08"))
    text(s, 800, 585, 570, 190, ["[khoảng tin cậy 95%], bootstrap ghép cặp 1.000 lần: " +
                                 ("**cải thiện có ý nghĩa thống kê**" if sig else "một phần chưa có ý nghĩa thống kê"),
                                 "R4 cùng số mẫu với R1 nhưng mới hơn 2 tháng → **cần cập nhật định kỳ**"], size=18)

    # 9. SHAP / ho ma doc
    sh, er = S["e6_shap_errors_cost"]["shap"], S["e6_shap_errors_cost"]["errors"]
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 4: vì sao mô hình suy giảm?")
    picture(s, FIG / "fig_recall_by_family.png", 69, 130, w=1302, h=470)
    stat(s, 69, 615, 420, f"{pct(er['test']['recall_seen_families'])} / {pct(er['test']['recall_new_families'])}",
         "Recall họ đã gặp / họ mới (test)", big_size=38)
    stat(s, 510, 615, 420, pct(er["test"]["share_malware_from_new_families"]), "mã độc trên test thuộc họ mới → không phải nguyên nhân chính", big_size=38)
    stat(s, 951, 615, 420, f"ρ = {num(sh['spearman_psi_vs_importance']['rho'], 2)}", "Tương quan PSI – SHAP: chỉ theo dõi PSI là chưa đủ", big_size=38)

    # 10. Toc do – han che 1
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 5: thời gian phân tích (hạn chế 1)")
    table(s, 69, 140, 760, [
        ["Mỗi mẫu", "Đề tài (EMBER)", "Bài báo gốc"],
        ["Trích / vector hóa đặc trưng", f"{num(cost['json_parse_ms_per_sample'] + cost['vectorize_ms_per_sample'], 2)} ms", "6–7 s"],
        ["Phân tích đồ thị", "Không cần", "8–33 s (tối đa 2,4 giờ)"],
        ["Dự đoán", f"{num(cost['predict_ms_per_sample_batch20000'], 3)} ms", "–"],
        ["**Tổng**", f"**≈ {num(tot_ms, 2)} ms**", "**14–40 s**"],
        ["Phần cứng", "i5, 7,7 GB RAM", "Ryzen 9, 128 GB RAM"],
    ], [2.4, 2, 2.2], size=18, row_h=62)
    if S.get("e1_centrality_speed"):
        picture(s, FIG / "fig_centrality_speed.png", 860, 140, w=510, h=330)
        e1 = S["e1_centrality_speed"]
        text(s, 860, 480, 510, 230, ["**Thuật toán centrality O(n)** trên cây AST: kết quả trùng khớp NetworkX, "
                                     f"nhanh hơn **~{e1['real_ast_total_centrality_s']['speedup']:.0f} lần** trên 137 AST thật",
                                     "→ Khắc phục nút thắt ngay trong phương pháp gốc"], size=18)
    footnote(s, "Chi phí đề tài tính từ đặc trưng JSON (không gồm bước phân tích tệp PE gốc) → so sánh phần học máy, không phải toàn hệ thống.", y=730)

    # 11. Doi chieu & ket luan
    s = new_slide(prs, blank); added += 1
    title(s, "Kết luận")
    table(s, 69, 140, 1302, [
        ["Hạn chế", "Kết quả cuối kỳ", "Đánh giá"],
        ["1. Phân tích chậm", f"≈ {num(tot_ms, 2)} ms/mẫu so với 14–40 s; centrality O(n)", "Đã khắc phục"],
        ["2. \"Biết trước đề\"", f"Đo được mức lạc quan {100 * (rs_h - rs_t):.1f} điểm; phát hiện trôi ngưỡng".replace(".", ","), "Đã khắc phục"],
        ["3. Đối tượng hẹp", "750.000 tệp PE, dữ liệu công khai, tái lập được", "Đã khắc phục"],
        ["Thích nghi theo thời gian", "Cập nhật R3/R4 cải thiện có kiểm định", "Đề xuất mới"],
    ], [2.6, 6, 2], size=20, row_h=72, highlight={1: GREEN, 2: GREEN, 3: GREEN})
    text(s, 69, 530, 1302, 250, [
        "**Giới hạn:** khác dữ liệu nên không so trực tiếp con số với bài báo; chi phí chưa gồm bước phân tích tệp PE gốc; "
        "EMBER chỉ có 12 tháng; khi kiểm tra lại, phần lớn AST tái lập giữa kỳ bị xuất thiếu (chỉ 3 nút) nên kết quả 96,43% chưa phản ánh đúng phương pháp.",
        "**Hướng phát triển:** cập nhật định kỳ kích hoạt bởi PSI/SHAP; đánh giá dữ liệu nhiều năm (BODMAS); áp dụng centrality O(n) cho bộ PowerShell đầy đủ."],
        size=19)

    # 12. Tai lieu tham khao
    s = new_slide(prs, blank); added += 1
    title(s, "Tài liệu tham khảo chính")
    refs = [
        "Rose, A. J. et al. (2025). Malware classification through Abstract Syntax Trees and L-moments. Computers & Security, 148. https://doi.org/10.1016/j.cose.2024.104082",
        "Barbero, F. et al. (2022). Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift. IEEE S&P. https://doi.org/10.1109/SP46214.2022.9833659",
        "Arp, D. et al. (2024). Pitfalls in machine learning for computer security. Communications of the ACM, 67(11). https://doi.org/10.1145/3643456",
        "Yang, L. et al. (2021). BODMAS: An open dataset for learning based temporal analysis of PE malware. IEEE SPW. https://doi.org/10.1109/SPW53761.2021.00020",
        "Galen, C. & Steele, R. (2020). Evaluating performance maintenance and deterioration over time of ML-based malware detection models on the EMBER PE dataset. SNAMS. https://doi.org/10.1109/SNAMS52053.2020.9336538",
        "Lundberg, S. M. et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2. https://doi.org/10.1038/s42256-019-0138-9",
        "Brandes, U. (2001). A faster algorithm for betweenness centrality. J. Mathematical Sociology, 25(2). https://doi.org/10.1080/0022250X.2001.9990249",
    ]
    text(s, 69, 130, 1302, 640, refs, size=20, after=14)

    move_before_last(prs, added)
    prs.save(str(OUT))
    print("Da ghi", OUT, "-", len(prs.slides), "slide (goc", n0, ")")


if __name__ == "__main__":
    main()
