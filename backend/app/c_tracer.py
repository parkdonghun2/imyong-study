"""짧은 C 코드를 한 줄씩 실행하며 변수 값과 출력을 기록한다.

학습용 코드에 필요한 문법만 다룬다: int 변수, 연산자, if/switch/for/while/do-while, break/continue, printf("%d").
모르는 문법이나 결과가 정해지지 않는 코드(초기화하지 않은 변수, 오버플로 등)는 틀리게 실행하지 않고 Unsupported 를 낸다.
결과가 실제 C 와 같은지는 scripts/verify_c.py 로 진짜 컴파일러와 비교한다.
"""
from __future__ import annotations

import ast
import re

from pycparser import c_ast, c_generator, c_parser

MAX_STEPS = 400
INT_MIN, INT_MAX = -(2**31), 2**31 - 1


class Unsupported(Exception):
    pass


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


class _Return(Exception):
    pass


def _div(a: int, b: int) -> int:
    if b == 0:
        raise Unsupported("0으로 나눔")
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q  # C 는 0 쪽으로 버린다(파이썬과 다르다)


_BINARY = {
    "+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b,
    "/": _div, "%": lambda a, b: a - _div(a, b) * b,
    "<": lambda a, b: int(a < b), "<=": lambda a, b: int(a <= b),
    ">": lambda a, b: int(a > b), ">=": lambda a, b: int(a >= b),
    "==": lambda a, b: int(a == b), "!=": lambda a, b: int(a != b),
}


