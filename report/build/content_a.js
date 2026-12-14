// Chuong 1-4 cua bao cao. S = artifacts/report/summary.json
const L = require("./lib");
const { P, H1, H2, H3, bullet, numbered, table, figure, tableRef, figRef } = L;

const fmt = (x, d = 3) => (x === null || x === undefined || Number.isNaN(x)) ? "–" : Number(x).toFixed(d).replace(".", ",");
const pct = (x, d = 1) => (x === null || x === undefined) ? "–" : (100 * x).toFixed(d).replace(".", ",") + "%";
const int = (x) => Number(x).toLocaleString("vi-VN");

function chapter1(S, FIG) {
  const out = [];
  out.push(...H1("Giới thiệu đề tài"));
  out.push(H2(1, "Bối cảnh"));
  out.push(P("Mã độc (malware) là một trong những mối đe dọa lớn nhất đối với hệ thống thông tin. Các phương pháp phát hiện dựa trên chữ ký (signature) cần có mẫu đã bị phát hiện trước, sau đó mới tạo và phân phối chữ ký, nên luôn đi sau kẻ tấn công. Vì vậy, các phương pháp **học máy trên đặc trưng tĩnh** (trích từ tệp mà không cần thực thi) được nghiên cứu rộng rãi để phát hiện cả những mẫu chưa từng gặp."));
  out.push(P("Tuy nhiên, mã độc **luôn tiến hóa theo thời gian**: họ mã độc mới xuất hiện, kỹ thuật làm rối (obfuscation) và đóng gói thay đổi, còn phần mềm lành tính cũng được cập nhật. Hiện tượng phân phối dữ liệu thay đổi theo thời gian này được gọi là **concept drift** (Gama và cộng sự, 2014). Một mô hình đạt điểm rất cao trong phòng thí nghiệm có thể suy giảm nhanh khi triển khai, nếu cách đánh giá không mô phỏng đúng việc \"học từ quá khứ để dự đoán tương lai\" (Arp và cộng sự, 2024)."));
  out.push(P("Đề tài DT081 xuất phát từ bài báo Q1 của Rose và cộng sự (2025) trên tạp chí *Computers & Security*, đề xuất phân loại mã độc PowerShell bằng cây cú pháp trừu tượng (AST) kết hợp thống kê L-moments. Ở giai đoạn giữa kỳ, nhóm đã phân tích và tái lập pipeline của bài báo. Báo cáo cuối kỳ này tập trung **khắc phục ba hạn chế cốt lõi** đã chỉ ra, bằng một khung thực nghiệm trên bộ dữ liệu công khai EMBER 2018 với khoảng 750 nghìn tệp thực thi Windows (PE)."));

  out.push(H2(2, "Vấn đề nghiên cứu"));
  out.push(P("Pipeline của Rose và cộng sự (2025) gồm bốn bước: (1) phân tích cú pháp script PowerShell thành AST và lưu dạng XML; (2) chuyển AST thành đồ thị vô hướng; (3) tính ba độ đo trung tâm (degree, closeness, betweenness) cho từng nút, rồi tóm tắt mỗi phân phối bằng bốn L-moments (λ1, λ2, τ3, τ4); (4) đưa 13 đặc trưng (12 L-moments và số nút) vào Hồi quy Logistic có phạt L1. Trên 7.014 script (5.085 độc hại, 1.929 lành tính), mô hình đạt AUC 0,84; tại ngưỡng Youden 0,67 đạt Accuracy 0,74, Precision 0,96, Recall 0,67 và F1 0,79, so với Recall 0,20 của Microsoft Defender trên cùng tập kiểm thử."));
  out.push(P("Khi phân tích kỹ bài báo, đề tài xác định ba hạn chế chính (được trình bày ở giữa kỳ):"));
  out.push(bullet("**Chi phí tính toán lớn.** Theo Bảng 8 và 9 của bài báo, tổng thời gian xử lý trung bình là 14,29 giây cho mỗi script lành tính và 40,26 giây cho mỗi script độc hại; mẫu chậm nhất mất 8.689 giây (khoảng 2,4 giờ), trong đó bước phân tích mạng chiếm phần lớn (trung bình 32,57 giây). Nguyên nhân là betweenness và closeness được tính bằng thuật toán tổng quát cho mọi đồ thị (Brandes, 2001), độ phức tạp O(n·m)."));
  out.push(bullet("**Chia dữ liệu ngẫu nhiên, dễ \"biết trước đề\".** Bài báo chia phân tầng ngẫu nhiên 80/20, không xét thời điểm xuất hiện của mẫu. Bảng 5–7 cho thấy cùng một script có cả bản gốc lẫn bản đã làm rối; với cách chia ngẫu nhiên, các biến thể này có thể nằm ở cả tập huấn luyện và tập kiểm thử. Ngoài ra, ngưỡng Youden và ngưỡng theo hàm chi phí được báo cáo trực tiếp trên tập kiểm thử."));
  out.push(bullet("**Đối tượng nghiên cứu hẹp.** Phương pháp chỉ được đánh giá trên script PowerShell, với dữ liệu chỉ cung cấp theo yêu cầu (*available on request*). Phần hướng phát triển của bài báo cũng nêu nhu cầu mở rộng sang \"bất kỳ tệp nhị phân, script hoặc thư viện nào\"."));

  out.push(H2(3, "Khảo sát nghiên cứu liên quan"));
  out.push(P(`Đề tài khảo sát 14 bài báo khoa học đã qua phản biện (không dùng bản tiền ấn phẩm arXiv). Mọi DOI đều được đối chiếu với cơ sở dữ liệu Crossref ngày 14/12/2026. Các nghiên cứu được chia thành ba nhóm: (i) phát hiện mã độc PowerShell và dựa trên AST; (ii) phát hiện mã độc PE bằng đặc trưng tĩnh và đồ thị; (iii) concept drift và đánh giá theo thời gian. ${tableRef()} tóm tắt phương pháp và kết quả chính.`));
  const lit = [
    ["Rose và cs. (2025)\nComput. Secur.", "AST PowerShell → đồ thị → L-moments của 3 độ đo trung tâm → LR-L1", "7.014 script; AUC 0,84; F1 0,79; Recall 0,67 so với 0,20 của Defender", "10.1016/j.cose.2024.104082"],
    ["Hendler và cs. (2018)\nASIACCS", "So sánh bộ phát hiện NLP và CNN mức ký tự trên lệnh PowerShell", "Ensemble NLP + CNN tốt nhất; CNN bắt được lệnh bị làm rối; recall cao ở FPR rất thấp", "10.1145/3196494.3196511"],
    ["Hendler và cs. (2020)\nASIA CCS", "Contextual embedding tiền huấn luyện trên mã thu từ AMSI", "TPR gần 90% tại FPR < 0,1%", "10.1145/3320269.3384742"],
    ["Rusak và cs. (2018)\nCCS (poster)", "Học embedding cho nút AST PowerShell, phân loại theo họ", "Kết quả sơ bộ, xác nhận AST là biểu diễn hữu ích", "10.1145/3243734.3278496"],
    ["Tsai và cs. (2023)\nIEEE Access", "PowerDP: nhận diện kiểu làm rối, giải làm rối bằng regex, phân loại hành vi bằng đặc trưng AST", "Phân loại làm rối 99,82%; giải làm rối 98,11%; phân loại hành vi 98,53%", "10.1109/ACCESS.2022.3232505"],
    ["Saxe & Berlin (2015)\nMALWARE", "Mạng nơ-ron sâu trên đặc trưng tĩnh 2 chiều của tệp PE", "Phát hiện 95% tại FPR 0,1% trên hơn 400 nghìn tệp", "10.1109/MALWARE.2015.7413680"],
    ["Kinable & Kostakis (2011)\nJ. Comput. Virol.", "Đồ thị lời gọi hàm, khoảng cách chỉnh sửa đồ thị xấp xỉ, phân cụm", "Phân cụm khớp với nhãn họ do chuyên gia gán", "10.1007/s11416-011-0151-y"],
    ["Ucci và cs. (2019)\nComput. Secur.", "Khảo sát học máy cho phân tích mã độc: mục tiêu, đặc trưng, thuật toán", "Chỉ ra vấn đề về dữ liệu và đánh đổi chi phí – độ chính xác", "10.1016/j.cose.2018.11.001"],
    ["Galen & Steele (2020)\nSNAMS", "Huấn luyện nhiều mô hình trên EMBER theo thứ tự thời gian", "Khả năng duy trì hiệu năng khác nhau nhiều giữa các mô hình", "10.1109/SNAMS52053.2020.9336538"],
    ["Galen & Steele (2021)\nICAIIC", "Đo duy trì hiệu năng của cây tăng cường (GBDT) theo thời gian", "GBDT tốt nhất và duy trì hiệu năng tốt hơn các mô hình khác", "10.1109/ICAIIC51459.2021.9415220"],
    ["Yang và cs. (2021)\nIEEE SPW", "Bộ dữ liệu BODMAS có mốc thời gian và nhãn họ", "57.293 mã độc, 77.142 lành tính, 581 họ; phân tích drift sơ bộ", "10.1109/SPW53761.2021.00020"],
    ["Barbero và cs. (2022)\nIEEE S&P", "TRANSCENDENT: từ chối mẫu dễ sai dựa trên conformal evaluation", "Vượt các phương pháp trước trên dữ liệu 5 năm loại bỏ thiên lệch", "10.1109/SP46214.2022.9833659"],
    ["Gama và cs. (2014)\nACM CSUR", "Tổng quan concept drift: định nghĩa, chiến lược thích nghi, đánh giá", "Khung phân loại các chiến lược cập nhật mô hình", "10.1145/2523813"],
    ["Arp và cs. (2024)\nCommun. ACM", "Khảo sát 30 bài báo bảo mật hàng đầu về sai lầm khi dùng học máy", "Thiên lệch thời gian và lấy mẫu phổ biến, dẫn đến kết quả thiếu thực tế", "10.1145/3643456"],
  ];
  out.push(...table("Tóm tắt các nghiên cứu liên quan đã khảo sát", ["Nghiên cứu", "Phương pháp", "Kết quả chính", "DOI"],
    lit.map(r => [r[0], r[1], r[2], `[${r[3]}](https://doi.org/${r[3]})`]), [2.1, 3.2, 3.2, 2.3], { size: 19 }));

  out.push(H3("3.1", "Phát hiện mã độc PowerShell dựa trên AST"));
  out.push(P("Hendler và cộng sự (2018) là một trong những nghiên cứu đầu tiên dùng học sâu cho lệnh PowerShell. Họ cho thấy kết hợp mô hình xử lý ngôn ngữ tự nhiên với CNN mức ký tự giúp phát hiện cả lệnh đã bị làm rối. Hendler và cộng sự (2020) tiếp tục dùng mã do giao diện AMSI của Windows thu được, kèm embedding tiền huấn luyện, đạt TPR gần 90% với FPR dưới 0,1%. Rusak và cộng sự (2018) đề xuất học biểu diễn trực tiếp trên nút AST. Tsai và cộng sự (2023, PowerDP) kết hợp giải làm rối với đặc trưng AST để phân loại hành vi. Rose và cộng sự (2025) khác các công trình trên ở chỗ dùng mô hình tuyến tính nhỏ gọn trên 13 đặc trưng thống kê của cấu trúc cây. Cách này dễ giải thích nhưng tốn nhiều chi phí ở bước tính độ đo trung tâm."));
  out.push(H3("3.2", "Phát hiện mã độc PE bằng đặc trưng tĩnh và đồ thị"));
  out.push(P("Với tệp thực thi Windows, Saxe và Berlin (2015) dùng mạng nơ-ron sâu trên đặc trưng tĩnh (histogram byte-entropy, bảng import, metadata header), đạt 95% phát hiện tại FPR 0,1%. Bộ dữ liệu EMBER của Elastic chuẩn hóa nhóm đặc trưng này thành vector 2381 chiều và trở thành chuẩn so sánh phổ biến. Kinable và Kostakis (2011) tiếp cận theo đồ thị lời gọi hàm, gần với ý tưởng đồ thị AST của bài báo gốc. Ucci và cộng sự (2019) hệ thống hóa các hướng này và nhấn mạnh rằng chất lượng dữ liệu cùng chi phí trích xuất đặc trưng là các yếu tố quyết định khi triển khai thực tế."));
  out.push(H3("3.3", "Concept drift và đánh giá theo thời gian"));
  out.push(P("Gama và cộng sự (2014) định nghĩa concept drift là sự thay đổi theo thời gian của quan hệ giữa đặc trưng và nhãn, đồng thời phân loại các chiến lược thích nghi như cửa sổ trượt và huấn luyện lại định kỳ. Trong bảo mật, Arp và cộng sự (2024) cho thấy thiên lệch thời gian (dùng dữ liệu \"tương lai\" để huấn luyện) xuất hiện trong nhiều bài báo hàng đầu và làm kết quả lạc quan quá mức. Barbero và cộng sự (2022) đề xuất từ chối các dự đoán kém tin cậy khi có drift. Yang và cộng sự (2021) công bố BODMAS để phục vụ phân tích theo thời gian. Riêng trên EMBER, Galen và Steele (2020, 2021) đo mức duy trì hiệu năng theo thời gian và nhận thấy cây quyết định tăng cường (GBDT) duy trì tốt hơn các mô hình khác. Đây là cơ sở để đề tài chọn LightGBM."));

  out.push(H2(4, "Khoảng trống nghiên cứu"));
  out.push(P(`Đối chiếu các nghiên cứu trên với bài báo gốc, đề tài xác định khoảng trống và hướng giải quyết như ở ${tableRef()}.`));
  out.push(...table("Khoảng trống nghiên cứu và hướng giải quyết của đề tài",
    ["Hạn chế / khoảng trống", "Bằng chứng", "Hướng giải quyết của đề tài"],
    [["(1) Thời gian phân tích chậm", "Rose và cs.: 40,26 s/script độc hại, tối đa 8.689 s; betweenness O(n·m)", "Đặc trưng tĩnh dạng vector + LightGBM; đo chi phí trên mỗi mẫu; bổ trợ thuật toán centrality O(n) cho cây AST"],
     ["(2) Chia ngẫu nhiên, \"biết trước đề\"", "Chia 80/20 ngẫu nhiên; ngưỡng chọn trên tập kiểm thử; Arp và cs. (2024)", "Chia theo tháng xuất hiện; chọn ngưỡng trên validation; so sánh trực tiếp với chia ngẫu nhiên; đo suy giảm từng tháng"],
     ["(3) Đối tượng hẹp", "Chỉ PowerShell, 7.014 mẫu, dữ liệu không công khai", "Mở rộng sang tệp PE Windows: EMBER 2018 với 750.000 mẫu, 2.170 họ mã độc"],
     ["(4) Thiếu cơ chế ứng phó drift", "Bài báo chỉ đánh giá tĩnh một lần", "PSI + SHAP để phát hiện và giải thích drift; thử cập nhật cộng dồn và cửa sổ trượt, kiểm định bằng bootstrap ghép cặp"]],
    [2.2, 3.2, 4.2], { size: 21 }));
  return out;
}

