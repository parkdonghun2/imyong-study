"""2027학년도 기출 문항의 수치를 넣어 계산 코드가 맞는지 확인한다.

기대값은 문제를 손으로 풀어 얻은 답이다(공식 모범답안은 공개되지 않는다).
"""
from app.generators import cache_mapping, cpm, disk_scheduling, huffman, tree_traversal
from app.generators.tree_traversal import node


def test_disk_scheduling_b5():
    head, queue = 85, [140, 33, 170, 62, 105, 12, 190, 91]
    order, _, _ = disk_scheduling.service("C-LOOK", head, queue, 199, "up")
    assert order == [91, 105, 140, 170, 190, 12, 33, 62]
    assert order[-1] == 62
    _, path, total = disk_scheduling.service("SCAN", head, queue, 199, "up")
    assert path == [85, 91, 105, 140, 170, 190, 199, 62, 33, 12]
    assert total == (199 - 85) + (199 - 12) == 301


def test_disk_scheduling_other_algorithms():
    head, queue = 85, [140, 33, 170, 62, 105, 12, 190, 91]
    assert disk_scheduling.service("FCFS", head, queue, 199)[2] == 55 + 107 + 137 + 108 + 43 + 93 + 178 + 99
    assert disk_scheduling.service("LOOK", head, queue, 199, "up")[2] == (190 - 85) + (190 - 12)
    assert disk_scheduling.service("C-SCAN", head, queue, 199, "up")[2] == (199 - 85) + 199 + 62
    assert disk_scheduling.service("SCAN", head, queue, 199, "down")[2] == 85 + 190
    order, _, total = disk_scheduling.service("SSTF", head, queue, 199)
    # 105 에서 140 까지는 35, 62 까지는 43 이므로 140 이 먼저다.
    assert order == [91, 105, 140, 170, 190, 62, 33, 12]
    assert total == 6 + 14 + 35 + 30 + 20 + 128 + 29 + 21


def test_huffman_b11():
    freqs = list(zip("월화수목금토일", [5, 10, 21, 7, 38, 11, 8]))
    root, codes, _ = huffman.build_tree(freqs)
    assert root["weight"] == 100
    assert codes["일"] == "000"  # 문제에 주어진 값
    assert codes == {"월": "1010", "화": "001", "수": "01", "목": "1011", "금": "11", "토": "100", "일": "000"}


def test_cpm_a12():
    acts = {"A": (3, []), "B": (4, []), "C": (3, ["A"]), "D": (5, ["A"]),
            "E": (3, ["B", "C"]), "F": (2, ["E"]), "G": (4, ["D", "E"])}
    r = cpm.analyze(acts)
    assert r["duration"] == 13
    assert r["critical_paths"] == [["A", "C", "E", "G"]]
    assert r["slack"]["B"] == 2
    assert r["ends"] == ["F", "G"]
    assert cpm.analyze(acts, {"D": 2})["duration"] == 14


def test_expression_tree_a2():
    root = node("+",
                node("-", node("/", node("A"), node("B")), node("C")),
                node("*", node("+", node("D"), node("E")), node("F")))
    assert " ".join(tree_traversal.preorder(root)) == "+ - / A B C * + D E F"
    assert " ".join(tree_traversal.postorder(root)) == "A B / C - D E + F * +"
    assert " ".join(tree_traversal.inorder(root)) == "A / B - C + D + E * F"


def test_cache_a9():
    layout = (4, 3, 1)
    cache = [
        [(0x6, [0x11, 0xD2]), (0xF, [0x81, 0x72])],
        [(0x6, [0x21, 0xC2])],
        [(0xA, [0x31, 0xB2]), (0x6, [0x91, 0x62])],
        [(0x3, [0x41, 0xA2]), (0x6, [0xA1, 0x52])],
        [],
        [(0xA, [0x51, 0x92]), (0x7, [0xB1, 0x42])],
        [(0xA, [0x61, 0xEF]), (0x4, [0xC1, 0x32])],
        [(0x3, [0x71, 0x82])],
    ]
    assert cache_mapping.split(0xAD, *layout) == (0xA, 6, 1)
    assert cache_mapping.lookup(0xAD, layout, cache) == 0xEF  # 문제에 주어진 예
    assert cache_mapping.split(0x64, *layout) == (0x6, 2, 0)
    assert cache_mapping.lookup(0x64, layout, cache) == 0x91
    assert cache_mapping.lookup(0x48, layout, cache) is None  # 비어 있는 Set 4
