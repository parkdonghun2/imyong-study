"""C 제어문 하나씩 연습. 개념 하나에 짧은 문제 3개(쉬운 것부터).

seed 만 보면 주제와 템플릿을 알 수 있다: seed % 7 이 주제, seed // 7 % 3 이 템플릿이다.
그래서 주제를 더하거나 순서를 바꾸면 옛 기록이 다른 문제가 된다. 새 단원은 새 유형으로 만든다.
"""
from __future__ import annotations

import random

from . import c_loops

KEY = "c_loops_drill"
TITLE = "C 제어문 하나씩"
AREA_ID = c_loops.AREA_ID


# if ------------------------------------------------------------------------

def _if_parity(r):
    return f"""
        int x = {r.randint(3, 40)};
        if (x % {r.choice([2, 3])} == 0)
            printf("A");
        else
            printf("B");
        """, "a % b 는 a를 b로 나눈 나머지이다. 나머지가 0이면 나누어떨어진다는 뜻이다."


def _if_chain(r):
    return f"""
        int s = {r.randint(55, 99)};
        if (s >= 90)
            printf("A");
        else if (s >= 80)
            printf("B");
        else if (s >= 70)
            printf("C");
        else
            printf("D");
        """, "else if 는 위에서부터 확인하다가 처음으로 참이 된 곳 하나만 실행한다."


def _if_separate(r):
    return f"""
        int n = {r.randint(6, 30)}, r = 0;
        if (n % 2 == 0)
            r += {r.randint(1, 3)};
        if (n % 3 == 0)
            r += {r.randint(4, 6)};
        else
            r += {r.randint(7, 9)};
        printf("%d", r);
        """, "따로 쓴 if 는 앞의 결과와 상관없이 다시 확인한다. else 는 바로 앞의 if 와 짝이다."


# switch --------------------------------------------------------------------

def _switch_break(r):
    return f"""
        int x = {r.randint(1, 4)};
        switch (x) {{
            case 1:
                printf("A");
                break;
            case 2:
                printf("B");
                break;
            default:
                printf("C");
        }}
        """, "맞는 case 가 없으면 default 를 실행한다."


def _switch_fall(r):
    return f"""
        int x = {r.randint(1, 3)};
        switch (x) {{
            case 1:
                printf("A");
            case 2:
                printf("B");
            case 3:
                printf("C");
        }}
        """, "break 가 없으면 아래 case 의 문장까지 이어서 실행한다."


def _switch_sum(r):
    return f"""
        int n = {r.randint(10, 40)}, s = 0;
        switch (n % 4) {{
            case 0:
                s += {r.randint(1, 3)};
            case 1:
                s += {r.randint(4, 6)};
                break;
            case 2:
                s += {r.randint(7, 9)};
            default:
                s += 10;
        }}
        printf("%d", s);
        """, "괄호 안의 식을 먼저 계산해 시작할 case 를 찾고, break 를 만날 때까지 내려간다."


# while ---------------------------------------------------------------------

def _while_up(r):
    a = r.randint(1, 5)
    return f"""
        int i = {a};
        while (i < {a + r.randint(3, 5)}) {{
            printf("%d ", i);
            i++;
        }}
        """, "조건이 참인 동안 반복한다. < 는 같을 때 거짓이다."


def _while_maybe(r):
    return f"""
        int n = {r.randint(6, 25)};
        while (n > 9) {{
            n = n - {r.randint(3, 6)};
        }}
        printf("%d", n);
        """, "조건을 먼저 확인하므로, 처음부터 거짓이면 본문을 한 번도 실행하지 않는다."


def _while_digits(r):
    return f"""
        int n = {r.randint(101, 989)}, s = 0;
        while (n > 0) {{
            s += n % 10;
            n /= 10;
        }}
        printf("%d", s);
        """, "n % 10 은 일의 자리이고, n /= 10 은 일의 자리를 떼어 낸다."


# do-while ------------------------------------------------------------------

def _do_once(r):
    return f"""
        int n = {r.randint(3, 12)};
        do {{
            n = n + {r.randint(1, 3)};
        }} while (n < {r.randint(6, 10)});
        printf("%d", n);
        """, "본문을 먼저 실행하고 조건을 나중에 확인하므로, 적어도 한 번은 실행한다."


def _do_compare(r):
    t, k = r.randint(6, 10), r.randint(2, 4)
    n = t + r.randint(-3, 3)
    return f"""
        int a = {n}, b = {n};
        while (a < {t}) {{
            a += {k};
        }}
        do {{
            b += {k};
        }} while (b < {t});
        printf("%d %d", a, b);
        """, "while 과 do-while 의 결과는 조건이 처음부터 거짓일 때만 달라진다."


def _do_reverse(r):
    return f"""
        int n = {r.randint(101, 989)}, r = 0;
        do {{
            r = r * 10 + n % 10;
            n /= 10;
        }} while (n > {r.choice([0, 9])});
        printf("%d %d", r, n);
        """, "n 이 바뀔 때마다 조건을 다시 확인하고, 거짓이 되면 바로 멈춘다."