function chapter2(S) {
  const out = [];
  out.push(...H1("Mục tiêu nghiên cứu"));
  out.push(H2(1, "Mục tiêu tổng quát"));
  out.push(P("Xây dựng và đánh giá một khung thực nghiệm phát hiện mã độc theo đặc trưng tĩnh có **tính đến yếu tố thời gian**. Khung gồm: mô hình nền rõ ràng, chia dữ liệu theo thời gian, báo cáo feature drift và giải thích mô hình. Qua đó, đề tài khắc phục ba hạn chế của Rose và cộng sự (2025) và đề xuất cách cập nhật mô hình khi dữ liệu trôi."));
  out.push(H2(2, "Câu hỏi nghiên cứu và giả thuyết"));
  out.push(P("Các câu hỏi và giả thuyết dưới đây được xác định **trước khi** chạy thực nghiệm, để tránh việc chọn kết quả đẹp sau khi đã thấy số liệu:"));
  out.push(...table("Câu hỏi nghiên cứu, giả thuyết và tiêu chí đánh giá", ["Câu hỏi", "Giả thuyết", "Tiêu chí kiểm chứng"],
    [["**RQ1.** Cách chia ngẫu nhiên (như bài báo gốc) ước lượng hiệu năng tương lai sai lệch bao nhiêu?", "**H1.** Chia ngẫu nhiên cho TPR@FPR 1% trên holdout cao hơn rõ rệt so với hiệu năng thực tế ở các tháng sau", "Chênh lệch giữa ước lượng và thực tế > khoảng tin cậy 95%"],
     ["**RQ2.** Hiệu năng suy giảm thế nào theo thời gian và vì sao?", "**H2.** TPR@FPR thấp giảm theo tháng; ngưỡng cố định không giữ được FPR mục tiêu; suy giảm gắn với đặc trưng trôi và họ mã độc mới", "Đường suy giảm theo tháng; FPR thực tế so với 1%; recall của họ mới so với họ đã gặp"],
     ["**RQ3.** Cập nhật mô hình bằng dữ liệu gần hơn có cải thiện không?", "**H3.** Cửa sổ trượt hoặc cộng dồn 01–08 cải thiện AUC và TPR@1% trên 09–12 so với baseline", "Bootstrap ghép cặp: khoảng tin cậy 95% của chênh lệch không chứa 0"],
     ["**RQ4.** Chi phí tính toán so với bài báo gốc ra sao?", "**H4.** Chi phí suy luận trên mỗi mẫu nhỏ hơn nhiều bậc so với 14–40 s/script", "Thời gian vector hóa và dự đoán trên mỗi mẫu, thời gian huấn luyện, kích thước mô hình"]],
    [3, 3.6, 3], { size: 21 }));
  out.push(H2(3, "Mục tiêu cụ thể"));
  out.push(numbered("Chuẩn bị dữ liệu EMBER 2018 có kiểm soát: checksum, manifest, loại mẫu không nhãn, kiểm tra trùng lặp và rò rỉ giữa các tập.", "numbers"));
  out.push(numbered("Xây dựng mô hình nền LightGBM với chia dữ liệu theo tháng, chạy 3 seed, chọn ngưỡng trên validation.", "numbers"));
  out.push(numbered("Định lượng mức \"ảo tưởng\" của chia ngẫu nhiên so với chia theo thời gian (RQ1).", "numbers"));
  out.push(numbered("Đo suy giảm theo tháng, phát hiện drift bằng PSI, giải thích bằng SHAP, phân tích lỗi theo họ mã độc (RQ2).", "numbers"));
  out.push(numbered("Đánh giá hai chiến lược cập nhật mô hình kèm kiểm định thống kê (RQ3), và đo chi phí tính toán (RQ4).", "numbers"));
  out.push(H2(4, "Đối tượng, phạm vi và ràng buộc đạo đức"));
  out.push(bullet("**Đối tượng:** bài toán phân loại nhị phân lành tính/độc hại trên đặc trưng tĩnh của tệp PE Windows (EMBER 2018, đặc trưng phiên bản 2)."));
  out.push(bullet("**Phạm vi:** dữ liệu xuất hiện từ 01/2018 đến 12/2018. Ngoài phạm vi: phân tích động, tấn công đối kháng, trích đặc trưng từ tệp PE gốc."));
  out.push(bullet("**Đạo đức và an toàn:** chỉ dùng dữ liệu đặc trưng công khai, không tải, mở hay thực thi tệp mã độc. Khi nạp mã nguồn EMBER, thư viện phân tích PE (LIEF) được thay bằng mô-đun rỗng nên không có byte nhị phân nào bị đọc. Không quét hay tấn công hệ thống thật."));
  return out;
}

