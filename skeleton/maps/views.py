"""F1306-2 경로 안내 프록시 뷰.

프론트엔드는 목적지 좌표/이름만 보내고, 출발지·REST 키는 서버가 결정한다.
GET /maps/api/directions/?destination_x=<경도>&destination_y=<위도>&destination_name=<은행명>
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .services import fetch_driving_route, DirectionsError

MAX_NAME_LEN = 100


@api_view(['GET'])
@permission_classes([AllowAny])
def directions(request):
    raw_x = request.query_params.get('destination_x')  # 경도(lng)
    raw_y = request.query_params.get('destination_y')  # 위도(lat)
    name = (request.query_params.get('destination_name') or '선택 은행').strip()

    # 1) 목적지 좌표 존재 검증
    if raw_x in (None, '') or raw_y in (None, ''):
        return Response({'error': '목적지 좌표가 없습니다.'}, status=400)

    # 2) 숫자 검증
    try:
        dest_lng = float(raw_x)
        dest_lat = float(raw_y)
    except (TypeError, ValueError):
        return Response({'error': '목적지 좌표가 올바르지 않습니다.'}, status=400)

    # 3) 범위 검증 (경도 -180~180, 위도 -90~90)
    if not (-180.0 <= dest_lng <= 180.0) or not (-90.0 <= dest_lat <= 90.0):
        return Response({'error': '목적지 좌표 범위가 올바르지 않습니다.'}, status=400)

    # 4) 목적지명 길이 보정
    if len(name) > MAX_NAME_LEN:
        name = name[:MAX_NAME_LEN]

    # 5) 출발지 좌표(선택) — 현재 위치 기준 경로. 미제공 시 services 가 역삼으로 폴백.
    raw_ox = request.query_params.get('origin_x')  # 경도(lng)
    raw_oy = request.query_params.get('origin_y')  # 위도(lat)
    origin_name = (request.query_params.get('origin_name') or '').strip() or None
    origin_lng = origin_lat = None
    if raw_ox not in (None, '') and raw_oy not in (None, ''):
        try:
            origin_lng = float(raw_ox)
            origin_lat = float(raw_oy)
        except (TypeError, ValueError):
            return Response({'error': '출발지 좌표가 올바르지 않습니다.'}, status=400)
        if not (-180.0 <= origin_lng <= 180.0) or not (-90.0 <= origin_lat <= 90.0):
            return Response({'error': '출발지 좌표 범위가 올바르지 않습니다.'}, status=400)
    if origin_name and len(origin_name) > MAX_NAME_LEN:
        origin_name = origin_name[:MAX_NAME_LEN]

    try:
        result = fetch_driving_route(dest_lng, dest_lat, name, origin_lng, origin_lat, origin_name)
    except DirectionsError as e:
        return Response({'error': e.message}, status=e.status)
    except Exception:
        # 예기치 못한 내부 오류 — 스택/상세는 노출하지 않음
        return Response({'error': '경로 안내 처리 중 오류가 발생했습니다.'}, status=500)

    return Response(result)