class _Tracer:
    def __init__(self) -> None:
        self.scopes: list[dict[str, int | None]] = []
        self.steps: list[dict] = []
        self.out = ""
        self.gen = c_generator.CGenerator()

    # 기록 ---------------------------------------------------------------

    def step(self, node: c_ast.Node, note: str) -> None:
        if len(self.steps) >= MAX_STEPS:
            raise Unsupported("실행 단계가 너무 많음")
        shown: dict[str, int | None] = {}
        for scope in self.scopes:
            shown.update(scope)
        self.steps.append({"line": node.coord.line, "note": note, "out": self.out,
                           "vars": [{"name": k, "value": "?" if v is None else str(v)} for k, v in shown.items()]})

    def src(self, node: c_ast.Node) -> str:
        return self.gen.visit(node)

    # 변수 ---------------------------------------------------------------

    def _scope(self, name: str) -> dict[str, int | None]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope
        raise Unsupported(f"선언하지 않은 이름: {name}")

    def _store(self, target: c_ast.Node, value: int) -> int:
        if not isinstance(target, c_ast.ID):
            raise Unsupported("변수가 아닌 곳에 저장")
        self._scope(target.name)[target.name] = self._int(value)
        return value

    @staticmethod
    def _int(value: int) -> int:
        if not INT_MIN <= value <= INT_MAX:
            raise Unsupported("int 범위를 넘음")
        return value

    # 식 -----------------------------------------------------------------

    def eval(self, e: c_ast.Node) -> int:
        if isinstance(e, c_ast.Constant) and e.type == "int":
            if not re.fullmatch(r"0|[1-9]\d*", e.value):
                raise Unsupported(f"지원하지 않는 정수 표기: {e.value}")
            return self._int(int(e.value))
        if isinstance(e, c_ast.ID):
            value = self._scope(e.name)[e.name]
            if value is None:
                raise Unsupported(f"초기화하지 않은 변수: {e.name}")
            return value
        if isinstance(e, c_ast.BinaryOp):
            if e.op == "&&":
                return int(bool(self.eval(e.left)) and bool(self.eval(e.right)))
            if e.op == "||":
                return int(bool(self.eval(e.left)) or bool(self.eval(e.right)))
            if e.op in _BINARY:
                return self._int(_BINARY[e.op](self.eval(e.left), self.eval(e.right)))
        if isinstance(e, c_ast.UnaryOp):
            if e.op in ("++", "--", "p++", "p--"):
                old = self.eval(e.expr)
                new = self._store(e.expr, old + (1 if "++" in e.op else -1))
                return old if e.op.startswith("p") else new
            if e.op in ("-", "+", "!"):
                v = self.eval(e.expr)
                return self._int({"-": -v, "+": v, "!": int(not v)}[e.op])
        if isinstance(e, c_ast.Assignment):
            value = self.eval(e.rvalue)
            if e.op != "=":
                op = e.op[:-1]
                if op not in ("+", "-", "*", "/", "%"):
                    raise Unsupported(f"지원하지 않는 연산자: {e.op}")
                value = _BINARY[op](self.eval(e.lvalue), value)
            return self._store(e.lvalue, value)
        if isinstance(e, c_ast.TernaryOp):
            return self.eval(e.iftrue if self.eval(e.cond) else e.iffalse)
        raise Unsupported(f"지원하지 않는 식: {type(e).__name__}")

    # 문장 ---------------------------------------------------------------

    def expression(self, e: c_ast.Node) -> None:
        """값을 바꾸는 식 하나를 실행하고 바뀐 값을 적는다."""
        if isinstance(e, c_ast.ExprList):
            for x in e.exprs:
                self.expression(x)
            return
        if isinstance(e, c_ast.FuncCall):
            self.printf(e)
            return
        self.eval(e)
        target = e.lvalue if isinstance(e, c_ast.Assignment) else getattr(e, "expr", None)
        if not isinstance(target, c_ast.ID):
            raise Unsupported("값을 바꾸지 않는 식")
        self.step(e, f"{self.src(e)}  →  {target.name} = {self.eval(target)}")

    def printf(self, call: c_ast.FuncCall) -> None:
        args = call.args.exprs if call.args else []
        if not isinstance(call.name, c_ast.ID) or call.name.name != "printf" or not args \
                or not isinstance(args[0], c_ast.Constant) or args[0].type != "string":
            raise Unsupported("printf 가 아닌 함수")
        fmt = ast.literal_eval(args[0].value)
        values = [self.eval(a) for a in args[1:]]
        if fmt.replace("%d", "").count("%") or fmt.count("%d") != len(values):
            raise Unsupported("지원하지 않는 printf 서식")
        text = "".join(p + (str(values[i]) if i < len(values) else "") for i, p in enumerate(fmt.split("%d")))
        self.out += text
        shown = text.replace("\n", "⏎")
        self.step(call, f"출력: {shown}" + ("  (⏎는 줄바꿈)" if "\n" in text else ""))

    def declare(self, d: c_ast.Decl) -> None:
        if not isinstance(d.type, c_ast.TypeDecl) or d.type.type.names != ["int"] or d.storage or d.quals:
            raise Unsupported("int 가 아닌 선언")
        value = self.eval(d.init) if d.init is not None else None
        self.scopes[-1][d.name] = value
        self.step(d, f"변수 {d.name} 만들기" + (f"  →  {d.name} = {value}" if d.init is not None else " (아직 값을 모름)"))

    def condition(self, node: c_ast.Node, cond: c_ast.Node | None, yes: str, no: str) -> bool:
        if cond is None:
            return True
        ok = bool(self.eval(cond))
        self.step(cond if cond.coord else node, f"{self.src(cond)} ?  →  " + (f"참, {yes}" if ok else f"거짓, {no}"))
        return ok

    def body(self, s: c_ast.Node) -> bool:
        """반복문 본문을 한 번 실행한다. break 를 만나면 False."""
        try:
            self.run(s)
        except _Continue:
            pass
        except _Break:
            return False
        return True

    def run(self, s: c_ast.Node | None) -> None:
        if s is None or isinstance(s, c_ast.EmptyStatement):
            return
        if isinstance(s, c_ast.Compound):
            self.scopes.append({})
            try:
                for item in s.block_items or []:
                    self.run(item)
            finally:
                self.scopes.pop()
        elif isinstance(s, c_ast.Decl):
            self.declare(s)
        elif isinstance(s, c_ast.DeclList):
            for d in s.decls:
                self.declare(d)
        elif isinstance(s, c_ast.If):
            if self.condition(s, s.cond, "안쪽을 실행", "건너뜀"):
                self.run(s.iftrue)
            else:
                self.run(s.iffalse)
        elif isinstance(s, c_ast.For):
            self.scopes.append({})
            try:
                if isinstance(s.init, c_ast.DeclList):
                    self.run(s.init)
                elif s.init is not None:
                    self.expression(s.init)
                while self.condition(s, s.cond, "본문을 실행", "반복을 끝냄"):
                    if not self.body(s.stmt):
                        break
                    if s.next is not None:
                        self.expression(s.next)
            finally:
                self.scopes.pop()
        elif isinstance(s, c_ast.While):
            while self.condition(s, s.cond, "본문을 실행", "반복을 끝냄"):
                if not self.body(s.stmt):
                    break
        elif isinstance(s, c_ast.DoWhile):
            while self.body(s.stmt) and self.condition(s, s.cond, "다시 반복", "반복을 끝냄"):
                pass
        elif isinstance(s, c_ast.Switch):
            self.switch(s)
        elif isinstance(s, c_ast.Break):
            self.step(s, "break  →  가장 가까운 반복문이나 switch 를 빠져나감")
            raise _Break
        elif isinstance(s, c_ast.Continue):
            self.step(s, "continue  →  남은 본문을 건너뛰고 다음 반복으로")
            raise _Continue
        elif isinstance(s, c_ast.Return):
            raise _Return
        else:
            self.expression(s)

    def switch(self, s: c_ast.Switch) -> None:
        value = self.eval(s.cond)
        items = s.stmt.block_items or []
        if not all(isinstance(i, (c_ast.Case, c_ast.Default)) for i in items):
            raise Unsupported("case 밖의 문장")
        start = next((n for n, i in enumerate(items) if isinstance(i, c_ast.Case) and self.eval(i.expr) == value), None)
        if start is None:
            start = next((n for n, i in enumerate(items) if isinstance(i, c_ast.Default)), None)
        if start is None:
            self.step(s, f"{self.src(s.cond)} = {value}  →  맞는 case 가 없어 건너뜀")
            return
        hit = items[start]
        label = "default" if isinstance(hit, c_ast.Default) else f"case {self.src(hit.expr)}"
        self.step(s, f"{self.src(s.cond)} = {value}  →  {label}부터 실행")
        self.scopes.append({})
        try:
            for n, item in enumerate(items[start:]):
                if n and items[start + n - 1].stmts:
                    self.step(item, "break 가 없어 다음 case 로 이어짐")
                for stmt in item.stmts or []:
                    self.run(stmt)
        except _Break:
            pass
        finally:
            self.scopes.pop()


def trace(code: str) -> dict:
    """{"code", "steps": [{line, note, vars, out}], "output"} 을 돌려준다. line 은 1부터 센다."""
    parsed = c_parser.CParser().parse(re.sub(r"(?m)^#include.*$", "", code))  # 줄 번호는 그대로 둔다
    mains = [f for f in parsed.ext if isinstance(f, c_ast.FuncDef) and f.decl.name == "main"]
    if len(parsed.ext) != 1 or len(mains) != 1:
        raise Unsupported("main 함수 하나만 지원")
    t = _Tracer()
    try:
        t.run(mains[0].body)
    except _Return:
        pass
    return {"code": code, "steps": t.steps, "output": t.out}
