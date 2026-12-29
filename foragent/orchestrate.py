"""오케스트레이터: 마스터가 목표를 작업으로 나눠 작업자에게 배정하고, 보고를 모아 결론을 낸다."""

import json

from .debate import Agent


def _parse_plan(text: str, workers: dict, max_tasks: int) -> list[dict]:
    # shortcut: 프롬프트로만 JSON을 요청한다, 파싱 실패가 잦아지면 각 SDK의 structured outputs로 바꿀 것
    try:
        plan = json.loads(text[text.index("[") : text.rindex("]") + 1])
    except ValueError as error:
        raise ValueError(f"마스터의 계획을 JSON으로 읽을 수 없습니다:\n{text}") from error
    if not 1 <= len(plan) <= max_tasks:  # 계획이 폭주해 비용이 불어나는 것을 막는다
        raise ValueError(f"작업 수는 1~{max_tasks}개여야 하는데 {len(plan)}개입니다.")
    for step in plan:
        if not isinstance(step, dict) or not isinstance(step.get("task"), str) or step.get("worker") not in workers:
            raise ValueError(f"계획 항목이 잘못됐습니다: {step!r}")
    return plan


def orchestrate(goal: str, workers: dict[str, tuple[str, Agent]], master: Agent, max_tasks: int = 6) -> str:
    """workers: 이름 -> (마스터에게 보여 줄 설명, 에이전트)."""
    menu = "\n".join(f"- {name}: {description}" for name, (description, _) in workers.items())
    plan = _parse_plan(
        master(
            f"목표: {goal}\n\n작업자 목록:\n{menu}\n\n"
            f"목표를 서로 독립적으로 수행할 수 있는 작업 {max_tasks}개 이하로 나누고, 각 작업을 "
            "감당할 수 있는 가장 저렴한 작업자에게 배정하세요. 다른 말 없이 JSON 배열만 출력하세요: "
            '[{"task": "작업 지시", "worker": "작업자 이름"}]'
        ),
        workers,
        max_tasks,
    )
    # 작업자는 자기 작업만 받는다(다른 보고를 다시 보내지 않아 입력 토큰이 늘지 않는다).
    reports = [
        workers[step["worker"]][1](
            f"전체 목표: {goal}\n\n당신의 작업: {step['task']}\n\n"
            "이 작업만 수행하고, 결과를 핵심 위주로 간결하게 보고하세요."
        )
        for step in plan
    ]
    # 마스터가 자기 계열 모델의 글을 편들지 않도록 보고는 모델 이름 대신 작업 번호로 넘긴다.
    summary = "\n\n".join(
        f"[작업 {number}] {step['task']}\n{report}"
        for number, (step, report) in enumerate(zip(plan, reports), 1)
    )
    return master(
        f"목표: {goal}\n\n작업 보고:\n{summary}\n\n"
        "당신은 마스터 에이전트입니다. 위 보고를 검토해 서로 어긋나는 부분을 짚고, "
        "목표에 대한 최종 결과를 근거와 함께 제시하세요."
    )
