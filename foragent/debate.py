"""토론 루프: 에이전트들이 차례로 발언하고, 마스터 에이전트가 전체 기록을 받아 결론을 낸다."""

from collections.abc import Callable

Agent = Callable[[str], str]  # 프롬프트를 받아 답변을 돌려주는 함수


def _history(transcript: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"[{name}]\n{text}" for name, text in transcript) or "(아직 발언 없음)"


def debate(topic: str, agents: dict[str, Agent], master: Agent, rounds: int = 2) -> str:
    """라운드마다 모든 에이전트가 앞선 발언을 전부 보고 한 번씩 발언한 뒤, 마스터가 종합한다."""
    transcript: list[tuple[str, str]] = []
    for _ in range(rounds):
        for name, ask in agents.items():
            reply = ask(
                f"주제: {topic}\n\n지금까지의 토론:\n{_history(transcript)}\n\n"
                f"당신은 토론자 '{name}'입니다. 다른 토론자의 주장에서 동의하는 점과 "
                "반박할 점을 짚고, 당신의 입장을 근거와 함께 간결하게 제시하세요."
            )
            transcript.append((name, reply))
    return master(
        f"주제: {topic}\n\n토론자들의 보고:\n{_history(transcript)}\n\n"
        "당신은 마스터 에이전트입니다. 위 보고를 검토해 합의된 점과 남은 쟁점을 정리하고, "
        "가장 타당한 최종 결론을 근거와 함께 제시하세요."
    )
