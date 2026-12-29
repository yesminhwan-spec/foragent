# foragent

마스터 에이전트가 목표를 작업으로 나눠 난이도에 맞는 Claude / Gemini 작업자에게 배정하고,
보고를 모아 최종 결론을 내는 최소 뼈대입니다. 끝나면 모델별 토큰 사용량을 보여 줍니다.

## 실행

```bash
uv sync
uv run python -m foragent "목표"               # 작업 분배 방식
uv run python -m foragent --debate "토론 주제"  # 토론 방식
FORAGENT_MASTER=gemini uv run python -m foragent "목표"  # 마스터를 Gemini로 (기본은 Claude)
uv run pytest
```

## API 키

- Claude: `ant auth login`   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
- Gemini: `GEMINI_API_KEY` 환경 변수

## 구조

- `foragent/orchestrate.py` — 계획 → 배정 → 실행 → 종합 (API와 무관, 테스트 대상)
- `foragent/debate.py` — 토론 루프 (API와 무관, 테스트 대상)
- `foragent/agents.py` — Claude / Gemini 어댑터와 토큰 사용량 기록
- `foragent/__main__.py` — 명령줄 진입점. 작업자 구성표(`_workers`)에서 난이도별 모델을 바꿉니다
