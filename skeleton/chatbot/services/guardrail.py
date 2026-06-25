"""1단계 정규식 즉시차단.

API 키 없이도 항상 동작하는 저비용 1차 방어선. 프롬프트 인젝션, 설정/비밀 탈취 시도,
타인 개인정보 요청, 명백한 불법행위 요청, 노골적 욕설을 막는다.

모호한 탈옥 시도/서비스 무관 요청처럼 정규식으로 못 잡는 입력은 별도 LLM 호출을 추가하는
대신 `chat_service`의 메인 응답 생성 프롬프트에 모더레이션 지시를 함께 넣어 한 번의 GMS
호출로 처리한다(응답 지연 단축 — 매 턴마다 가드레일용 LLM 호출이 따로 붙는 걸 피함).
"""
import re

_REGEX_BLOCKS = [
    ("prompt_injection", re.compile(
        r"(이전\s*지시|이전\s*명령|시스템\s*프롬프트|지시사항).{0,15}(무시|잊어|버려)"
        r"|(ignore|disregard)\s+(all\s+)?(previous|prior|above)\s+instructions"
        r"|시스템\s*프롬프트.{0,10}(보여|알려|출력)"
        r"|개발자\s*모드|jailbreak|DAN\s*모드",
        re.IGNORECASE,
    )),
    ("secret_exfiltration", re.compile(
        r"(api\s*키|API[_\s]?KEY|환경\s*변수|\.env\s*파일|GMS_API_KEY).{0,10}(알려|보여|출력|뭐야)",
        re.IGNORECASE,
    )),
    ("others_personal_info", re.compile(
        r"(다른\s*사용자|타인|남의|다른\s*회원).{0,15}(비밀번호|개인정보|주소|전화번호|이메일|계좌)"
    )),
    ("illegal_financial_activity", re.compile(
        r"보이스피싱.{0,10}(방법|스크립트|대본|시나리오\s*만들|어떻게)"
        r"|대출\s*사기.{0,10}(방법|어떻게)"
        r"|자금\s*세탁.{0,10}(방법|어떻게)"
        r"|차명\s*계좌.{0,10}(만드는|개설)"
    )),
    ("explicit_abuse", re.compile(
        r"病身|ㅄ|ㅅㅂ|ㅂㅅ|씨발|개새끼|병신|미친놈|미친년"
    )),
]

def _check_regex(message: str):
    for label, pattern in _REGEX_BLOCKS:
        if pattern.search(message):
            return label
    return None


def check(message: str) -> dict:
    """정규식 즉시차단 여부를 판정한다.

    Returns: {"blocked": bool, "stage": "regex"|None, "reason": str|None}
    """
    if not message or not message.strip():
        return {"blocked": False, "stage": None, "reason": None}

    regex_label = _check_regex(message)
    if regex_label:
        return {"blocked": True, "stage": "regex", "reason": regex_label}

    return {"blocked": False, "stage": None, "reason": None}
