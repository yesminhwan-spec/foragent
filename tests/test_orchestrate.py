import pytest

from foragent.orchestrate import orchestrate


def _master(plan_text):
    prompts = []

    def master(prompt):
        prompts.append(prompt)
        return plan_text if len(prompts) == 1 else "final"

    return master, prompts


def _worker(seen, name):
    def ask(prompt):
        seen.append((name, prompt))
        return f"{name}-report"

    return ask


def test_each_worker_gets_only_its_task_and_master_sees_unnamed_reports():
    seen = []
    workers = {"cheap": ("light", _worker(seen, "cheap")), "strong": ("heavy", _worker(seen, "strong"))}
    master, prompts = _master(
        '계획입니다:\n```json\n[{"task": "alpha", "worker": "cheap"}, {"task": "beta", "worker": "strong"}]\n```'
    )

    assert orchestrate("goal", workers, master) == "final"
    assert [name for name, _ in seen] == ["cheap", "strong"]
    assert "alpha" in seen[0][1] and "beta" not in seen[0][1]
    assert "cheap-report" not in seen[1][1]  # 작업자끼리는 서로의 보고를 받지 않는다
    assert "cheap: light" in prompts[0] and "strong: heavy" in prompts[0]
    assert "cheap-report" in prompts[1] and "strong-report" in prompts[1]
    assert '"worker"' not in prompts[1] and "cheap:" not in prompts[1]  # 종합 단계에는 작업자 이름이 없다


@pytest.mark.parametrize(
    "plan_text",
    [
        "계획을 세우지 못했습니다",
        "[]",
        '[{"task": "alpha", "worker": "nobody"}]',
        '[{"task": 1, "worker": "cheap"}]',
        "[" + ", ".join(['{"task": "t", "worker": "cheap"}'] * 3) + "]",
    ],
)
def test_bad_plan_is_rejected_before_any_worker_runs(plan_text):
    seen = []
    master, _ = _master(plan_text)
    with pytest.raises(ValueError):
        orchestrate("goal", {"cheap": ("light", _worker(seen, "cheap"))}, master, max_tasks=2)
    assert seen == []
