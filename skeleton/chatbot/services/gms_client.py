"""GMS(SSAFY 게이트웨이) OpenAI 호환 chat completions 래퍼.

GMS 스펙 예시(curl)는 system 대신 role: "developer"를 1번째 지시 메시지에 사용하므로
그대로 따른다. 메인 프로젝트 community/llm.py의 _build_llm_client() 패턴과 동일하게
OpenAI SDK의 base_url만 GMS로 교체해서 사용한다.
"""
import json

from django.conf import settings
from openai import OpenAI

_client = None


def _get_client():
    global _client
    if _client is None:
        if not settings.GMS_API_KEY:
            return None
        _client = OpenAI(api_key=settings.GMS_API_KEY, base_url=settings.GMS_BASE_URL)
    return _client


def chat(developer_prompt: str, history: list[dict], json_mode: bool = False) -> str | None:
    """developer 지시 프롬프트 + 대화 history(role/content dict 리스트)로 GMS를 호출하고
    응답 텍스트를 반환한다. 클라이언트 미설정(API 키 없음) 또는 호출 실패 시 None.
    """
    client = _get_client()
    if client is None:
        return None

    messages = [{"role": "developer", "content": developer_prompt}, *history]

    # gpt-5 계열은 기본적으로 내부 추론(reasoning)을 거쳐 단순 분류/생성에도 지연이 크다(실측
    # 약 10~18초). "minimal"까지 낮추면 더 빨라지지만(~2초) 거절 판단 같은 지시 준수가
    # 느슨해지는 경향이 있어, 속도와 가드레일 신뢰도의 균형점으로 "low"를 쓴다(~3~4초).
    kwargs = {"model": settings.CHAT_MODEL, "messages": messages, "reasoning_effort": "low"}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        resp = client.chat.completions.create(**kwargs)
        return resp.choices[0].message.content
    except Exception as e:  # noqa: BLE001 — 외부 API 호출 실패는 전부 안전하게 None 처리
        print(f"[GMS 호출 실패] {e}")
        return None


def chat_json(developer_prompt: str, history: list[dict]) -> dict | None:
    """chat()을 JSON 모드로 호출하고 파싱까지 수행. 파싱 실패 시 None."""
    raw = chat(developer_prompt, history, json_mode=True)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        print(f"[GMS 응답 JSON 파싱 실패] {raw!r}")
        return None
