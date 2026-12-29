"""Claude / Gemini 어댑터. 각각 '프롬프트 -> 답변' 함수를 돌려주고, 쓴 토큰을 USAGE에 기록한다."""

import anthropic
from google import genai

USAGE: list[tuple[str, int, int]] = []  # (모델, 입력 토큰, 출력 토큰)


def claude(model: str = "claude-opus-5-6", effort: str = "medium"):
    client = anthropic.Anthropic()
    # 안전 분류기가 거절하면 서버가 대체 모델로 다시 시도한다. Haiku 5.5는 이 기능이 없다.
    fallback = {} if "haiku" in model else {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

    def ask(prompt: str) -> str:
        # 긴 답변에서도 HTTP 타임아웃이 나지 않도록 스트리밍으로 받는다.
        with client.beta.messages.stream(
            model=model,
            max_tokens=64000,
            output_config={"effort": effort},  # 작업 난이도에 맞춰 생각하는 양(=토큰)을 조절
            messages=[{"role": "user", "content": prompt}],
            **fallback,
        ) as stream:
            message = stream.get_final_message()
        USAGE.append((message.model, message.usage.input_tokens, message.usage.output_tokens))
        if message.stop_reason == "refusal":
            raise RuntimeError(f"Claude가 응답을 거절했습니다: {message.stop_details}")
        return "".join(block.text for block in message.content if block.type == "text")

    return ask


def gemini(model: str = "gemini-3.8-flash"):
    client = genai.Client()

    def ask(prompt: str) -> str:
        response = client.models.generate_content(model=model, contents=prompt)
        used = response.usage_metadata
        if used:
            output = (used.candidates_token_count or 0) + (used.thoughts_token_count or 0)
            USAGE.append((model, used.prompt_token_count or 0, output))
        if not response.text:  # 차단되거나 빈 응답이면 조용히 넘어가지 않는다
            raise RuntimeError("Gemini가 빈 응답을 돌려줬습니다.")
        return response.text

    return ask
