from foragent.debate import debate


def test_agents_take_turns_and_master_gets_every_report():
    calls: list[tuple[str, str]] = []

    def fake(name):
        def ask(prompt):
            calls.append((name, prompt))
            return f"{name}-{sum(n == name for n, _ in calls)}"

        return ask

    master_prompts = []

    def master(prompt):
        master_prompts.append(prompt)
        return "final"

    result = debate("topic", {"a": fake("a"), "b": fake("b")}, master, rounds=2)

    assert result == "final"
    assert [name for name, _ in calls] == ["a", "b", "a", "b"]
    assert "a-1" not in calls[0][1] and "a-1" in calls[1][1]  # b는 a의 발언을 보고 말한다
    assert len(master_prompts) == 1
    assert all(s in master_prompts[0] for s in ("topic", "a-1", "b-1", "a-2", "b-2"))
