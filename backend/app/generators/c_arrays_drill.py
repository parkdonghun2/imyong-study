"""C 배열과 포인터 하나씩 연습. 개념 하나에 짧은 문제 3개(쉬운 것부터).

seed 와 주제의 관계는 drill.py 에 있다. 주제를 더하거나 순서를 바꾸면 옛 기록이 다른 문제가 된다.
"""
from __future__ import annotations

from . import c_loops, drill

KEY = "c_arrays_drill"
TITLE = "C 배열과 포인터 하나씩"
AREA_ID = "prog.array"
CONCEPT = "c-arrays"


def nums(r, n: int, lo: int = 1, hi: int = 9) -> str:
    return ", ".join(map(str, r.sample(range(lo, hi + 1), n)))


# 1차원 배열 -----------------------------------------------------------------

def _array_index(r):
    i, j = r.sample(range(4), 2)
    return f"""
        int a[4] = {{{nums(r, 4)}}};
        a[{i}] = a[{j}] + {r.randint(1, 5)};
        printf("%d %d", a[{i}], a[{j}]);
        """, "배열의 번호는 0부터 센다. a[0] 이 첫 번째 칸이다."


def _array_sum(r):
    return f"""
        int a[5] = {{{nums(r, 5)}}};
        int i, s = 0;
        for (i = 0; i < 5; i += {r.randint(1, 2)})
            s += a[i];
        printf("%d", s);
        """, "i 는 칸의 번호이고 a[i] 는 그 칸에 든 값이다."


def _array_max(r):
    return f"""
        int a[5] = {{{nums(r, 5, 10, 60)}}};
        int i, k = 0;
        for (i = 1; i < 5; i++) {{
            if (a[i] {r.choice("<>")} a[k])
                k = i;
        }}
        printf("%d %d", k, a[k]);
        """, "k 에는 값이 아니라 번호를 저장한다. 비교할 때마다 a[k] 가 달라질 수 있다."


# 2차원 배열 -----------------------------------------------------------------

def _grid_index(r):
    return f"""
        int a[2][3] = {{{{{nums(r, 3)}}}, {{{nums(r, 3)}}}}};
        printf("%d %d", a[{r.randint(0, 1)}][{r.randint(0, 2)}], a[1][{r.randint(0, 1)}]);
        """, "a[행][열] 이다. 행과 열 모두 0부터 센다."


def _grid_row(r):
    return f"""
        int a[2][3] = {{{{{nums(r, 3)}}}, {{{nums(r, 3)}}}}};
        int i, j, s;
        for (i = 0; i < 2; i++) {{
            s = 0;
            for (j = 0; j < 3; j++)
                s += a[i][j];
            printf("%d ", s);
        }}
        """, "s = 0 이 바깥 반복문 안에 있어서 행마다 합을 새로 구한다."


def _grid_diagonal(r):
    return f"""
        int a[3][3] = {{{{{nums(r, 3)}}}, {{{nums(r, 3)}}}, {{{nums(r, 3)}}}}};
        int i, s = 0;
        for (i = 0; i < 3; i++)
            s += a[i][{r.choice(["i", "2 - i"])}];
        printf("%d", s);
        """, "i 가 커질 때 행과 열 번호가 각각 어떻게 바뀌는지 적어 본다."


# 포인터 ---------------------------------------------------------------------

def _ptr_write(r):
    return f"""
        int a = {r.randint(1, 9)};
        int *p = &a;
        *p = *p + {r.randint(2, 9)};
        printf("%d", a);
        """, "&a 는 a 의 주소이고, *p 는 p 가 가리키는 변수이다. *p 를 바꾸면 a 가 바뀐다."


def _ptr_move(r):
    a, b = r.sample(range(1, 10), 2)
    return f"""
        int a = {a}, b = {b};
        int *p = &a;
        *p += {r.randint(1, 5)};
        p = &b;
        *p *= {r.randint(2, 4)};
        printf("%d %d", a, b);
        """, "p = &b 는 가리키는 곳을 바꾸고, *p = ... 는 가리키는 곳의 값을 바꾼다."


