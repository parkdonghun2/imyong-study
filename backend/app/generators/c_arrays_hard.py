"""C 배열과 포인터 응용(기출 수준). 정렬 한 단계, 배열 뒤집기, 2차원 배열, 포인터로 훑기."""
from __future__ import annotations

from . import c_loops
from .c_arrays_drill import AREA_ID, CONCEPT, nums

KEY = "c_arrays_hard"
TITLE = "C 배열과 포인터 응용"


def _bubble(r):
    return f"""
        int a[4] = {{{nums(r, 4)}}};
        int i, j, t;
        for (i = 0; i < {r.randint(1, 2)}; i++) {{
            for (j = 0; j < 3 - i; j++) {{
                if (a[j] {r.choice("<>")} a[j + 1]) {{
                    t = a[j];
                    a[j] = a[j + 1];
                    a[j + 1] = t;
                }}
            }}
        }}
        for (i = 0; i < 4; i++)
            printf("%d ", a[i]);
        """, "이웃한 두 칸을 비교해 바꾼다. 바깥 반복이 한 번 끝나면 가장 크거나 작은 값이 맨 뒤로 간다."


def _reverse(r):
    return f"""
        int a[5] = {{{nums(r, 5)}}};
        int *p = a, *q = a + {r.randint(3, 4)};
        int t;
        while (p < q) {{
            t = *p;
            *p++ = *q;
            *q-- = t;
        }}
        for (p = a; p < a + 5; p++)
            printf("%d ", *p);
        """, "*p++ = *q 는 지금 칸에 값을 넣고 p 를 다음 칸으로 옮긴다. p 와 q 가 만나면 끝난다."


def _matrix(r):
    rows = ", ".join("{" + ", ".join(str(r.randint(0, 1)) for _ in range(3)) + "}" for _ in range(3))
    return f"""
        int a[3][3] = {{{rows}}};
        int i, j, s;
        for (i = 0; i < 3; i++) {{
            s = {r.randint(0, 1)};
            for (j = 0; j < 3; j++)
                s += a[{r.choice(["i][j", "j][i"])}] * (j + 1);
            printf("%d ", s);
        }}
        """, "a[i][j] 는 행을 따라가고 a[j][i] 는 열을 따라간다. 어느 번호가 안쪽 반복에서 바뀌는지 본다."


def _insert(r):
    return f"""
        int a[5] = {{{", ".join(map(str, sorted(r.sample(range(1, 10), 4))))}, {r.randint(1, 9)}}};
        int i = 3, key = a[4], cnt = 0;
        while (i >= 0 && a[i] > key) {{
            a[i + 1] = a[i];
            i--;
            cnt++;
        }}
        a[i + 1] = key;
        for (i = 0; i < 5; i++)
            printf("%d ", a[i]);
        printf("%d", cnt);
        """, "&& 는 왼쪽이 거짓이면 오른쪽을 보지 않는다. 그래서 i 가 -1 이어도 a[-1] 을 읽지 않는다."


TEMPLATES = [_bubble, _reverse, _matrix, _insert]


def generate(seed: int):
    code, tip = c_loops.make_code(TEMPLATES, seed)
    return c_loops.problem(KEY, TITLE, seed, code, tip, area_id=AREA_ID, concept_id=CONCEPT)
