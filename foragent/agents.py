"""Claude / Gemini 어댑터. 각각 '프롬프트 -> 답변' 함수를 돌려준다."""

import os

import anthropic
from google import genai

CLAUDE_MODEL = os.environ.get("FORAGENT_CLAUDE_MODEL", "claude-opus-5-6")
GEMINI_MODEL = os.environ.get("FORAGENT_GEMINI_MODEL", "gemini-3.8-flash")


def claude(model: str = CLAUDE_MODEL):
    client = anthropic.Anthropic()

    def ask(prompt: str) -> str:
        # 긴 답변에서도 HTTP 타임아웃이 나지 않도록 스트리밍으로 받는다.
        with client.beta.messages.stream(
            model=model,
            max_tokens=64000,
            output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",  # 안전 분류기가 거절하면 서버가 대체 모델로 다시 시도
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            message = stream.get_final_message()
        if message.stop_reason == "refusal":
            raise RuntimeError(f"Claude가 응답을 거절했습니다: {message.stop_details}")
        return "".join(block.text for block in message.content if block.type == "text")

    return ask


def gemini(model: str = GEMINI_MODEL):
    client = genai.Client()

    def ask(prompt: str) -> str:
        text = client.models.generate_content(model=model, contents=prompt).text
        if not text:  # 차단되거나 빈 응답이면 조용히 넘어가지 않는다
            raise RuntimeError("Gemini가 빈 응답을 돌려줬습니다.")
        return text

    return ask
