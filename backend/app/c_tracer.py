"""짧은 C 코드를 한 줄씩 실행하며 변수 값과 출력을 기록한다.

학습용 코드에 필요한 문법만 다룬다: int 변수, int 배열(1·2차원), int 를 가리키는 포인터, 연산자, if/switch/for/while/do-while, break/continue, printf("%d").
모르는 문법이나 결과가 정해지지 않는 코드(초기화하지 않은 변수, 오버플로, 배열 범위를 벗어난 접근 등)는 틀리게 실행하지 않고 Unsupported 를 낸다.
결과가 실제 C 와 같은지는 scripts/verify_c.py 로 진짜 컴파일러와 비교한다.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from math import prod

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


@dataclass(eq=False)
class _Var:
    """변수 하나. 배열이면 cells 에 모든 칸을 한 줄로 늘어놓는다. level 은 포인터의 * 개수(int 는 0)."""
    name: str
    level: int
    dims: tuple[int, ...]
    cells: list


@dataclass(frozen=True)
class _Ptr:
    """var 의 index 번째 칸을 가리키는 값. shape 가 있으면 2차원 배열의 한 행을 가리킨다. lo~hi 는 움직일 수 있는 범위."""
    var: _Var
    index: int
    shape: tuple[int, ...]
    lo: int
    hi: int

    def move(self, n: int) -> _Ptr:
        index = self.index + n * prod(self.shape)
        if not self.lo <= index <= self.hi:
            raise Unsupported("배열 범위를 벗어난 포인터")
        return _Ptr(self.var, index, self.shape, self.lo, self.hi)

    def label(self) -> str:
        name = self.var.name
        rest, index = self.var.dims, self.index
        for n in range(len(rest)):
            size = prod(rest[n + 1:])
            name += f"[{index // size}]"
            index %= size
        return name


def _show(value) -> str:
    return "?" if value is None else f"→ {value.label()}" if isinstance(value, _Ptr) else str(value)


def _show_var(var: _Var) -> str:
    def group(cells, dims):
        if not dims:
            return _show(cells[0])
        size = prod(dims[1:])
        return "{" + ", ".join(group(cells[i:i + size], dims[1:]) for i in range(0, len(cells), size)) + "}"
    return group(var.cells, var.dims)


class _Tracer:
    def __init__(self) -> None:
        self.scopes: list[dict[str, _Var]] = []
        self.changed: _Ptr | None = None  # 마지막으로 값이 바뀐 칸
        self.steps: list[dict] = []
        self.out = ""
        self.gen = c_generator.CGenerator()

    # 기록 ---------------------------------------------------------------

    def step(self, node: c_ast.Node, note: str) -> None:
        if len(self.steps) >= MAX_STEPS:
            raise Unsupported("실행 단계가 너무 많음")
        shown: dict[str, _Var] = {}
        for scope in self.scopes:
            shown.update(scope)
        self.steps.append({"line": node.coord.line, "note": note, "out": self.out,
                           "vars": [{"name": k, "value": _show_var(v)} for k, v in shown.items()]})

    def src(self, node: c_ast.Node) -> str:
        return self.gen.visit(node)

    # 변수 ---------------------------------------------------------------

    def _var(self, name: str) -> _Var:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise Unsupported(f"선언하지 않은 이름: {name}")

    def _place(self, e: c_ast.Node) -> _Ptr:
        """식이 뜻하는 칸(값을 넣거나 주소를 구할 곳). 배열 이름이면 그 배열 전체를 뜻하는 shape 가 남는다."""
        if isinstance(e, c_ast.ID):
            var = self._var(e.name)
            return _Ptr(var, 0, var.dims, 0, len(var.cells))
        if isinstance(e, c_ast.UnaryOp) and e.op == "*":
            at = self.eval(e.expr)
        elif isinstance(e, c_ast.ArrayRef):
            at = self.eval(e.name)
            if isinstance(at, _Ptr):
                at = at.move(self.num(e.subscript))
        else:
            raise Unsupported("변수가 아닌 곳")
        if not isinstance(at, _Ptr):
            raise Unsupported("포인터가 아닌 값에 * 나 [] 를 씀")
        if at.index >= at.hi:
            raise Unsupported("배열 범위를 벗어난 접근")
        return at

    def _load(self, place: _Ptr):
        if place.shape:  # 배열은 첫 칸을 가리키는 포인터로 바뀐다
            return _Ptr(place.var, place.index, place.shape[1:], place.index, place.index + prod(place.shape))
        value = place.var.cells[place.index]
        if value is None:
            raise Unsupported(f"초기화하지 않은 변수: {place.label()}")
        return value

    def _store(self, place: _Ptr, value):
        if place.shape:
            raise Unsupported("배열 전체에 저장")
        self._check_type(place.var.level, value)
        place.var.cells[place.index] = value
        self.changed = place
        return value

    @staticmethod
    def _check_type(level: int, value) -> None:
        actual = value.var.level + 1 if isinstance(value, _Ptr) else 0
        if actual != level or (isinstance(value, _Ptr) and value.shape):
            raise Unsupported("자료형이 맞지 않는 저장")

    @staticmethod
    def _int(value: int) -> int:
        if not INT_MIN <= value <= INT_MAX:
            raise Unsupported("int 범위를 넘음")
        return value

    # 식 -----------------------------------------------------------------

    def num(self, e: c_ast.Node) -> int:
        value = self.eval(e)
        if isinstance(value, _Ptr):
            raise Unsupported("정수가 필요한 곳에 포인터를 씀")
        return value

    def binary(self, op: str, a, b):
        if not isinstance(a, _Ptr) and not isinstance(b, _Ptr):
            return self._int(_BINARY[op](a, b))
        if isinstance(a, _Ptr) and isinstance(b, _Ptr):
            if a.var is b.var and a.shape == b.shape:
                if op == "-":
                    return (a.index - b.index) // prod(a.shape)
                if op in ("<", "<=", ">", ">=", "==", "!="):
                    return _BINARY[op](a.index, b.index)
        elif op == "+":
            return a.move(b) if isinstance(a, _Ptr) else b.move(a)
        elif op == "-" and isinstance(a, _Ptr):
            return a.move(-b)
        raise Unsupported("지원하지 않는 포인터 계산")

    def eval(self, e: c_ast.Node):
        """식의 값. 정수이거나 _Ptr 이다."""
        if isinstance(e, c_ast.Constant) and e.type == "int":
            if not re.fullmatch(r"0|[1-9]\d*", e.value):
                raise Unsupported(f"지원하지 않는 정수 표기: {e.value}")
            return self._int(int(e.value))
        if isinstance(e, (c_ast.ID, c_ast.ArrayRef)) or (isinstance(e, c_ast.UnaryOp) and e.op == "*"):
            return self._load(self._place(e))
        if isinstance(e, c_ast.BinaryOp):
            if e.op == "&&":
                return int(bool(self.num(e.left)) and bool(self.num(e.right)))
            if e.op == "||":
                return int(bool(self.num(e.left)) or bool(self.num(e.right)))
            if e.op in _BINARY:
                return self.binary(e.op, self.eval(e.left), self.eval(e.right))
        if isinstance(e, c_ast.UnaryOp):
            if e.op in ("++", "--", "p++", "p--"):
                place = self._place(e.expr)
                old = self._load(place)
                new = self._store(place, self.binary("+", old, 1 if "++" in e.op else -1))
                return old if e.op.startswith("p") else new
            if e.op == "&":
                place = self._place(e.expr)
                if place.shape:
                    raise Unsupported("배열 전체의 주소")
                return place
            if e.op in ("-", "+", "!"):
                v = self.num(e.expr)
                return self._int({"-": -v, "+": v, "!": int(not v)}[e.op])
        if isinstance(e, c_ast.Assignment):
            value = self.eval(e.rvalue)
            place = self._place(e.lvalue)
            if e.op != "=":
                op = e.op[:-1]
                if op not in ("+", "-", "*", "/", "%"):
                    raise Unsupported(f"지원하지 않는 연산자: {e.op}")
                value = self.binary(op, self._load(place), value)
            return self._store(place, value)
        if isinstance(e, c_ast.TernaryOp):
            return self.eval(e.iftrue if self.num(e.cond) else e.iffalse)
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
        if not isinstance(e, c_ast.Assignment) and not (isinstance(e, c_ast.UnaryOp) and e.op in ("++", "--", "p++", "p--")):
            raise Unsupported("값을 바꾸지 않는 식")
        self.eval(e)
        place = self.changed
        value = _show(place.var.cells[place.index])
        self.step(e, f"{self.src(e)}  →  {place.label()}" + (f" 가 {value[2:]} 을(를) 가리킴" if value.startswith("→") else f" = {value}"))

    def printf(self, call: c_ast.FuncCall) -> None:
        args = call.args.exprs if call.args else []
        if not isinstance(call.name, c_ast.ID) or call.name.name != "printf" or not args \
                or not isinstance(args[0], c_ast.Constant) or args[0].type != "string":
            raise Unsupported("printf 가 아닌 함수")
        fmt = ast.literal_eval(args[0].value)
        values = [self.num(a) for a in args[1:]]
        if fmt.replace("%d", "").count("%") or fmt.count("%d") != len(values):
            raise Unsupported("지원하지 않는 printf 서식")
        text = "".join(p + (str(values[i]) if i < len(values) else "") for i, p in enumerate(fmt.split("%d")))
        self.out += text
        shown = text.replace("\n", "⏎")
        self.step(call, f"출력: {shown}" + ("  (⏎는 줄바꿈)" if "\n" in text else ""))

    def declare(self, d: c_ast.Decl) -> None:
        if d.storage or d.quals:
            raise Unsupported("int 가 아닌 선언")
        dims, level, kind = [], 0, d.type
        while isinstance(kind, c_ast.ArrayDecl):
            dims.append(None if kind.dim is None else self.num(kind.dim))
            kind = kind.type
        while isinstance(kind, c_ast.PtrDecl):
            level, kind = level + 1, kind.type
        if not isinstance(kind, c_ast.TypeDecl) or getattr(kind.type, "names", None) != ["int"] or len(dims) > 2:
            raise Unsupported("int 가 아닌 선언")
        if dims:
            self.declare_array(d, dims, level)
            return
        value = self.eval(d.init) if d.init is not None else None
        if value is not None:
            self._check_type(level, value)
        self.scopes[-1][d.name] = _Var(d.name, level, (), [value])
        what = "포인터" if level else "변수"
        if value is None:
            told = " (아직 값을 모름)"
        elif level:
            told = f"  →  {d.name} 가 {value.label()} 을(를) 가리킴"
        else:
            told = f"  →  {d.name} = {value}"
        self.step(d, f"{what} {d.name} 만들기{told}")

    def declare_array(self, d: c_ast.Decl, dims: list, level: int) -> None:
        if d.init is not None and not isinstance(d.init, c_ast.InitList):
            raise Unsupported("지원하지 않는 배열 초기화")
        if dims[0] is None:
            if d.init is None:
                raise Unsupported("크기를 모르는 배열")
            dims[0] = len(d.init.exprs)
        if any(n is None or n < 1 for n in dims):
            raise Unsupported("배열 크기가 올바르지 않음")

        def fill(init: c_ast.Node, rest: list) -> list:
            if not rest:
                value = self.eval(init)
                self._check_type(level, value)
                return [value]
            if not isinstance(init, c_ast.InitList) or len(init.exprs) > rest[0]:
                raise Unsupported("지원하지 않는 배열 초기화")
            cells = [c for x in init.exprs for c in fill(x, rest[1:])]
            missing = prod(rest) - len(cells)
            if missing and level:
                raise Unsupported("널 포인터")
            return cells + [0] * missing  # 덜 적은 칸은 0 이 된다

        cells = fill(d.init, dims) if d.init is not None else [None] * prod(dims)
        var = self.scopes[-1][d.name] = _Var(d.name, level, tuple(dims), cells)
        self.step(d, f"배열 {d.name} 만들기  →  {_show_var(var)}" + ("" if d.init is not None else " (아직 값을 모름)"))

    def condition(self, node: c_ast.Node, cond: c_ast.Node | None, yes: str, no: str) -> bool:
        if cond is None:
            return True
        ok = bool(self.num(cond))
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
        value = self.num(s.cond)
        items = s.stmt.block_items or []
        if not all(isinstance(i, (c_ast.Case, c_ast.Default)) for i in items):
            raise Unsupported("case 밖의 문장")
        start = next((n for n, i in enumerate(items) if isinstance(i, c_ast.Case) and self.num(i.expr) == value), None)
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
