"""F1306-2 자동차 경로 안내 — Kakao Mobility 길찾기 API 연동.

REST API 키는 프론트엔드에 노출하지 않고 서버에서만 사용한다.
출발지는 클라이언트 입력을 신뢰하지 않고 서버 고정값(멀티캠퍼스 역삼)을 쓴다.

좌표 순서 주의:
  - Kakao Mobility 는 'X,Y' = '경도(lng),위도(lat)' 순서로 받는다.
  - 출발지 origin = "127.039585,37.5012743" (lng,lat)
  - 목적지 destination = "{lng},{lat}"
"""
import requests
from django.conf import settings

KAKAO_DIRECTIONS_URL = 'https://apis-navi.kakaomobility.com/v1/directions'
REQUEST_TIMEOUT = 5  # 초

# 출발지 고정값 (서버에서만 결정 — 클라이언트 입력 무시). X=경도, Y=위도
MULTICAMPUS_YEOKSAM = {
    'name': '멀티캠퍼스 역삼',
    'longitude': 127.039585,  # X
    'latitude': 37.5012743,   # Y
}

# Kakao Mobility result_code → 사용자 안전 메시지
RESULT_CODE_MSG = {
    1: '길찾기 결과를 찾을 수 없습니다.',
    101: '경로 탐색에 실패했습니다.',
    102: '경로 탐색에 실패했습니다.',
    103: '경로 탐색에 실패했습니다.',
    104: '출발지와 목적지가 너무 가깝습니다.',
    105: '출발지 주변에서 도로를 찾지 못했습니다.',
    106: '목적지 주변에서 도로를 찾지 못했습니다.',
    107: '경로가 너무 멀어 탐색할 수 없습니다.',
}
NO_ROUTE_MSG = '선택한 은행까지의 자동차 경로를 찾을 수 없습니다.'


class DirectionsError(Exception):
    """경로 조회 실패. status 는 프론트에 내려줄 HTTP 상태코드."""

    def __init__(self, message, status=502):
        super().__init__(message)
        self.message = message
        self.status = status


def fetch_driving_route(dest_lng, dest_lat, dest_name,
                        origin_lng=None, origin_lat=None, origin_name=None):
    """출발지 → 목적지(은행) 자동차 경로를 조회해 정규화 결과를 반환한다.

    origin_lng/origin_lat: 출발지 좌표(미지정 시 멀티캠퍼스 역삼 기본값).
    dest_lng: 목적지 경도(X), dest_lat: 목적지 위도(Y)
    실패 시 DirectionsError 를 던진다(상세 외부 오류/키는 노출하지 않음).
    """
    api_key = settings.KAKAO_MOBILITY_REST_API_KEY
    if not api_key:
        # 키 미설정 — 내부 사정은 감추고 설정 안내만
        raise DirectionsError('경로 안내 서비스 설정을 확인해 주세요.', status=503)

    # 출발지: 클라이언트가 보낸 현재 위치 사용, 없으면 역삼 기본값으로 폴백
    if origin_lng is None or origin_lat is None:
        origin_lng = MULTICAMPUS_YEOKSAM['longitude']
        origin_lat = MULTICAMPUS_YEOKSAM['latitude']
        origin_name = origin_name or MULTICAMPUS_YEOKSAM['name']
    else:
        origin_name = origin_name or '출발지'

    headers = {
        'Authorization': f'KakaoAK {api_key}',
        'Content-Type': 'application/json',
    }
    params = {
        # X(경도),Y(위도) 순서 + name
        'origin': f"{origin_lng},{origin_lat},name={origin_name}",
        'destination': f"{dest_lng},{dest_lat},name={dest_name}",
        'priority': 'RECOMMEND',
        'summary': 'false',        # 상세 경로 좌표(vertexes)가 필요하므로 false
        'alternatives': 'false',
        'road_details': 'false',
    }

    try:
        resp = requests.get(KAKAO_DIRECTIONS_URL, headers=headers, params=params, timeout=REQUEST_TIMEOUT)
    except requests.Timeout:
        raise DirectionsError('경로 요청 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.', status=504)
    except requests.RequestException:
        raise DirectionsError('경로 안내 서버에 연결하지 못했습니다.', status=502)

    # 외부 응답 본문/키는 사용자에게 그대로 노출하지 않고 상태코드만 안전 메시지로 변환
    if resp.status_code in (401, 403):
        raise DirectionsError('경로 안내 서비스 설정을 확인해 주세요.', status=502)
    if resp.status_code == 429:
        raise DirectionsError('경로 요청이 많습니다. 잠시 후 다시 시도해 주세요.', status=429)
    if resp.status_code != 200:
        raise DirectionsError('경로를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요.', status=502)

    try:
        data = resp.json()
    except ValueError:
        raise DirectionsError('경로 응답을 해석하지 못했습니다.', status=502)

    routes = data.get('routes') or []
    if not routes:
        raise DirectionsError(NO_ROUTE_MSG, status=404)

    route = routes[0]
    result_code = route.get('result_code', -1)
    if result_code != 0:
        raise DirectionsError(RESULT_CODE_MSG.get(result_code, NO_ROUTE_MSG), status=404)

    # 정규화된 안전 응답(상세 경로 좌표 포함)
    return {
        'result_code': 0,
        'result_msg': '길찾기 성공',
        'origin': {'name': origin_name, 'x': origin_lng, 'y': origin_lat},
        'destination': {'name': dest_name, 'x': dest_lng, 'y': dest_lat},
        'summary': route.get('summary'),
        'sections': route.get('sections', []),
    }
