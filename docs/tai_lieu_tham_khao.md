# Tài liệu tham khảo đã kiểm tra DOI (qua Crossref API, 14/12/2026)

Không có bài nào là preprint arXiv.

0. **[Bài báo chính]** Rose, A. J., Schubert Kabban, C. M., Graham, S. R., Henry, W. C., & Rondeau, C. M. (2025). Malware classification through Abstract Syntax Trees and L-moments. *Computers & Security, 148*, 104082. https://doi.org/10.1016/j.cose.2024.104082

## PowerShell / AST
1. Hendler, D., Kels, S., & Rubin, A. (2018). Detecting malicious PowerShell commands using deep neural networks. *ASIACCS '18*, 187–197. https://doi.org/10.1145/3196494.3196511
   - Phương pháp: so sánh bộ phát hiện dựa trên NLP với CNN mức ký tự.
   - Kết quả: ensemble NLP + CNN tốt nhất, vì CNN bắt được các lệnh đã bị obfuscate.
2. Hendler, D., Kels, S., & Rubin, A. (2020). AMSI-based detection of malicious PowerShell code using contextual embeddings. *ASIA CCS '20*, 679–693. https://doi.org/10.1145/3320269.3384742
   - Phương pháp: dùng mã thu từ AMSI, contextual embedding pretrain trên kho mã không nhãn.
   - Kết quả: TPR gần 90% tại FPR < 0,1%.
3. Rusak, G., Al-Dujaili, A., & O'Reilly, U.-M. (2018). AST-based deep learning for detecting malicious PowerShell. *CCS '18*, 2276–2278. https://doi.org/10.1145/3243734.3278496
   - Phương pháp: học embedding cho các node AST để phân loại script độc hại theo họ.
   - Kết quả: bài poster, chỉ có kết quả sơ bộ.
4. Fang, Y., Zhou, X., & Huang, C. (2021). Effective method for detecting malicious PowerShell scripts based on hybrid features. *Neurocomputing, 448*, 30–39. https://doi.org/10.1016/j.neucom.2021.03.117
   - Phương pháp: dùng tập đặc trưng lai.
   - Chưa đọc được abstract; cần xem bài trước khi nêu số liệu cụ thể.
5. Tsai, M.-H., Lin, C.-C., He, Z.-G., Yang, W.-C., & Lei, C.-L. (2023). PowerDP: De-obfuscating and profiling malicious PowerShell commands with multi-label classifiers. *IEEE Access, 11*, 256–270. https://doi.org/10.1109/ACCESS.2022.3232505
   - Phương pháp: kết hợp deep learning và phân tích tĩnh. Đặc trưng phân bố ký tự dùng để nhận diện kiểu obfuscation; bộ giải obfuscation dựa trên regex; đặc trưng AST dùng để phân loại hành vi.
   - Kết quả: phân loại kiểu obfuscation 99,82%; giải obfuscation trung bình 98,11%; phân loại hành vi 98,53%.

## Concept drift / đánh giá theo thời gian / PE
6. Barbero, F., Pendlebury, F., Pierazzi, F., & Cavallaro, L. (2022). Transcending TRANSCEND: Revisiting malware classification in the presence of concept drift. *IEEE S&P 2022*, 805–823. https://doi.org/10.1109/SP46214.2022.9833659
   - Phương pháp: TRANSCENDENT, từ chối các mẫu có khả năng bị đoán sai, dựa trên conformal evaluation.
   - Đánh giá trên tập dữ liệu 5 năm.
7. Galen, C., & Steele, R. (2020). Evaluating performance maintenance and deterioration over time of machine learning-based malware detection models on the EMBER PE dataset. *SNAMS 2020*, 1–7. https://doi.org/10.1109/SNAMS52053.2020.9336538
   - Phương pháp: huấn luyện nhiều mô hình trên EMBER sắp theo thời gian.
   - Kết quả: khả năng duy trì hiệu năng khác nhau nhiều giữa các mô hình, kể cả khi hiệu năng ban đầu tương tự.