def _ptr_swap(r):
    a, b = r.sample(range(1, 10), 2)
    return f"""
        int a = {a}, b = {b}, t;
        int *p = &a, *q = &b;
        t = *p;
        *p = *q;
        *q = t + {r.randint(1, 5)};
        printf("%d %d", a, b);
        """, "t 에 먼저 넣어 두지 않으면 *p = *q 에서 원래 값이 사라진다."


# 이중 포인터 ----------------------------------------------------------------

def _pp_write(r):
    return f"""
        int a = {r.randint(1, 9)};
        int *p = &a;
        int **q = &p;
        **q = **q + {r.randint(2, 9)};
        printf("%d", a);
        """, "q → p → a 로 화살표를 따라간다. *q 는 p 이고 **q 는 a 이다."


def _pp_move(r):
    a, b = r.sample(range(1, 10), 2)
    return f"""
        int a = {a}, b = {b};
        int *p = &a;
        int **q = &p;
        *q = &b;
        *p += {r.randint(1, 9)};
        printf("%d %d", a, b);
        """, "*q 는 p 이므로 *q = &b 는 p = &b 와 같다. a 의 값은 바뀌지 않는다."


def _pp_two(r):
    a, b = r.sample(range(1, 10), 2)
    return f"""
        int a = {a}, b = {b};
        int *p = &a, *s = &b;
        int **q = &p;
        **q += {r.randint(1, 5)};
        q = &s;
        **q *= {r.randint(2, 3)};
        *q = p;
        *s += {r.randint(1, 5)};
        printf("%d %d", a, b);
        """, "줄마다 화살표를 다시 그린다. 별이 없으면 q, 하나면 q 가 가리키는 포인터, 둘이면 그 끝의 정수가 바뀐다."


# 포인터와 배열 ---------------------------------------------------------------

def _pa_offset(r):
    return f"""
        int a[4] = {{{nums(r, 4)}}};
        int *p = a;
        printf("%d %d", *(p + {r.randint(1, 3)}), *p + {r.randint(1, 3)});
        """, "*(p + 2) 는 두 칸 뒤의 값이고, *p + 2 는 지금 칸의 값에 2를 더한 것이다."


def _pa_shift(r):
    return f"""
        int a[5] = {{{nums(r, 5)}}};
        int *p = a + {r.randint(1, 2)};
        p++;
        printf("%d %d", *p, p[{r.choice([-1, 1])}]);
        """, "p[i] 는 *(p + i) 와 같다. 배열의 처음이 아니라 p 가 있는 곳에서 센다."


def _pa_post(r):
    return f"""
        int a[4] = {{{nums(r, 4)}}};
        int *p = a;
        int x = *p++;
        int y = {r.choice(["*++p", "(*p)++", "++*p"])};
        printf("%d %d %d", x, y, *p);
        """, "*p++ 는 지금 칸의 값을 쓴 뒤 p 를 옮긴다. (*p)++ 는 p 는 그대로 두고 값을 늘린다."


TOPICS = {
    "array": [_array_index, _array_sum, _array_max],
    "array2d": [_grid_index, _grid_row, _grid_diagonal],
    "pointer": [_ptr_write, _ptr_move, _ptr_swap],
    "ptr-ptr": [_pp_write, _pp_move, _pp_two],
    "ptr-array": [_pa_offset, _pa_shift, _pa_post],
}


def make_code(seed: int) -> tuple[str, str, str]:
    return drill.make_code(TOPICS, seed)


def topic_seeds(topic: str, randbelow) -> list[int]:
    return drill.topic_seeds(TOPICS, topic, randbelow)


def generate(seed: int):
    topic, code, tip = make_code(seed)
    return c_loops.problem(KEY, TITLE, seed, code, tip, part=topic, area_id=AREA_ID, concept_id=CONCEPT)
