import os
import xml.etree.ElementTree as ET
import numpy as np
import networkx as nx
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from imblearn.over_sampling import SMOTE

# 1. Tính toán L-moments theo công thức Hosking (Table 1 trong bài báo)
def calculate_lmoments(data):
    data = np.sort(np.array(data, dtype=float))
    n = len(data)
    if n < 4 or np.all(data == data[0]):
        return [float(np.mean(data)) if n > 0 else 0.0, 0.0, 0.0, 0.0]

    i = np.arange(n)
    b0 = np.mean(data)
    b1 = np.sum((i / (n - 1)) * data) / n if n > 1 else b0
    b2 = np.sum((i * (i - 1) / ((n - 1) * (n - 2))) * data) / n if n > 2 else b1
    b3 = np.sum((i * (i - 1) * (i - 2) / ((n - 1) * (n - 2) * (n - 3))) * data) / n if n > 3 else b2

    l1 = b0
    l2 = 2 * b1 - b0
    l3 = 6 * b2 - 6 * b1 + b0
    l4 = 20 * b3 - 30 * b2 + 12 * b1 - b0

    tau3 = l3 / l2 if l2 != 0 else 0.0
    tau4 = l4 / l2 if l2 != 0 else 0.0
    return [l1, l2, tau3, tau4]

# 2. Đọc cây AST từ file XML thành đồ thị vô hướng
def xml_to_graph(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    G = nx.Graph()
    
    counter = 0
    def traverse(elem, parent_id=None):
        nonlocal counter
        node_id = counter
        counter += 1
        G.add_node(node_id)
        if parent_id is not None:
            G.add_edge(parent_id, node_id)
        for child in elem:
            traverse(child, node_id)
            
    traverse(root)
    return G

# 3. Rút trích 13 đặc trưng cấu trúc mạng
def extract_ast_features(G):
    if G.number_of_nodes() < 2:
        return [0.0] * 13

    # 3 độ đo vị trí trung tâm: Degree, Closeness, Betweenness
    deg = list(nx.degree_centrality(G).values())
    close = list(nx.closeness_centrality(G).values())
    bet = list(nx.betweenness_centrality(G).values())

    feats = []
    feats.extend(calculate_lmoments(deg))    # 4 chỉ số L-moments của Degree
    feats.extend(calculate_lmoments(close))  # 4 chỉ số L-moments của Closeness
    feats.extend(calculate_lmoments(bet))    # 4 chỉ số L-moments của Betweenness
    feats.append(float(G.number_of_nodes())) # Số lượng nút
    return feats

# 4. Nạp dữ liệu từ thư mục XML
def load_all_data(xml_base_path):
    X, y = [], []
    for label_name, label_val in [("benign", 0), ("malicious", 1)]:
        folder = os.path.join(xml_base_path, label_name)
        if not os.path.exists(folder):
            continue
        for fname in os.listdir(folder):
            if fname.endswith(".xml"):
                fpath = os.path.join(folder, fname)
                try:
                    G = xml_to_graph(fpath)
                    f = extract_ast_features(G)
                    X.append(f)
                    y.append(label_val)
                except Exception:
                    pass
    return np.array(X), np.array(y)

if __name__ == "__main__":
    xml_path = r"D:\DT081\powershell_xml"
    print("=" * 65)
    print("BẮT ĐẦU CHẠY THỰC NGHIỆM TÁI LẬP BÀI BÁO TRÊN DỮ LIỆU THỰC TẾ")
    print("=" * 65)
    
    print("[1/4] Đang đọc file XML và tính toán các độ đo đồ thị...")
    X, y = load_all_data(xml_path)
    print(f"-> Tổng số mẫu nạp thành công: {len(y)} (Lành tính: {np.sum(y == 0)}, Độc hại: {np.sum(y == 1)})")
    
    # Chia 80% train, 20% test phân tầng (Stratified) theo đúng bài báo
    print("[2/4] Phân chia tập dữ liệu 80% Train - 20% Test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Cân bằng dữ liệu bằng SMOTE theo bài báo
    print("[3/4] Cân bằng dữ liệu (SMOTE) và chuẩn hóa dữ liệu...")
    smote = SMOTE(random_state=42)
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_res)
    X_test_scaled = scaler.transform(X_test)
    
    # Huấn luyện Logistic Regression Lasso (L1 penalty, C=10)
    print("[4/4] Huấn luyện Logistic Regression (L1 penalty, C=10)...")
    model = LogisticRegression(penalty='l1', C=10, solver='saga', max_iter=2000, random_state=42)
    model.fit(X_train_scaled, y_train_res)
    
    # Dự đoán
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]
    
    # Tính các độ đo
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    auc = roc_auc_score(y_test, y_prob)
    cm = confusion_matrix(y_test, y_pred)
    
    print("\n" + "=" * 65)
    print("KẾT QUẢ TÁI LẬP BÀI BÁO TRÊN TỆP POWERSHELL THỰC TẾ:")
    print("=" * 65)
    print(f"Accuracy  : {acc*100:.2f}%")
    print(f"Precision : {prec*100:.2f}%")
    print(f"Recall    : {rec*100:.2f}%")
    print(f"F1-Score  : {f1*100:.2f}%")
    print(f"ROC-AUC   : {auc:.4f}")
    print("\nMa trận nhầm lẫn (Confusion Matrix):")
    print(f"TN: {cm[0][0]} | FP: {cm[0][1]}")
    print(f"FN: {cm[1][0]} | TP: {cm[1][1]}")
    print("=" * 65)