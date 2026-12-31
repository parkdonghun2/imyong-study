# 임용 학습 도우미 (정보·컴퓨터)

정보·컴퓨터 중등 임용 전공 시험을 준비하는 학습 서비스.
기본 개념을 짧게 배우고, 문제를 풀면서 개념을 다시 떠올려 익힌다. C 언어부터 만들고 있다.
계산형 문제는 코드가 수치를 바꿔 출제하고 정답을 계산한다(AI를 쓰지 않는다).
서술형 문제는 AI가 채점 기준별로 충족 정도를 판단하고, 점수는 코드가 계산한다.

## 구성

| 폴더 | 내용 |
|---|---|
| `backend/` | FastAPI. 문제 출제(`app/generators/`), 자동 채점(`app/grading.py`), 단원 지도(`data/curriculum.json`), 개념 학습 내용(`data/concepts.json`), C 코드를 한 줄씩 실행하는 `app/c_tracer.py`, 서술형 문항(`data/essays.json`)과 AI 채점(`app/ai_grader.py`) |
| `frontend/` | Next.js. 단원 지도 화면(`/`), 개념 학습(`/concept`), 문제 풀이 세션(`/session`), 틀린 문제 복습(`/review`), 서술형(`/essay`) |
| `분석/` | 기출 주제 빈도 |
| `일정.md`, `발표.md` | 발표까지의 일정과 발표 목차 |

## 새 컴퓨터에서 시작하기 (Windows)

1. PowerShell에서 필요한 프로그램을 설치한다. 끝나면 PowerShell을 닫고 새로 연다.

   ```powershell
   winget install -e --id Git.Git
   winget install -e --id GitHub.cli
   winget install -e --id OpenJS.NodeJS.LTS
   winget install -e --id astral-sh.uv
   winget install -e --id Anthropic.ClaudeCode
   ```

   Orca는 https://github.com/stablyai/orca 에서 받는다. Python은 `uv`가 알아서 받는다.

2. GitHub에 로그인하고 저장소를 내려받는다(수정한 내용을 올리려면 로그인이 필요하다).

   ```powershell
   gh auth login
   gh repo clone parkdonghun2/imyong-study
   cd imyong-study
   ```

3. 패키지를 설치한다.

   ```powershell
   cd backend
   uv sync
   cd ../frontend
   npm install
   cd ..
   ```

4. API 키를 넣는다. 메모장이 열리면 `OPENAI_API_KEY=` 뒤에 키를 붙이고 저장한다.

   ```powershell
   copy backend/.env.example backend/.env
   notepad backend/.env
   ```

5. Orca에서 `imyong-study` 폴더를 프로젝트로 추가한다.

기출·평가원 원문이 든 `자료/` 폴더는 저장소에 없다. 필요하면 USB 등으로 직접 옮긴다(없어도 서비스는 실행된다).

두 컴퓨터를 오갈 때는 시작 전에 `git pull`, 마친 뒤에 커밋하고 `git push` 한다.

## 실행

`앱켜기.cmd` 를 더블클릭하면 둘 다 켜지고 브라우저가 열린다.
끌 때는 작업 표시줄에 최소화된 검은 창 두 개(`imyong-backend`, `next-server`)를 닫는다.

직접 켜려면 터미널 두 개에서 각각 실행한 뒤 http://localhost:3000 을 연다.

```bash
# 1) 백엔드 (http://localhost:8000, API 문서는 /docs)
cd backend
uv run uvicorn app.main:app --reload --port 8000

# 2) 화면
cd frontend
npm run dev
```

## 풀이 기록

채점 결과는 `backend/data/study.sqlite3` 에 쌓이고, 틀린 문제 복습과 연속 학습일에 쓰인다.
저장소에 올라가지 않으므로 컴퓨터마다 따로 쌓인다. 처음부터 다시 시작하려면 백엔드를 끄고 이 파일을 지운다.

문제는 유형과 seed 로만 기억한다. 생성기의 수치 뽑는 방식을 바꾸면 옛 기록이 다른 문제가 된다.

## C 코드 따라가기

C 문제의 정답과 "한 줄씩 따라가기"는 `c_tracer.py` 가 코드를 직접 실행해서 만든다(AI를 쓰지 않는다).
int 변수와 배열(1·2차원), 포인터, 연산자, if/switch, 반복문, printf("%d") 만 다루고 모르는 문법은 오류를 낸다.
개념은 `data/concepts.json` 의 부분(if, while 등)마다 1분 요약, 예시 코드, 그 개념만 묻는 문제 3개(`c_loops_drill.py`, `c_arrays_drill.py`)로 이루어진다.
개념 코드나 문제 템플릿을 고치면 진짜 C 컴파일러와 결과를 비교한다(처음에는 컴파일러를 내려받아 시간이 걸린다).

```bash
cd backend
uv run --with ziglang python scripts/verify_c.py
```

## AI 서술형 채점

- `backend/.env` 의 `OPENAI_API_KEY` 를 쓴다. 키를 넣은 뒤 서버를 다시 켤 필요는 없다. 키가 없으면 모범답안으로 스스로 채점할 수 있다.
- 기본 모델은 `gpt-6.2-sol` 이다. `OPENAI_MODEL` 로 바꿀 수 있고, 새 모델은 `ai_grader.py` 의 `PRICES` 에 가격을 넣어야 한다.
- 호출 비용을 기록해 하루 5달러(`AI_DAILY_LIMIT_USD`)를 넘을 수 있으면 부르지 않는다. 우리가 계산한 추정값이므로 OpenAI 사이트에도 사용 한도를 걸어 둔다.
- 쓴 답안은 채점을 위해 OpenAI 로 전송된다.
- 문항을 더하려면 `backend/data/essays.json` 에 넣는다. 기출 원문은 싣지 않는다.

## 테스트

```bash
cd backend
uv run pytest
```

`tests/test_exam_2027.py` 는 2027학년도 기출 5문항의 수치를 넣어 계산 코드를 검증한다.

## 문제 유형 추가

1. `backend/app/generators/` 에 모듈을 만든다(`KEY`, `TITLE`, `AREA_ID`, `generate(seed)`).
2. `backend/app/generators/__init__.py` 의 `MODULES` 에 넣는다.
3. `AREA_ID` 는 `data/curriculum.json` 의 영역 id 와 맞춘다. 화면의 단원 지도에 자동으로 붙는다.
