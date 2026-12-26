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
OUT = ROOT / "report" / "DT081_Slide_CuoiKy_v2.pptx"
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

    # ===== 1. Mo dau phan cuoi ky =====
    s = new_slide(prs, blank); added += 1
    text(s, 100, 230, 1240, 110, "PHÁT TRIỂN CUỐI KỲ", size=66, color=BLUE, font=HEAD, bold=True, align=PP_ALIGN.CENTER)
    text(s, 150, 350, 1140, 100, "Khắc phục 3 hạn chế của bài báo bằng bộ dữ liệu EMBER 2018", size=30, align=PP_ALIGN.CENTER)
    for i, t in enumerate(["Phân tích chậm", "Chia dữ liệu ngẫu nhiên\n(\"biết trước đề\")", "Đối tượng nghiên cứu hẹp"]):
        card(s, 120 + i * 410, 520, 380, 130)
        text(s, 130 + i * 410, 530, 360, 110, [f"**Hạn chế {i + 1}**"] + t.split("\n"), size=22, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, after=2)

    # ===== 2. Han che -> cach giai quyet =====
    s = new_slide(prs, blank); added += 1
    title(s, "Hạn chế và cách giải quyết")
    table(s, 69, 150, 1302, [
        ["Hạn chế của bài báo", "Đề tài làm gì?"],
        ["1. Phân tích chậm: ~40 giây/mẫu, có mẫu hơn 2 giờ", "Dùng đặc trưng có sẵn của tệp + mô hình LightGBM → đo lại thời gian từng bước"],
        ["2. Chia ngẫu nhiên: dữ liệu kiểm tra lẫn cùng thời điểm với dữ liệu học → \"biết trước đề\"", "Chia theo tháng: học dữ liệu cũ, kiểm tra dữ liệu mới hơn; so sánh trực tiếp hai cách chia"],
        ["3. Chỉ 7.014 script PowerShell, dữ liệu không công khai", "Mở rộng sang 750.000 tệp chương trình Windows (.exe, .dll), dữ liệu công khai"],
        ["Bổ sung: mô hình không tự thích nghi", "Thử cập nhật mô hình bằng dữ liệu mới và kiểm định thống kê"],
    ], [1, 1.15], size=22, row_h=105)

    # ===== 3. Du lieu =====
    s = new_slide(prs, blank); added += 1
    title(s, "Dữ liệu: EMBER 2018")
    for i, (big, lab, col) in enumerate([("750.000", "tệp có nhãn\n(lành tính / độc hại)", BLUE), ("2.381", "đặc trưng / tệp\n(kích thước, thư viện dùng...)", BLUE),
                                        ("12 tháng", "01 → 12/2018", BLUE), ("0", "tệp trùng nhau\ngiữa các tập", GREEN)]):
        stat(s, 69 + i * 330, 135, 305, big, lab, color=col, big_size=44)
    table(s, 69, 340, 1302, [
        ["Tập", "Thời gian", "Số mẫu", "Dùng để"],
        ["Train (học)", "01–06/2018", "303.971", "Huấn luyện mô hình"],
        ["Validation (thẩm định)", "07–08/2018", "96.846", "Chọn ngưỡng cảnh báo"],
        ["Drift (dữ liệu mới)", "09–10/2018", "149.183", "Kiểm tra sau 3–4 tháng"],
        ["Test (kiểm tra cuối)", "11–12/2018", "200.000", "Kiểm tra sau 5–6 tháng"],
    ], [1.4, 1, 0.8, 1.5], size=22, row_h=64)
    footnote(s, "Chỉ dùng đặc trưng đã trích sẵn do EMBER công bố – không tải, không mở, không chạy tệp mã độc.", y=680)

    # ===== 4. Thuat ngu =====
    s = new_slide(prs, blank); added += 1
    title(s, "Thuật ngữ sử dụng")
    table(s, 69, 130, 1302, [
        ["Thuật ngữ", "Ý nghĩa dễ hiểu"],
        ["TPR (tỷ lệ phát hiện)", "Trong 100 mã độc, mô hình bắt được bao nhiêu"],
        ["FPR (tỷ lệ báo nhầm)", "Trong 100 tệp sạch, mô hình báo nhầm bao nhiêu là mã độc"],
        ["TPR @ FPR 1%", "Tỷ lệ bắt được mã độc khi chỉ cho phép báo nhầm 1% tệp sạch – chỉ số chính"],
        ["AUC", "Điểm 0–1 cho khả năng xếp mã độc cao hơn tệp sạch; càng gần 1 càng tốt"],
        ["Ngưỡng", "Mức điểm mà từ đó mô hình kết luận \"là mã độc\""],
        ["Concept drift (trôi dữ liệu)", "Mã độc thay đổi theo thời gian khiến mô hình cũ kém dần"],
        ["LightGBM", "Thuật toán học máy gồm nhiều cây quyết định, nhanh và chính xác"],
        ["PSI / SHAP", "PSI: đo đặc trưng thay đổi bao nhiêu; SHAP: đo đặc trưng ảnh hưởng quyết định bao nhiêu"],
        ["Khoảng tin cậy 95%", "Khoảng giá trị đáng tin; nếu không chứa 0 thì chênh lệch là thật, không phải ngẫu nhiên"],
    ], [1, 2.3], size=19, row_h=62)

    # ===== 5. Cach lam =====
    s = new_slide(prs, blank); added += 1
    title(s, "Cách thực hiện")
    steps = [("1", "Làm sạch", "Bỏ mẫu chưa có nhãn, kiểm tra trùng lặp"),
             ("2", "Chia theo tháng", "Học tháng cũ, kiểm tra tháng mới"),
             ("3", "Huấn luyện", "LightGBM, chạy 3 lần để lấy trung bình"),
             ("4", "Chọn ngưỡng", "Trên tập validation, rồi giữ nguyên"),
             ("5", "Đánh giá", "Từng tháng, so với chia ngẫu nhiên")]
    for i, (n, h, d) in enumerate(steps):
        x = 69 + i * 262
        card(s, x, 150, 242, 300)
        text(s, x, 165, 242, 80, n, size=54, color=BLUE, font=HEAD, bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 10, 255, 222, 50, f"**{h}**", size=22, align=PP_ALIGN.CENTER)
        text(s, x + 10, 310, 222, 130, d, size=18, align=PP_ALIGN.CENTER)
    table(s, 69, 490, 1302, [
        ["Mô hình", "Học từ dữ liệu", "Mục đích"],
        ["R1 – Gốc", "01–06/2018", "Đo mức suy giảm theo thời gian"],
        ["R2 – Chia ngẫu nhiên", "Trộn ngẫu nhiên 01–10/2018", "Mô phỏng cách làm của bài báo"],
        ["R3 / R4 – Cập nhật", "01–08 (cộng dồn) / 03–08 (cửa sổ trượt)", "Thử cập nhật bằng dữ liệu mới"],
    ], [1, 1.5, 1.5], size=19, row_h=56)

    # ===== 6. KQ1 =====
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 1: chia ngẫu nhiên \"biết trước đề\"")
    table(s, 69, 150, 1302, [
        ["Cách chia dữ liệu", "Kết quả lúc kiểm tra", "Kết quả thật ở tháng 11–12", "Chênh lệch"],
        ["Ngẫu nhiên (như bài báo)", pct(rs_h), pct(rs_t), f"−{100 * (rs_h - rs_t):.1f} điểm".replace(".", ",")],
        ["Theo thời gian (đề tài)", pct(tb_v), pct(tb_t), f"−{100 * (tb_v - tb_t):.1f} điểm".replace(".", ",")],
    ], [1.3, 1, 1.1, 0.8], size=24, row_h=80)
    footnote(s, "Chỉ số: TPR @ FPR 1% (tỷ lệ bắt được mã độc khi chỉ cho phép báo nhầm 1%).", y=400)
    for i, (h, d) in enumerate([("Vì sao lạc quan?", "Chia ngẫu nhiên làm tập kiểm tra chứa mẫu \"anh em\" cùng đợt với tập học → mô hình như được xem trước đề."),
                               ("Ý nghĩa", "Kết quả của bài báo gốc nên hiểu là mức tốt nhất có thể, chưa phải hiệu năng khi dùng thật.")]):
        card(s, 69 + i * 661, 460, 641, 220)
        text(s, 89 + i * 661, 475, 601, 50, f"**{h}**", size=24, color=BLUE)
        text(s, 89 + i * 661, 530, 601, 140, d, size=21)

    # ===== 7. KQ2 =====
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 2: mô hình kém dần theo thời gian")
    months = ["07", "08", "09", "10", "11", "12"]
    mrow = lambda col, f: [f(R("temporal_baseline", f"month_2018-{m}", col)) for m in months]
    table(s, 69, 140, 1302, [
        ["Tháng (2018)"] + [f"{m}" for m in months],
        ["Tỷ lệ phát hiện (TPR @ FPR 1%)"] + mrow("tpr_at_fpr_0.01", pct),
        ["Báo nhầm thực tế khi giữ ngưỡng 1%"] + mrow("fpr_at_val_thr_0.01", lambda x: pct(x, 2)),
        ["AUC"] + mrow("roc_auc", lambda x: num(x, 3)),
    ], [2.6, 1, 1, 1, 1, 1, 1], size=21, row_h=72)
    stat(s, 69, 470, 420, f"{pct(tb_v)} → {pct(tb_t)}", "Tỷ lệ phát hiện: tháng 7–8 → tháng 11–12", color=RED, big_size=38)
    stat(s, 510, 470, 420, f"1% → {pct(fpr_t, 2)}", "Báo nhầm tăng gấp đôi dù không đổi mô hình", color=RED, big_size=38)
    stat(s, 951, 470, 420, num(R("temporal_baseline", "test", "roc_auc"), 3), "AUC vẫn cao → nhìn AUC thì không thấy suy giảm", big_size=38)

    # ===== 8. KQ3 =====
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 3: cập nhật mô hình giúp tốt hơn")
    rows = [["Mô hình", "Phát hiện tháng 9–10", "Phát hiện tháng 11–12", "Cải thiện so với R1 (tháng 11–12)"]]
    for k, n in [("temporal_baseline", "R1 – Gốc (01–06)"), ("sliding_03_08", "R4 – Cửa sổ trượt (03–08)"), ("cumulative_01_08", "R3 – Cộng dồn (01–08)")]:
        if k == "temporal_baseline":
            imp = "–"
        else:
            d = bt["test"][f"{k}_minus_baseline"]["delta_tpr_at_fpr_0.01"]
            imp = f"+{100 * d['point']:.1f} điểm (CI 95%: {100 * d['ci_low']:.1f} – {100 * d['ci_high']:.1f})".replace(".", ",")
        rows.append([n, pct(R(k, "drift", "tpr_at_fpr_0.01")), pct(R(k, "test", "tpr_at_fpr_0.01")), imp])
    table(s, 69, 150, 1302, rows, [1.4, 1, 1, 1.7], size=22, row_h=80, highlight={2: GREEN, 3: GREEN})
    for i, (h, d) in enumerate([("Có ý nghĩa thống kê", "Khoảng tin cậy 95% đều lớn hơn 0 → cải thiện là thật, không phải may mắn."),
                               ("Dữ liệu mới quan trọng hơn dữ liệu nhiều", "R4 học cùng số lượng mẫu với R1 nhưng mới hơn 2 tháng, vẫn tốt hơn rõ rệt."),
                               ("Đề xuất", "Cập nhật mô hình định kỳ (hằng tháng) thay vì huấn luyện một lần.")]):
        card(s, 69 + i * 444, 500, 414, 220)
        text(s, 89 + i * 444, 515, 374, 60, f"**{h}**", size=22, color=BLUE)
        text(s, 89 + i * 444, 585, 374, 130, d, size=19)

    # ===== 9. KQ4 =====
    er = S["e6_shap_errors_cost"]["errors"]
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 4: vì sao mô hình kém đi?")
    fams = {f["avclass"]: f for f in er["test"]["top_families"]}
    frow = lambda n, note: [n, f"{fams[n]['n_train']:,}".replace(",", "."), f"{fams[n]['n']:,}".replace(",", "."), pct(fams[n]["recall"]), note]
    table(s, 69, 140, 860, [
        ["Họ mã độc", "Mẫu khi học", "Mẫu tháng 11–12", "Bắt được", "Ghi chú"],
        frow("xtrat", "Ít mẫu khi học nhưng vẫn dễ nhận"),
        frow("zbot", "Tăng gấp 10 lần"),
        frow("ramnit", "Lây vào tệp sạch"),
        frow("sality", "Lây vào tệp sạch"),
        frow("ursnif", "Tăng gấp 33 lần"),
    ], [1, 1, 1.1, 0.9, 1.6], size=19, row_h=85, highlight={3: RED, 4: RED})
    stat(s, 960, 140, 410, pct(er["test"]["share_malware_from_new_families"]), "mã độc tháng 11–12 thuộc họ hoàn toàn mới → không phải nguyên nhân chính", big_size=44)
    text(s, 960, 330, 410, 300, ["**Nguyên nhân chính:** các họ đã có nhưng ít mẫu, rồi bùng phát và thay đổi.",
                                 "Họ **lây vào tệp sạch** (ramnit, sality) khiến tệp nhiễm trông giống tệp bình thường → khó phát hiện nhất."], size=19)
    footnote(s, "PSI và SHAP cho thấy đặc trưng thay đổi nhiều nhất chưa chắc là đặc trưng mô hình dựa vào → cần theo dõi cả hai.", y=680)

    # ===== 10. KQ5 =====
    s = new_slide(prs, blank); added += 1
    title(s, "Kết quả 5: thời gian phân tích (hạn chế 1)")
    table(s, 69, 140, 1302, [
        ["Bước xử lý mỗi tệp", "Đề tài", "Bài báo gốc"],
        ["Trích đặc trưng", f"{num(cost['json_parse_ms_per_sample'] + cost['vectorize_ms_per_sample'], 2)} mili-giây", "6–7 giây"],
        ["Phân tích đồ thị", "Không cần", "8–33 giây (lâu nhất 2,4 giờ)"],
        ["Dự đoán", f"{num(cost['predict_ms_per_sample_batch20000'], 3)} mili-giây", "Không nêu"],
        ["**Tổng**", f"**≈ {num(tot_ms, 2)} mili-giây**", "**14–40 giây**"],
        ["Máy tính", "Laptop i5, RAM 7,7 GB", "Ryzen 9, RAM 128 GB"],
    ], [1.2, 1, 1.2], size=22, row_h=66, highlight={4: GREEN})
    e1 = S.get("e1_centrality_speed")
    if e1:
        card(s, 69, 560, 1302, 120)
        text(s, 89, 570, 1262, 100, f"**Bổ sung:** đề xuất cách tính độ đo đồ thị mới cho cây cú pháp (AST) – cho kết quả giống hệt cách cũ của bài báo nhưng nhanh hơn khoảng **{e1['real_ast_total_centrality_s']['speedup']:.0f} lần**.",
             size=20, anchor=MSO_ANCHOR.MIDDLE)
    footnote(s, "Thời gian của đề tài chưa gồm bước đọc tệp .exe gốc (vì lý do an toàn) → so sánh phần học máy.", y=700)

    # ===== 11. Ket luan =====
    s = new_slide(prs, blank); added += 1
    title(s, "Kết luận")
    table(s, 69, 140, 1302, [
        ["Hạn chế", "Kết quả đạt được", "Đánh giá"],
        ["1. Phân tích chậm", f"Dưới 1 mili-giây/tệp so với 14–40 giây/script", "Đã cải thiện"],
        ["2. \"Biết trước đề\"", f"Chỉ ra chia ngẫu nhiên lạc quan {100 * (rs_h - rs_t):.1f} điểm; báo nhầm tăng gấp đôi theo thời gian".replace(".", ","), "Đã cải thiện"],
        ["3. Đối tượng hẹp", "750.000 tệp Windows, dữ liệu công khai, chạy lại được", "Đã cải thiện"],
        ["Bổ sung", "Cập nhật mô hình định kỳ: +5 đến +7 điểm phát hiện", "Đề xuất mới"],
    ], [1, 2.6, 0.8], size=21, row_h=70, highlight={1: GREEN, 2: GREEN, 3: GREEN})
    for i, (h, d) in enumerate([("Giới hạn", "Khác dữ liệu nên không so trực tiếp con số với bài báo; EMBER chỉ có 12 tháng; kết quả tái lập giữa kỳ (96,43%) chưa chính xác do tệp AST bị xuất thiếu."),
                               ("Hướng phát triển", "Tự động cập nhật mô hình khi phát hiện dữ liệu thay đổi; thử trên dữ liệu nhiều năm; áp dụng lại cho PowerShell khi đủ dữ liệu.")]):
        card(s, 69 + i * 661, 520, 641, 200)
        text(s, 89 + i * 661, 532, 601, 50, f"**{h}**", size=22, color=BLUE)
        text(s, 89 + i * 661, 585, 601, 130, d, size=18)

    # ===== 12. Tai lieu tham khao =====
    s = new_slide(prs, blank); added += 1
    title(s, "Tài liệu tham khảo chính")
    refs = [
        "Rose, A. J. et al. (2025). Malware classification through Abstract Syntax Trees and L-moments. Computers & Security, 148. https://doi.org/10.1016/j.cose.2024.104082",
        "Barbero, F. et al. (2022). Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift. IEEE S&P. https://doi.org/10.1109/SP46214.2022.9833659",
        "Arp, D. et al. (2024). Pitfalls in machine learning for computer security. Communications of the ACM, 67(11). https://doi.org/10.1145/3643456",
        "Yang, L. et al. (2021). BODMAS: An open dataset for learning based temporal analysis of PE malware. IEEE SPW. https://doi.org/10.1109/SPW53761.2021.00020",
        "Galen, C. & Steele, R. (2020). Evaluating performance maintenance and deterioration over time of ML-based malware detection models on the EMBER PE dataset. SNAMS. https://doi.org/10.1109/SNAMS52053.2020.9336538",
        "Lundberg, S. M. et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2. https://doi.org/10.1038/s42256-019-0138-9",
    ]
    text(s, 69, 130, 1302, 640, refs, size=20, after=14)

    move_before_last(prs, added)
    prs.save(str(OUT))
    print("Da ghi", OUT, "-", len(prs.slides), "slide (goc", n0, ")")


if __name__ == "__main__":
    main()
