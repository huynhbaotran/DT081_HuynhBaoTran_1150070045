"""Tinh chinh xac 3 do do trung tam tren CAY trong thoi gian O(n).

Bai bao (Rose et al., 2025) dung networkx voi thuat toan tong quat cho moi do thi
(Brandes, 2001): BFS tu moi dinh -> O(n*m) = O(n^2) tren cay. Do la nguyen nhan
chinh khien buoc "network analysis" mat trung binh 32.6 s va toi da 8,603 s.

AST la cay => giua hai dinh co DUY NHAT mot duong di. Moi do do chi phu thuoc
vao kich thuoc cay con:

  degree(v)      = deg(v) / (n-1)
  S(v)           = tong khoang cach tu v toi moi dinh
                   S(con) = S(cha) + n - 2*size(con)          (rerooting)
  closeness(v)   = (n-1) / S(v)
  betweenness(v) = ((n-1)^2 - sum_i c_i^2) / ((n-1)(n-2))
                   c_i = kich thuoc cac nhanh khi bo v

Ket qua trung khop networkx (degree_centrality, closeness_centrality,
betweenness_centrality voi normalized=True) - xem tests/test_tree_centrality.py.

Dau vao: mang `parent` theo thu tu duyet truoc (preorder): parent[0] = -1 (goc),
parent[i] < i voi moi i > 0.
"""
from __future__ import annotations

import numpy as np


def subtree_sizes(parent: np.ndarray) -> np.ndarray:
    n = len(parent)
    size = np.ones(n, dtype=np.int64)
    par = parent.tolist()
    sz = size.tolist()
    for i in range(n - 1, 0, -1):  # duyet nguoc preorder: con truoc cha
        sz[par[i]] += sz[i]
    return np.asarray(sz, dtype=np.int64)


def depths(parent: np.ndarray) -> np.ndarray:
    n = len(parent)
    d = [0] * n
    par = parent.tolist()
    for i in range(1, n):
        d[i] = d[par[i]] + 1
    return np.asarray(d, dtype=np.int64)


def tree_centralities(parent: np.ndarray) -> dict[str, np.ndarray]:
    parent = np.asarray(parent, dtype=np.int64)
    n = len(parent)
    if n == 1:
        one = np.ones(1)
        return {"degree": one, "closeness": np.zeros(1), "betweenness": np.zeros(1)}

    children = parent[1:]
    size = subtree_sizes(parent)

    # Degree: so con + 1 canh len cha (tru goc)
    deg = np.bincount(children, minlength=n).astype(np.float64)
    deg[1:] += 1.0
    degree = deg / (n - 1)

    # Closeness: rerooting tren tong khoang cach
    S = np.empty(n, dtype=np.float64)
    S[0] = float(depths(parent).sum())
    S_list = S.tolist()
    par = parent.tolist()
    sz = size.tolist()
    for i in range(1, n):
        S_list[i] = S_list[par[i]] + n - 2 * sz[i]
    S = np.asarray(S_list, dtype=np.float64)
    closeness = (n - 1) / S

    # Betweenness: tong binh phuong kich thuoc cac nhanh khi bo v
    sq_children = np.bincount(children, weights=(size[1:].astype(np.float64) ** 2), minlength=n)
    up = (n - size).astype(np.float64)
    up[0] = 0.0  # goc khong co nhanh phia tren
    sum_sq = sq_children + up ** 2
    pairs = ((n - 1) ** 2 - sum_sq) / 2.0
    if n > 2:
        betweenness = pairs / ((n - 1) * (n - 2) / 2.0)
    else:
        betweenness = np.zeros(n)
    return {"degree": degree, "closeness": closeness, "betweenness": betweenness}


def parent_to_networkx(parent: np.ndarray):
    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(range(len(parent)))
    G.add_edges_from((int(p), i) for i, p in enumerate(parent) if p >= 0)
    return G


def networkx_centralities(parent: np.ndarray, betweenness_k: int | None = None,
                          seed: int = 0) -> dict[str, np.ndarray]:
    """Cach lam cua bai bao (networkx tong quat). betweenness_k: xap xi lay mau k dinh."""
    import networkx as nx
    G = parent_to_networkx(parent)
    n = G.number_of_nodes()
    order = range(n)
    deg = nx.degree_centrality(G)
    clo = nx.closeness_centrality(G)
    if betweenness_k is not None and betweenness_k < n:
        bet = nx.betweenness_centrality(G, k=betweenness_k, seed=seed)
    else:
        bet = nx.betweenness_centrality(G)
    return {"degree": np.array([deg[i] for i in order]),
            "closeness": np.array([clo[i] for i in order]),
            "betweenness": np.array([bet[i] for i in order])}


def random_ast_like_tree(n: int, seed: int = 0, window: int = 40) -> np.ndarray:
    """Cay ngau nhien gia lap AST (sau hon cay ngau nhien thuan): moi dinh moi
    gan vao mot trong `window` dinh vua tao gan nhat. Chi dung de do toc do."""
    rng = np.random.default_rng(seed)
    parent = np.empty(n, dtype=np.int64)
    parent[0] = -1
    for i in range(1, n):
        lo = max(0, i - window)
        parent[i] = rng.integers(lo, i)
    return parent
