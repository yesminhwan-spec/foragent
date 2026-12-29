import sys

from .agents import claude, gemini
from .debate import debate


def _loud(name, ask):
    """발언이 나오는 대로 화면에 보여준다."""

    def wrapped(prompt: str) -> str:
        reply = ask(prompt)
        print(f"\n[{name}]\n{reply}", flush=True)
        return reply

    return wrapped


def main() -> None:
    topic = " ".join(sys.argv[1:]).strip()
    if not topic:
        sys.exit('사용법: uv run python -m foragent "토론 주제"')
    agents = {"Claude": _loud("Claude", claude()), "Gemini": _loud("Gemini", gemini())}
    print("\n=== 마스터 에이전트 결론 ===\n" + debate(topic, agents, master=claude()))


if __name__ == "__main__":
    main()