function chapter3(S, FIG) {
  const out = [];
  const a = S.audit, st = S.stats;
  out.push(...H1("Thu thập, tiền xử lý dữ liệu và xây dựng mô hình"));
  out.push(H2(1, "Nguồn dữ liệu"));
  out.push(P(`Đề tài sử dụng bộ dữ liệu **EMBER 2018** (Elastic Malware Benchmark for Empowering Researchers), đặc trưng phiên bản 2, tải từ kho chính thức [github.com/elastic/ember](https://github.com/elastic/ember). Tệp nén \`${a.archive.file}\` có dung lượng ${int(a.archive.bytes)} byte, tải ngày ${a.archive.download_date_file_mtime.split("-").reverse().join("/")}. Mã băm SHA-256 \`${a.archive.sha256.slice(0, 16)}…\` **khớp hoàn toàn** với giá trị công bố trong README của EMBER, chứng tỏ dữ liệu không bị lỗi hay chỉnh sửa. Mã nguồn EMBER phát hành theo giấy phép MIT và AGPL-3.0. Dữ liệu chỉ gồm đặc trưng đã trích xuất, không kèm tệp nhị phân.`));
  out.push(P("Mỗi dòng JSONL là một mẫu, gồm các trường định danh và nhãn (`sha256`, `md5`, `appeared` là tháng xuất hiện, `label` là 0 lành tính, 1 độc hại hoặc −1 chưa gán nhãn, `avclass` là họ mã độc), cùng 9 nhóm đặc trưng thô. Bộ trích xuất của EMBER chuyển mỗi mẫu thành vector 2381 chiều như ở " + tableRef() + "."));
  out.push(...table("Cấu trúc vector đặc trưng EMBER v2", ["Nhóm", "Số chiều", "Nội dung"],
    [["histogram", "256", "Tần suất 256 giá trị byte"], ["byteentropy", "256", "Histogram 2 chiều byte – entropy cửa sổ trượt"],
     ["strings", "104", "Thống kê chuỗi in được: độ dài, entropy, đường dẫn, URL, registry, \"MZ\""],
     ["general", "10", "Kích thước, kích thước ảo, số import/export, có chữ ký, có TLS…"],
     ["header", "62", "COFF/Optional header: máy đích, thời gian, subsystem, DLL characteristics… (băm)"],
     ["section", "255", "Tên, kích thước, entropy, quyền của các section (feature hashing)"],
     ["imports", "1280", "Thư viện và hàm được import (feature hashing)"], ["exports", "128", "Hàm export (feature hashing)"],
     ["datadirectories", "30", "Kích thước và địa chỉ 15 data directory"], ["**Tổng**", "**2381**", ""]],
    [2, 1.2, 6.4], { size: 21, align: [undefined, "center"] }));

  out.push(H2(2, "Làm sạch và chia dữ liệu theo thời gian"));
  const n_all = 1000000;
  out.push(P(`Bộ dữ liệu gốc có ${int(n_all)} dòng. Quy trình làm sạch gồm các bước sau:`));
  out.push(numbered(`Loại ${int(a.skipped.unlabeled)} mẫu chưa gán nhãn (label = −1).`, "numbers2"));
  out.push(numbered(`Loại ${int(a.skipped.out_of_period)} mẫu có tháng xuất hiện ngoài giai đoạn nghiên cứu (trước 01/2018).`, "numbers2"));
  out.push(numbered("Chia **theo tháng xuất hiện**: train 01–06/2018, validation 07–08, drift 09–10, và tập test chính thức của EMBER (11–12/2018).", "numbers2"));
  out.push(numbered("Vector hóa, kiểm tra kích thước 2381 và loại giá trị NaN/vô cực. Kết quả lưu dạng memmap trên đĩa để huấn luyện được trên máy 8 GB RAM.", "numbers2"));
  out.push(numbered("Đối chiếu lại: nhãn đọc từ tệp JSONL **khớp 100%** với nhãn trong ma trận đã vector hóa; kiểm tra trùng SHA-256 trong từng tập và giữa mọi cặp tập.", "numbers2"));
  const dups = Object.values(a.duplicates_sha256).reduce((x, y) => x + y, 0);
  out.push(P(`Kết quả: **${dups} mẫu trùng** trong và giữa 4 tập (10 phép kiểm tra). Như vậy không có rò rỉ dữ liệu giữa huấn luyện và đánh giá ở mức tệp. Đây là điểm khác so với bài báo gốc, vốn không công bố kiểm tra này. ${tableRef()} thống kê các tập sau làm sạch.`));
  const famTop = (s) => Object.entries(st[s].top10_families).filter(([k]) => k).slice(0, 4).map(([k, v]) => `${k} (${int(v)})`).join(", ");
  out.push(...table("Thống kê các tập dữ liệu sau làm sạch", ["Tập", "Tháng", "Lành tính", "Độc hại", "Số họ", "Họ phổ biến nhất"],
    [["Train", "01–06/2018", int(st.train.benign), int(st.train.malware), int(st.train.n_families), famTop("train")],
     ["Validation", "07–08/2018", int(st.validation.benign), int(st.validation.malware), int(st.validation.n_families), famTop("validation")],
     ["Drift", "09–10/2018", int(st.drift.benign), int(st.drift.malware), int(st.drift.n_families), famTop("drift")],
     ["Test", "11–12/2018", int(st.test.benign), int(st.test.malware), int(st.test.n_families), famTop("test")]],
    [1.3, 1.4, 1.3, 1.3, 0.9, 4.2], { size: 20, align: [undefined, undefined, "right", "right", "right"] }));
  out.push(...figure(FIG("fig_data_months.png"), "Số mẫu theo tháng và theo tập (phần nhạt: lành tính; phần đậm: độc hại)", 15.5));
  out.push(P(`Hai quan sát quan trọng rút ra từ dữ liệu:`));
  out.push(bullet(`**Tỷ lệ lớp thay đổi:** tập drift có ${pct(st.drift.malware / st.drift.n)} là mã độc, trong khi tập test được EMBER cân bằng 50/50. Vì vậy Accuracy và Precision không so sánh trực tiếp được giữa các tập; đề tài ưu tiên AUC và TPR tại FPR thấp, là các chỉ số không phụ thuộc tỷ lệ lớp.`));
  out.push(bullet(`**Họ mã độc thay đổi:** ở tập train, nhiều nhất là installmonster, zusy, vtflooder; ở tập drift và test, nhiều nhất là xtrat, ramnit, zbot, sality. Đây là dấu hiệu rõ của concept drift, được phân tích sâu ở Chương 5.`));

  out.push(H2(3, "Mô hình đe dọa và kiểm soát rò rỉ"));
  out.push(P("Kẻ tấn công liên tục phát hành biến thể và họ mã độc mới, nên mô hình triển khai tại thời điểm T chỉ được học từ dữ liệu trước T. Đề tài kiểm soát các nguồn rò rỉ sau:"));
  out.push(bullet("**Rò rỉ thời gian:** không dùng mẫu xuất hiện sau giai đoạn huấn luyện để huấn luyện hoặc chọn tham số."));
  out.push(bullet("**Rò rỉ ngưỡng:** ngưỡng quyết định chỉ được chọn trên validation (07–08), sau đó áp nguyên sang drift và test."));
  out.push(bullet("**Trùng mẫu:** kiểm tra SHA-256 như trên."));
  out.push(bullet("**Mất cân bằng lớp:** dùng chỉ số không phụ thuộc tỷ lệ lớp; không sinh mẫu tổng hợp (SMOTE) trên dữ liệu 300 nghìn mẫu vốn gần cân bằng."));
  out.push(P("Ranh giới tin cậy: đặc trưng đến từ bộ trích xuất của EMBER. Đề tài không xử lý tệp PE gốc nên không có rủi ro thực thi mã độc trên máy thực nghiệm."));

  out.push(H2(4, "Kiến trúc khung thực nghiệm đề xuất"));
  out.push(P(`${figRef()} mô tả kiến trúc gồm hai nhánh. Nhánh trên là luồng dữ liệu và huấn luyện. Nhánh dưới là các thành phần giải quyết hạn chế của bài báo gốc: đánh giá theo tháng, phát hiện và giải thích drift, cập nhật mô hình, và so sánh với cách chia ngẫu nhiên.`));
  out.push(...figure(FIG("fig_architecture.png"), "Kiến trúc khung thực nghiệm đề xuất", 16));
  out.push(H2(5, "Xây dựng mô hình"));
  out.push(H3("5.1", "Lựa chọn thuật toán"));
  out.push(P("Đề tài thay Hồi quy Logistic của bài báo gốc bằng **LightGBM** (cây quyết định tăng cường theo gradient), đúng như kế hoạch đã trình bày ở giữa kỳ, vì ba lý do. (1) Vector EMBER có 2381 chiều với nhiều đặc trưng băm thưa và quan hệ phi tuyến, nên mô hình cây phù hợp hơn mô hình tuyến tính. (2) Galen và Steele (2021) cho thấy GBDT duy trì hiệu năng theo thời gian tốt hơn trên dữ liệu kiểu EMBER. (3) LightGBM có sẵn TreeSHAP (Lundberg và cộng sự, 2020) để giải thích chính xác đóng góp của từng đặc trưng. Siêu tham số được cố định từ giai đoạn giữa kỳ và **không tinh chỉnh trên drift hay test**:"));
  out.push(...table("Siêu tham số LightGBM (dùng chung cho mọi cấu hình)", ["Tham số", "Giá trị", "Ý nghĩa"],
    [["num_boost_round", "150", "Số cây"], ["learning_rate", "0,05", "Tốc độ học"], ["num_leaves", "31", "Số lá tối đa mỗi cây"],
     ["max_bin", "31", "Số khoảng chia giá trị (giảm RAM)"], ["min_data_in_leaf", "100", "Số mẫu tối thiểu mỗi lá (chống quá khớp)"],
     ["feature_fraction", "0,8", "Lấy ngẫu nhiên 80% đặc trưng mỗi cây"], ["lambda_l2", "1,0", "Phạt L2"],
     ["seed", "0, 1, 2", "3 lần chạy độc lập"]], [2.4, 1.4, 5], { size: 21 }));
  out.push(H3("5.2", "Các cấu hình thực nghiệm"));
  out.push(P("Bốn cấu hình được so sánh với cùng siêu tham số, mỗi cấu hình chạy 3 seed:"));
  out.push(bullet("**R1 – Baseline theo thời gian:** huấn luyện trên 01–06/2018 (303.971 mẫu)."));
  out.push(bullet("**R2 – Chia ngẫu nhiên (cách của bài báo gốc):** lấy ngẫu nhiên phân tầng 303.971 mẫu từ toàn bộ 01–10/2018 để huấn luyện, giữ 149.183 mẫu ngẫu nhiên khác làm holdout. Cỡ mẫu bằng R1 nên so sánh công bằng."));
  out.push(bullet("**R3 – Cập nhật cộng dồn:** huấn luyện trên 01–08/2018 (thêm dữ liệu validation)."));
  out.push(bullet("**R4 – Cửa sổ trượt:** huấn luyện trên 03–08/2018. Cỡ mẫu tương đương R1 nhưng dữ liệu gần đây hơn, nên tách được tác động của \"dữ liệu mới\" khỏi tác động của \"dữ liệu nhiều hơn\"."));
  out.push(H3("5.3", "Phát hiện và giải thích drift"));
  out.push(P("**Population Stability Index (PSI)** đo mức thay đổi phân phối của từng đặc trưng giữa train và drift. Lấy các phân vị thập phân trên train làm biên, với p_i và q_i là tỷ lệ mẫu rơi vào khoảng i của train và drift:"));
  out.push(L.center("PSI = Σᵢ (qᵢ − pᵢ) · ln(qᵢ / pᵢ)", { run: { italics: true } }));
  out.push(P("Theo quy ước thường dùng, PSI < 0,1 là ổn định, 0,1–0,2 là thay đổi vừa, > 0,2 là thay đổi lớn. **SHAP** (TreeSHAP) phân rã từng dự đoán thành tổng đóng góp của các đặc trưng. Kết hợp hai chỉ số này cho biết đặc trưng nào vừa trôi mạnh vừa được mô hình dựa vào, tức là nguyên nhân tiềm năng gây suy giảm."));
  out.push(H3("5.4", "Chỉ số đánh giá và kiểm định"));
  out.push(bullet("**ROC-AUC, PR-AUC:** khả năng xếp hạng, không phụ thuộc ngưỡng."));
  out.push(bullet("**TPR @ FPR 1% và 0,1%:** tỷ lệ phát hiện mã độc khi chỉ cho phép 1% (hoặc 0,1%) tệp lành tính bị báo nhầm. Đây là chỉ số quan trọng nhất khi vận hành, vì báo động nhầm gây tốn kém (Saxe và Berlin, 2015)."));
  out.push(bullet("**Precision, Recall, F1, FPR thực tế** tại ngưỡng chọn trên validation."));
  out.push(bullet("**Suy giảm theo thời gian:** các chỉ số trên tính riêng cho từng tháng 07–12/2018."));
  out.push(bullet("**Độ ổn định:** trung bình ± độ lệch chuẩn qua 3 seed; khoảng tin cậy 95% bằng bootstrap 1.000 lần; bootstrap ghép cặp cho chênh lệch giữa hai mô hình trên cùng mẫu."));
  return out;
}

