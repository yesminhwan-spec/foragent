# foragent

Claude 에이전트와 Gemini 에이전트가 한 주제를 두고 서로의 발언을 보며 토론하고,
마스터 에이전트가 모든 보고를 받아 최종 결론을 내는 최소 뼈대입니다.

## 실행

```bash
uv sync
uv run python -m foragent "토론 주제"
uv run pytest
```

## API 키

- Claude: `ant auth login`   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
- Gemini: `GEMINI_API_KEY` 환경 변수

## 구조

- `foragent/debate.py` — 토론 루프와 마스터 종합 (API와 무관, 테스트 대상)
- `foragent/agents.py` — Claude / Gemini 어댑터
- `foragent/__main__.py` — 명령줄 진입점 (토론자 구성은 여기서 바꿉니다)

모델은 `FORAGENT_CLAUDE_MODEL`, `FORAGENT_GEMINI_MODEL` 환경 변수로 바꿀 수 있습니다
(기본값 `claude-opus-5-6`, `gemini-3.8-flash`).