8. Galen, C., & Steele, R. (2021). Empirical measurement of performance maintenance of gradient boosted decision tree models for malware detection. *ICAIIC 2021*, 193–198. https://doi.org/10.1109/ICAIIC51459.2021.9415220
   - Kết quả: GBDT tốt nhất trên dữ liệu 1 triệu mẫu trải dài 1 năm, và duy trì hiệu năng theo thời gian tốt hơn.
9. Yang, L., Ciptadi, A., Laziuk, I., Ahmadzadeh, A., & Wang, G. (2021). BODMAS: An open dataset for learning based temporal analysis of PE malware. *IEEE SPW 2021*, 78–84. https://doi.org/10.1109/SPW53761.2021.00020
   - Nội dung: công bố bộ dữ liệu 57.293 mã độc và 77.142 file lành tính (08/2019–09/2020, 581 họ mã độc) có gắn mốc thời gian.
10. Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys, 46*(4), 1–37. https://doi.org/10.1145/2523813
    - Nội dung: tổng quan về concept drift, phân loại các chiến lược thích nghi và cách đánh giá.
11. Arp, D., et al. (2024). Pitfalls in machine learning for computer security. *Communications of the ACM, 67*(11), 104–112. https://doi.org/10.1145/3643456
    - Nội dung: chỉ ra các lỗi thường gặp như temporal bias và sampling bias, khảo sát 30 bài báo hàng đầu, cho thấy các lỗi này phổ biến và dẫn tới kết quả thiếu thực tế.

## PE / khảo sát / đồ thị
12. Saxe, J., & Berlin, K. (2015). Deep neural network based malware detection using two dimensional binary program features. *MALWARE 2015*, 11–20. https://doi.org/10.1109/MALWARE.2015.7413680
    - Phương pháp: mạng nơ-ron sâu trên đặc trưng tĩnh của file PE.
    - Kết quả: phát hiện 95% tại FPR 0,1% trên hơn 400 nghìn file.
13. Ucci, D., Aniello, L., & Baldoni, R. (2019). Survey of machine learning techniques for malware analysis. *Computers & Security, 81*, 123–147. https://doi.org/10.1016/j.cose.2018.11.001
14. Kinable, J., & Kostakis, O. (2011). Malware classification based on call graph clustering. *Journal in Computer Virology, 7*(4), 233–245. https://doi.org/10.1007/s11416-011-0151-y

## Phương pháp nền
15. Brandes, U. (2001). A faster algorithm for betweenness centrality. *J. Mathematical Sociology, 25*(2), 163–177. https://doi.org/10.1080/0022250X.2001.9990249
    - Nội dung: thuật toán tính betweenness trong thời gian O(nm). Đây là thuật toán mà networkx dùng, tức là cách bài báo chính đang tính.
16. Hosking, J. R. M. (1990). L-moments: Analysis and estimation of distributions using linear combinations of order statistics. *JRSS-B, 52*(1), 105–124. https://doi.org/10.1111/j.2517-6161.1990.tb01775.x
17. Lundberg, S. M., et al. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56–67. https://doi.org/10.1038/s42256-019-0138-9
    - Nội dung: thuật toán TreeSHAP. LightGBM dùng thuật toán này khi gọi `pred_contrib=True`.
18. Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *JAIR, 16*, 321–357. https://doi.org/10.1613/jair.953

## Nguồn dữ liệu (không phải bài báo)
- EMBER (Elastic): https://github.com/elastic/ember. Mã nguồn dùng giấy phép MIT + AGPL-3.0 (xem `ember-master/licenses/`).
- PowerShell lành tính: https://github.com/wikijm/PowerShell-AdminScripts
- PowerShell độc hại (công cụ pentest): https://github.com/samratashok/nishang
