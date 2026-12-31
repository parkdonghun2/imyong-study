"""c_tracer 의 실행 결과가 진짜 C 컴파일러와 같은지 비교한다. 새 템플릿이나 개념 코드를 넣으면 실행한다.

실행: uv run --with ziglang python scripts/verify_c.py
프로그램마다 main 을 다른 이름으로 바꿔 한 파일에 모으고 한 번만 컴파일한다.
"""
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app import concepts  # noqa: E402
from app.c_tracer import trace  # noqa: E402
from app.generators import c_arrays_drill, c_arrays_hard, c_loops, c_loops_drill  # noqa: E402

codes = [p["code"] for c in concepts.load().values() for p in c["parts"]]
codes += [c_loops.make_code(t, seed)[0] for t in (c_loops.EASY, c_loops.HARD) for seed in range(400)]
codes += [c_loops_drill.make_code(seed)[1] for seed in range(1500)]
codes += [c_arrays_drill.make_code(seed)[1] for seed in range(1200)]
codes += [c_loops.make_code(c_arrays_hard.TEMPLATES, seed)[0] for seed in range(400)]
codes = list(dict.fromkeys(codes))

source = ["#include <stdio.h>"]
source += [c.replace("#include <stdio.h>", "").replace("int main(void)", f"int prog{i}(void)") for i, c in enumerate(codes)]
source.append("int main(void) {\n" + "\n".join(f'prog{i}(); printf("\\x1e");' for i in range(len(codes))) + "\nreturn 0;\n}")

with tempfile.TemporaryDirectory() as tmp:
    src, exe = pathlib.Path(tmp, "all.c"), pathlib.Path(tmp, "all.exe")
    src.write_text("\n".join(source), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-Wall", "-Werror", "-Wno-implicit-fallthrough", "-o", str(exe), str(src)], check=True)
    real = subprocess.run([str(exe)], capture_output=True, check=True).stdout.decode().replace("\r\n", "\n").split("\x1e")[:-1]

bad = [(c, r, trace(c)["output"]) for c, r in zip(codes, real, strict=True) if r != trace(c)["output"]]
for code, r, ours in bad[:3]:
    print(code, "\n실제:", repr(r), "\n우리:", repr(ours), "\n")
print(f"{len(codes)}개 중 {len(bad)}개가 다름")
sys.exit(bool(bad))
