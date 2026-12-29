import os
import sys

from .agents import USAGE, claude, gemini
from .debate import debate
from .orchestrate import orchestrate

USAGE_TEXT = '사용법: uv run python -m foragent [--debate] "목표 또는 토론 주제"'


def _loud(name, ask):
    """답변이 나오는 대로 화면에 보여준다."""

    def wrapped(prompt: str) -> str:
        reply = ask(prompt)
        print(f"\n[{name}]\n{reply}", flush=True)
        return reply

    return wrapped


def _workers():
    """작업자 구성표. 모델이나 난이도 구분을 바꾸려면 여기만 고치면 된다."""
    roster = {
        "claude-light": ("분류·요약·조회 같은 가벼운 작업. 가장 저렴", claude("claude-haiku-5-5", "low")),
        "gemini-light": ("분류·요약·조회 같은 가벼운 작업. 가장 저렴", gemini("gemini-3.5-flash-lite")),
        "claude-medium": ("일반적인 작성·검토. 중간 비용", claude("claude-sonnet-5-6", "medium")),
        "gemini-medium": ("일반적인 작성·검토. 중간 비용", gemini("gemini-3.6-flash")),
        "claude-heavy": ("어려운 설계·추론. 가장 비쌈", claude("claude-opus-5-6", "high")),
        "gemini-heavy": ("어려운 설계·추론. 가장 비쌈", gemini("gemini-3.8-flash")),
    }
    return {name: (description, _loud(name, ask)) for name, (description, ask) in roster.items()}


def main() -> None:
    args = sys.argv[1:]
    as_debate = args[:1] == ["--debate"]
    goal = " ".join(args[as_debate:]).strip()
    if not goal:
        sys.exit(USAGE_TEXT)
    if os.environ.get("FORAGENT_MASTER") == "gemini":
        master = gemini("gemini-3.8-flash")
    else:
        master = claude("claude-opus-5-6", "high")
    if as_debate:
        debaters = {"Claude": _loud("Claude", claude()), "Gemini": _loud("Gemini", gemini())}
        result = debate(goal, debaters, master)
    else:
        result = orchestrate(goal, _workers(), master)
    print("\n=== 마스터 에이전트 결론 ===\n" + result)
    print("\n=== 토큰 사용량 (입력 / 출력) ===")
    for model in sorted({model for model, _, _ in USAGE}):
        used = [(i, o) for m, i, o in USAGE if m == model]
        print(f"{model}: {sum(i for i, _ in used)} / {sum(o for _, o in used)}")


if __name__ == "__main__":
    main()