# for -----------------------------------------------------------------------

def _for_step(r):
    a = r.randint(0, 3)
    return f"""
        int i;
        for (i = {a}; i < {a + r.randint(6, 9)}; i += {r.randint(2, 3)})
            printf("%d ", i);
        """, "조건 확인 → 본문 → 증감식 순서로 되풀이한다."


def _for_after(r):
    a = r.randint(1, 3)
    return f"""
        int i, sum = 0;
        for (i = {a}; i <= {a + r.randint(3, 4)}; i++)
            sum += i;
        printf("%d %d", i, sum);
        """, "반복이 끝난 뒤의 i 는 조건을 거짓으로 만든 값이다."


def _for_down(r):
    return f"""
        int i, s = 0;
        for (i = {r.randint(9, 14)}; i > 0; i -= {r.randint(2, 4)}) {{
            if (i % 2 == 0)
                s += i;
        }}
        printf("%d %d", i, s);
        """, "i 가 0보다 작아져서 끝날 수도 있다. 마지막 증감식까지 계산해야 한다."


# break, continue -----------------------------------------------------------

def _break(r):
    return f"""
        int i;
        for (i = 1; i <= 10; i++) {{
            if (i == {r.randint(3, 6)})
                break;
            printf("%d ", i);
        }}
        printf("%d", i);
        """, "break 를 만나면 증감식을 실행하지 않고 바로 반복문을 빠져나간다."


def _continue(r):
    return f"""
        int i;
        for (i = 1; i <= {r.randint(6, 9)}; i++) {{
            if (i % {r.randint(2, 3)} == 0)
                continue;
            printf("%d ", i);
        }}
        """, "continue 는 남은 본문만 건너뛴다. for 문에서는 증감식으로 간다."


def _forever(r):
    return f"""
        int n = {r.randint(20, 35)}, cnt = 0;
        while (1) {{
            n -= {r.randint(4, 7)};
            if (n < {r.randint(3, 9)})
                break;
            cnt++;
        }}
        printf("%d %d", n, cnt);
        """, "while (1) 은 조건이 늘 참이므로 break 로만 끝난다. break 아래의 cnt++ 는 마지막에 실행되지 않는다."


# 중첩 반복문 ----------------------------------------------------------------

def _nested_rect(r):
    return f"""
        int i, j;
        for (i = 0; i < {r.randint(2, 3)}; i++) {{
            for (j = 0; j < {r.randint(3, 4)}; j++)
                printf("*");
            printf("\\n");
        }}
        """, "바깥 반복은 줄의 수, 안쪽 반복은 한 줄에 찍는 수를 정한다."


def _nested_tri(r):
    return f"""
        int i, j;
        for (i = 1; i <= {r.randint(3, 4)}; i++) {{
            for (j = {r.choice(["1; j <= i; j++", "i; j > 0; j--"])})
                printf("%d", j);
            printf("\\n");
        }}
        """, "안쪽 반복의 조건이나 시작값에 i 가 있으면 줄마다 길이가 달라진다."


def _nested_count(r):
    return f"""
        int i, j, cnt = 0;
        for (i = 0; i < {r.randint(3, 4)}; i++) {{
            for (j = i; j < {r.randint(4, 5)}; j++)
                cnt++;
        }}
        printf("%d", cnt);
        """, "i 마다 안쪽 반복이 몇 번 도는지 적은 뒤 모두 더한다."


TOPICS = {
    "if": [_if_parity, _if_chain, _if_separate],
    "switch": [_switch_break, _switch_fall, _switch_sum],
    "while": [_while_up, _while_maybe, _while_digits],
    "do-while": [_do_once, _do_compare, _do_reverse],
    "for": [_for_step, _for_after, _for_down],
    "jump": [_break, _continue, _forever],
    "nested": [_nested_rect, _nested_tri, _nested_count],
}
LEVELS = 3


def make_code(seed: int) -> tuple[str, str, str]:
    """(주제, C 코드, 꼭 기억할 점)."""
    topic = list(TOPICS)[seed % len(TOPICS)]
    template = TOPICS[topic][seed // len(TOPICS) % LEVELS]
    body, tip = template(random.Random(seed))
    return topic, c_loops.program(body), tip


def topic_seeds(topic: str, randbelow) -> list[int]:
    """주제 하나의 문제 3개를 쉬운 것부터 고른다. randbelow(n) 은 0 이상 n 미만의 수를 돌려준다."""
    block = len(TOPICS) * LEVELS
    first = list(TOPICS).index(topic)
    return [randbelow(10**6) * block + level * len(TOPICS) + first for level in range(LEVELS)]


def generate(seed: int):
    topic, code, tip = make_code(seed)
    return c_loops.problem(KEY, TITLE, seed, code, tip, part=topic)