function chapter4(S) {
  const out = [];
  out.push(...H1("Huấn luyện và thực nghiệm"));
  out.push(H2(1, "Môi trường thực nghiệm"));
  const env = S.env || {};
  out.push(...table("Môi trường phần cứng và phần mềm", ["Thành phần", "Đề tài", "Bài báo gốc"],
    [["CPU", "Intel Core i5-12450H (8 nhân, 12 luồng)", "AMD Ryzen 9 5950X"], ["RAM", "7,7 GB", "128 GB"],
     ["Hệ điều hành", "Windows 11", "Không nêu"], ["Ngôn ngữ", `Python ${env.python || "3.12.10"}`, "Python, PowerShell"],
     ["Thư viện", `LightGBM ${env.lightgbm || "4.7.0"}, scikit-learn ${env.sklearn || "1.9.1"}, NumPy ${env.numpy || "2.5.3"}, pandas ${env.pandas || "3.0.6"}`, "scikit-learn, NetworkX, lmoments3"]],
    [2, 4.6, 3], { size: 21 }));
  out.push(P("Toàn bộ phiên bản thư viện được khóa trong `requirements-lock.txt`. Mỗi thí nghiệm tự động lưu cấu hình (`config_snapshot.json`), thông tin môi trường (`environment.json`), nhật ký (`run.log`) và kết quả thô (dự đoán, mô hình, chỉ số) vào thư mục `artifacts/` riêng. Mã nguồn được quản lý bằng git."));
  out.push(H2(2, "Ma trận thí nghiệm"));
  out.push(...table("Ma trận thí nghiệm", ["Mã", "Nội dung", "Trả lời", "Đầu ra"],
    [["TN0", "Kiểm toán dữ liệu: checksum, manifest, metadata, trùng lặp, thống kê", "Chương 3", "e0_data_audit/"],
     ["TN3", "R1, R2, R3, R4 × 3 seed; đánh giá theo tháng; chọn ngưỡng; bootstrap", "RQ1–RQ3", "e3_ember_temporal/"],
     ["TN6", "Chi phí; SHAP + PSI; phân tích lỗi theo họ mã độc", "RQ2, RQ4", "e6_shap_errors_cost/"],
     ["TN1", "(Bổ trợ) Thuật toán centrality O(n) trên cây so với NetworkX", "RQ4", "e1_centrality_speed/"],
     ["Test", "27 kiểm thử đơn vị/âm tính (pytest): centrality, L-moments, ngưỡng, XML hỏng", "Độ tin cậy mã", "tests/"]],
    [0.9, 5, 1.5, 2.4], { size: 21 }));
  out.push(H2(3, "Quy trình huấn luyện"));
  out.push(P("Mô hình được huấn luyện trực tiếp từ memmap: mỗi tập huấn luyện được ghép thành một tệp liền mạch trên đĩa để LightGBM đọc tuần tự. Nhờ đó, huấn luyện 300–400 nghìn mẫu × 2381 đặc trưng vẫn chạy được trên máy 7,7 GB RAM. Dự đoán được thực hiện theo lô 20.000 mẫu. Với R1, ba ngưỡng được chọn trên validation: (i) ngưỡng đạt FPR 1%; (ii) ngưỡng đạt FPR 0,1%; (iii) ngưỡng Youden (cách của bài báo gốc). Các ngưỡng này sau đó được áp nguyên sang từng tháng tiếp theo để đo mức \"trôi ngưỡng\"."));
  out.push(H2(4, "So sánh với các mô hình đã khảo sát"));
  out.push(P(`${tableRef()} đặt kết quả đã công bố của các nghiên cứu khảo sát cạnh nhau. **Lưu ý:** các nghiên cứu dùng dữ liệu, giao thức và đối tượng khác nhau (script PowerShell hoặc tệp PE), nên các con số chỉ mang tính **tham chiếu**, không phải so sánh trực tiếp. Đề tài chỉ so sánh có kiểm định giữa các cấu hình chạy trên **cùng dữ liệu** (R1–R4).`));
  return out;
}

module.exports = { chapter1, chapter2, chapter3, chapter4, fmt, pct, int };
