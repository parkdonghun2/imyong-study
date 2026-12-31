"""C 반복문과 조건문의 실행 결과 쓰기 (컴퓨터프로그래밍 > C 언어의 기본).

숫자를 바꾼 C 코드를 만들고, 정답과 풀이는 c_tracer 로 직접 실행해서 얻는다.
기초(c_loops_easy)와 응용(c_loops_hard) 두 유형이 이 파일의 템플릿을 나눠 쓴다.
"""
from __future__ import annotations

import random
from textwrap import dedent, indent

from ..c_tracer import trace
from .base import AnswerField, Problem, bullet_list, code_block, text, trace_block

AREA_ID = "prog.basic"
CONCEPT = "c-loops"


def program(body: str) -> str:
    return "#include <stdio.h>\n\nint main(void) {\n" + indent(dedent(body).strip("\n").rstrip(), "    ") + "\n    return 0;\n}"


# 기초: 반복문 하나 ---------------------------------------------------------

def _sum(r: random.Random):
    a = r.randint(1, 4)
    return f"""
        int i, sum = 0;
        for (i = {a}; i <= {a + r.randint(3, 4)}; i++)
            sum += i;
        printf("%d", sum);
        """, "for 문은 조건을 먼저 확인하고, 본문을 실행한 뒤에 증감식을 실행한다."


def _pick(r: random.Random):
    return f"""
        int i;
        for (i = 1; i <= {r.randint(7, 10)}; i++) {{
            if (i % {r.choice([2, 3, 4])} == {r.randint(0, 1)})
                printf("%d ", i);
        }}
        """, "a % b 는 a를 b로 나눈 나머지이다. 조건이 참일 때만 출력한다."


def _halve(r: random.Random):
    return f"""
        int n = {r.randint(9, 40)}, cnt = 0;
        while (n > {r.randint(0, 2)}) {{
            n = n / 2;
            cnt++;
        }}
        printf("%d %d", n, cnt);
        """, "정수끼리 나누면 소수점 아래를 버린다. 예를 들어 7 / 2 는 3이다."


def _down(r: random.Random):
    return f"""
        int n = {r.randint(8, 15)};
        while (n > 0) {{
            printf("%d ", n);
            n -= {r.randint(2, 4)};
        }}
        printf("%d", n);
        """, "while 문이 끝난 뒤의 n은 조건을 거짓으로 만든 값이다."


# 응용: 중첩, switch, break/continue, do-while -------------------------------

def _nested(r: random.Random):
    return f"""
        int i, j, n = {r.randint(1, 5)};
        for (i = 0; i < {r.randint(3, 4)}; i++) {{
            for (j = 0; j <= i; j++) {{
                printf("%d", n);
                n = (n + {r.randint(1, 3)}) % {r.randint(6, 9)};
            }}
            printf("\\n");
        }}
        """, "바깥 반복이 한 번 돌 때마다 안쪽 반복은 처음부터 끝까지 다시 돈다. n은 처음 값으로 돌아가지 않는다."


def _switch(r: random.Random):
    a, b, c = r.sample(range(1, 7), 3)
    return f"""
        int i, s = 0;
        for (i = 0; i < {r.randint(4, 6)}; i++) {{
            switch (i % 3) {{
                case 0:
                    s += {a};
                case 1:
                    s += {b};
                    break;
                default:
                    s -= {c};
            }}
            printf("%d ", s);
        }}
        """, "case 끝에 break 가 없으면 다음 case 의 문장까지 이어서 실행한다."


def _jump(r: random.Random):
    return f"""
        int i, s = 0;
        for (i = 1; i <= 10; i++) {{
            if (i % {r.choice([2, 3])} == 0)
                continue;
            if (i > {r.randint(5, 8)})
                break;
            s += i;
        }}
        printf("%d %d", i, s);
        """, "continue 를 만나도 for 문의 증감식은 실행된다. break 를 만나면 증감식을 실행하지 않고 빠져나간다."


def _reverse(r: random.Random):
    return f"""
        int n = {r.randint(10, 99) * 10 + r.randint(1, 9)}, r = 0;
        do {{
            r = r * 10 + n % 10;
            n /= 10;
        }} while (n > {r.choice([0, 9])});
        printf("%d %d", r, n);
        """, "n % 10 은 일의 자리이고 n / 10 은 일의 자리를 뗀 수이다. do-while 문은 본문을 먼저 한 번 실행한다."


EASY = [_sum, _pick, _halve, _down]
HARD = [_nested, _switch, _jump, _reverse]


def make_code(templates: list, seed: int) -> tuple[str, str]:
    """(C 코드, 꼭 기억할 점)."""
    rng = random.Random(seed)
    body, tip = rng.choice(templates)(rng)
    return program(body), tip


def build(key: str, title: str, templates: list, seed: int) -> Problem:
    code, tip = make_code(templates, seed)
    return problem(key, title, seed, code, tip)


def problem(key: str, title: str, seed: int, code: str, tip: str, part: str | None = None,
            area_id: str = AREA_ID, concept_id: str = CONCEPT) -> Problem:
    result = trace(code)
    return Problem(
        generator=key, seed=seed, title=title, area_id=area_id, concept_id=concept_id, concept_part=part,
        blocks=[text("다음 C 프로그램의 실행 결과를 쓰시오."), code_block(code)],
        fields=[AnswerField("out", "실행 결과", "output", result["output"], hint="띄어쓰기와 줄바꿈도 화면에 나오는 대로 쓰세요")],
        solution=[text("다음 버튼을 누르며 한 줄씩 따라가 보세요."), trace_block(result), bullet_list("꼭 기억할 점", [tip])],
    )
