"""Thuat toan O(n) phai cho DUNG gia tri networkx (cach bai bao lam)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from dt081.ast_features import features_from_parent, xml_to_parent
from dt081.tree_centrality import (networkx_centralities, random_ast_like_tree,
                                   tree_centralities)

ROOT = Path(__file__).resolve().parents[1]
XML_FILES = sorted((ROOT / "powershell_xml").glob("*/*.xml"))


def _assert_same(parent):
    a = tree_centralities(parent)
    b = networkx_centralities(parent)
    for m in ("degree", "closeness", "betweenness"):
        np.testing.assert_allclose(a[m], b[m], rtol=0, atol=1e-9, err_msg=m)


@pytest.mark.parametrize("n", [2, 3, 4, 5, 10, 57, 300])
@pytest.mark.parametrize("seed", [0, 1])
def test_random_trees_match_networkx(n, seed):
    _assert_same(random_ast_like_tree(n, seed=seed))


def test_path_and_star():
    n = 20
    path_tree = np.arange(-1, n - 1)          # duong thang 0-1-2-...
    star = np.array([-1] + [0] * (n - 1))     # hinh sao
    _assert_same(path_tree)
    _assert_same(star)


def test_single_node():
    c = tree_centralities(np.array([-1]))
    assert c["betweenness"][0] == 0


@pytest.mark.skipif(not XML_FILES, reason="khong co powershell_xml")
def test_all_real_ast_match_networkx():
    for f in XML_FILES:
        parent, _ = xml_to_parent(f)
        if len(parent) >= 2:
            _assert_same(parent)


@pytest.mark.skipif(not XML_FILES, reason="khong co powershell_xml")
def test_features_equal_midterm_code():
    """13 dac trung moi == 13 dac trung cua code giua ky (legacy/run_paper_results.py)."""
    spec = importlib.util.spec_from_file_location("legacy_paper", ROOT / "legacy" / "run_paper_results.py")
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    for f in XML_FILES[::7]:
        old = legacy.extract_ast_features(legacy.xml_to_graph(str(f)))
        parent, _ = xml_to_parent(f)
        new, _ = features_from_parent(parent, method="tree")
        np.testing.assert_allclose(new, old, rtol=1e-7, atol=1e-10, err_msg=f.name)
