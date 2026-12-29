"""2-way 집합 연관 사상 캐시 (컴퓨터구조 > 기억장치 > 캐시 메모리)."""
from __future__ import annotations

import random

from .base import AnswerField, Problem, bullet_list, table, text

KEY = "cache_mapping"
TITLE = "캐시 사상(집합 연관)"
AREA_ID = "arch.memory"

HIT, MISS = "적중(hit)", "실패(miss)"
# (Tag 비트, Set 비트, Offset 비트) - 주소는 8비트
LAYOUTS = [(4, 3, 1), (4, 2, 2), (5, 2, 1), (3, 3, 2)]

# cache: 집합마다 [(tag, [바이트, ...]), ...] (최대 2개). 바이트는 낮은 주소부터.
Cache = list[list[tuple[int, list[int]]]]


def split(addr: int, tag_bits: int, set_bits: int, offset_bits: int) -> tuple[int, int, int]:
    offset = addr & ((1 << offset_bits) - 1)
    index = (addr >> offset_bits) & ((1 << set_bits) - 1)
    tag = addr >> (offset_bits + set_bits)
    return tag, index, offset


def lookup(addr: int, layout: tuple[int, int, int], cache: Cache) -> int | None:
    """주소에 해당하는 데이터 바이트. 캐시에 없으면 None."""
    tag, index, offset = split(addr, *layout)
    for way_tag, block in cache[index]:
        if way_tag == tag:
            return block[offset]
    return None


def _join(tag: int, index: int, offset: int, layout) -> int:
    _, set_bits, offset_bits = layout
    return (tag << (set_bits + offset_bits)) | (index << offset_bits) | offset


def random_params(rng: random.Random) -> dict:
    layout = rng.choice(LAYOUTS)
    tag_bits, set_bits, offset_bits = layout
    sets, block = 1 << set_bits, 1 << offset_bits
    data = rng.sample(range(0x10, 0x100), sets * 2 * block)  # 모두 다른 값
    cache: Cache = []
    for _ in range(sets):
        ways = rng.choices([2, 1, 0], weights=[6, 3, 1])[0]
        tags = rng.sample(range(1 << tag_bits), ways)
        cache.append([(t, [data.pop() for _ in range(block)]) for t in tags])
    filled = [(i, t) for i, ways in enumerate(cache) for t, _ in ways]
    if len(filled) < 3:
        return random_params(rng)

    i, t = rng.choice(filled)
    data_addr = _join(t, i, rng.randrange(block), layout)

    if rng.random() < 0.5:  # 적중하는 주소
        j, u = rng.choice([f for f in filled if f != (i, t)])
        check_addr = _join(u, j, rng.randrange(block), layout)
    else:  # 다른 집합에는 있는 Tag 지만 이 집합에는 없는 경우를 고른다
        j = rng.randrange(sets)
        present = {u for u, _ in cache[j]}
        elsewhere = [u for k, u in filled if k != j and u not in present]
        absent = elsewhere or [u for u in range(1 << tag_bits) if u not in present]
        check_addr = _join(rng.choice(absent), j, rng.randrange(block), layout)
    return {"layout": layout, "cache": cache, "data_addr": data_addr, "check_addr": check_addr}


def _bits(value: int, width: int) -> str:
    return format(value, f"0{width}b")


def build(params: dict, seed: int = 0) -> Problem:
    layout = tuple(params["layout"])
    tag_bits, set_bits, offset_bits = layout
    cache: Cache = params["cache"]
    a1, a2 = params["data_addr"], params["check_addr"]
    sets, block = 1 << set_bits, 1 << offset_bits
    tag_width = (tag_bits + 3) // 4

    def cell(ways, k):
        if k >= len(ways):
            return ["", ""]
        tag, blk = ways[k]
        return [format(tag, f"0{tag_width}X"), "".join(f"{b:02X}" for b in blk)]

    rows = [[i] + cell(ways, 0) + cell(ways, 1) for i, ways in enumerate(cache)]
    found1, found2 = lookup(a1, layout, cache), lookup(a2, layout, cache)
    assert found1 is not None

    fields = [
        AnswerField("set_bits", "메모리 주소에서 Set 필드의 길이(비트)", "int", set_bits),
        AnswerField("offset_bits", "메모리 주소에서 Offset 필드의 길이(비트)", "int", offset_bits),
        AnswerField("data", f"16진수 메모리 주소 {a1:02X}에 해당하는 데이터(16진수)", "hex", found1, hint="예: 9F"),
        AnswerField("hit", f"16진수 메모리 주소 {a2:02X}에 접근하면 캐시 적중인가, 실패인가?", "choice",
                    HIT if found2 is not None else MISS, options=[HIT, MISS]),
    ]

    def trace(addr):
        tag, index, offset = split(addr, *layout)
        b = _bits(addr, 8)
        parts = f"{b[:tag_bits]} / {b[tag_bits:tag_bits + set_bits]} / {b[tag_bits + set_bits:]}"
        line = (f"주소 {addr:02X} = {b} → Tag / Set / Offset = {parts} "
                f"→ Tag {format(tag, f'0{tag_width}X')}, Set {index}, Offset {offset}")
        hit = lookup(addr, layout, cache)
        if hit is None:
            return line + f". Set {index}에 Tag {format(tag, f'0{tag_width}X')}가 없으므로 실패(miss)이다."
        blk = next(blk for t, blk in cache[index] if t == tag)
        return (line + f". Set {index}에서 Tag가 같은 DBlock은 {''.join(f'{x:02X}' for x in blk)}이고, "
                f"낮은 주소부터 {offset}번째(0부터) 바이트는 {hit:02X}이다. 적중(hit).")

    return Problem(
        generator=KEY, seed=seed, title=TITLE, area_id=AREA_ID,
        blocks=[
            text("다음은 어떤 시스템의 2-way 집합 연관 사상(set-associative mapping) 캐시에 데이터가 적재된 상태이다. 조건을 보고 물음에 답하시오."),
            table(["Set", "Tag", "DBlock", "Tag", "DBlock"], rows, caption="표의 숫자는 모두 16진수이다. 빈칸은 비어 있는 슬롯이다."),
            bullet_list("조건", [
                "메모리 주소는 바이트 단위로 지정되며, 상위 비트부터 Tag, Set, Offset 필드로 구성된다.",
                f"메모리 주소의 길이는 8비트이며, 이 중 Tag 필드의 길이는 {tag_bits}비트이다.",
                f"캐시 집합(set)은 총 {sets}개이며 Set 필드로 구분된다.",
                f"데이터는 블록 단위로 DBlock(데이터 블록)에 저장되며, 한 블록은 {block}바이트이다.",
                "Offset 필드는 DBlock에 저장된 데이터를 바이트 단위로 구분하는 데 쓴다.",
                "DBlock에는 낮은 주소의 데이터부터 차례로 표시된다. 한 바이트는 16진수 두 자리이다.",
            ]),
        ],
        fields=fields,
        solution=[
            bullet_list("필드 길이", [
                f"집합이 {sets}개이므로 Set 필드는 log₂{sets} = {set_bits}비트이다.",
                f"한 블록이 {block}바이트이므로 Offset 필드는 log₂{block} = {offset_bits}비트이다.",
                f"확인: Tag {tag_bits} + Set {set_bits} + Offset {offset_bits} = 8비트",
            ]),
            bullet_list("주소 찾기", [trace(a1), trace(a2)]),
        ],
    )


def generate(seed: int) -> Problem:
    return build(random_params(random.Random(seed)), seed)
