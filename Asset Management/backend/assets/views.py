import uuid
from collections import defaultdict

from django.conf import settings
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db.models import Sum
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Asset, AssetSnapshotLog
from .serializers import (
    AssetSerializer,
    AssetSnapshotLogSerializer,
    OCRConfirmSerializer,
)
from .services.gemini_ocr import GeminiOCRError, extract_assets_from_image

UPLOAD_CACHE_PREFIX = 'asset_upload:'
UPLOAD_CACHE_TIMEOUT = 30 * 60  # 30분


def _asset_lookup_key(item):
    # institution은 로고만 있는 항목에서 OCR마다 추출값이 달라질 수 있어 업서트 키에서 제외.
    return (item['category'], item['item_name'])


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def asset_list_create(request):
    if request.method == 'GET':
        qs = Asset.objects.filter(user=request.user)
        category = request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)
        return Response(AssetSerializer(qs, many=True).data)

    serializer = AssetSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if Asset.objects.filter(
        user=request.user,
        category=serializer.validated_data['category'],
        item_name=serializer.validated_data['item_name'],
    ).exists():
        return Response({'detail': '이미 동일한 자산 항목이 존재합니다.'}, status=status.HTTP_409_CONFLICT)
    serializer.save(user=request.user)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def asset_detail(request, pk):
    try:
        asset = Asset.objects.get(pk=pk, user=request.user)
    except Asset.DoesNotExist:
        return Response({'detail': '해당 자산을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        asset.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = AssetSerializer(asset, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ocr_upload(request):
    image = request.FILES.get('image')
    if image is None:
        return Response({'detail': '이미지 파일(image)이 필요합니다.'}, status=status.HTTP_400_BAD_REQUEST)
    if not (image.content_type or '').startswith('image/'):
        return Response({'detail': '이미지 파일만 업로드할 수 있습니다.'}, status=status.HTTP_400_BAD_REQUEST)
    if image.size > settings.ASSET_UPLOAD_MAX_BYTES:
        return Response({'detail': '이미지 용량이 너무 큽니다 (최대 10MB).'}, status=status.HTTP_400_BAD_REQUEST)

    image_bytes = image.read()

    try:
        items = extract_assets_from_image(image_bytes, image.content_type)
    except GeminiOCRError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

    upload_id = uuid.uuid4().hex
    ext = (image.name.rsplit('.', 1)[-1] if '.' in image.name else 'png')
    saved_path = default_storage.save(
        f'asset_uploads/pending/{upload_id}.{ext}', ContentFile(image_bytes)
    )
    cache.set(
        UPLOAD_CACHE_PREFIX + upload_id,
        {'image_path': saved_path, 'raw_items': items},
        timeout=UPLOAD_CACHE_TIMEOUT,
    )

    existing = {
        _asset_lookup_key({'category': a.category, 'item_name': a.item_name}): a.amount
        for a in Asset.objects.filter(user=request.user)
    }

    preview_items = []
    for item in items:
        key = _asset_lookup_key(item)
        is_update = key in existing
        preview_items.append({
            **item,
            'is_update': is_update,
            'existing_amount': existing.get(key),
        })

    return Response({'upload_id': upload_id, 'items': preview_items})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ocr_confirm(request):
    serializer = OCRConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    upload_id = serializer.validated_data['upload_id']
    items = serializer.validated_data['items']

    cached = cache.get(UPLOAD_CACHE_PREFIX + upload_id)
    if cached is None:
        return Response(
            {'detail': '업로드 세션이 만료되었습니다. 이미지를 다시 업로드해주세요.'},
            status=status.HTTP_410_GONE,
        )

    created_count = 0
    updated_count = 0
    for item in items:
        _, created = Asset.objects.update_or_create(
            user=request.user,
            category=item['category'],
            item_name=item['item_name'],
            defaults={
                'group': item.get('group', ''),
                'institution': item.get('institution', ''),
                'asset_type': item.get('asset_type', Asset.AssetType.OTHER),
                'amount': item['amount'],
                'quantity': item.get('quantity'),
                'current_price': item.get('current_price'),
                # memo는 사용자가 직접 작성하는 필드라 OCR 재업로드로 덮어쓰지 않음
            },
        )
        created_count += 1 if created else 0
        updated_count += 0 if created else 1

    all_assets = Asset.objects.filter(user=request.user)
    total_amount = all_assets.aggregate(total=Sum('amount'))['total'] or 0
    category_totals = {
        row['category']: row['total']
        for row in all_assets.values('category').annotate(total=Sum('amount'))
    }

    snapshot = AssetSnapshotLog.objects.create(
        user=request.user,
        total_amount=total_amount,
        category_totals=category_totals,
        source_image=cached['image_path'],
        raw_ocr_json=cached['raw_items'],
    )
    cache.delete(UPLOAD_CACHE_PREFIX + upload_id)

    return Response({
        'created': created_count,
        'updated': updated_count,
        'total_amount': total_amount,
        'category_totals': category_totals,
        'snapshot': AssetSnapshotLogSerializer(snapshot).data,
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    assets = list(Asset.objects.filter(user=request.user))
    total_amount = sum(a.amount for a in assets)
    category_totals = defaultdict(int)
    # (category, asset_type, label) 조합으로 키를 잡는다. 세부 비중 태그를 "유형"(예금/주식 등)
    # 기준으로 보여주려면 asset_type을 같이 묶어야 하고, label만 쓰면 서로 다른 카테고리의
    # "기타" 항목이 같은 문자열이라 잘못 합산되는 문제도 같이 막아준다.
    breakdown_totals = defaultdict(int)
    for asset in assets:
        category_totals[asset.category] += asset.amount
        is_itemized = asset.asset_type in Asset.ITEMIZED_TYPES
        label = asset.item_name if is_itemized else asset.get_asset_type_display()
        breakdown_totals[(asset.category, asset.asset_type, label)] += asset.amount

    detailed_breakdown = [
        {
            'category': category,
            'category_display': Asset.Category(category).label,
            'asset_type': asset_type,
            'asset_type_display': Asset.AssetType(asset_type).label,
            'label': label,
            'amount': amount,
        }
        for (category, asset_type, label), amount in sorted(breakdown_totals.items(), key=lambda kv: kv[1], reverse=True)
    ]

    logs = list(AssetSnapshotLog.objects.filter(user=request.user).order_by('captured_at'))
    trend = [
        {
            'captured_at': log.captured_at,
            'total_amount': log.total_amount,
            'category_totals': log.category_totals,
        }
        for log in logs
    ]

    previous_total = logs[-2].total_amount if len(logs) >= 2 else None
    diff_amount = None
    diff_percent = None
    if previous_total is not None:
        diff_amount = total_amount - previous_total
        diff_percent = round((diff_amount / previous_total) * 100, 1) if previous_total else None

    return Response({
        'total_amount': total_amount,
        'category_totals': dict(category_totals),
        'detailed_breakdown': detailed_breakdown,
        'diff_amount': diff_amount,
        'diff_percent': diff_percent,
        'trend': trend,
        'last_updated': logs[-1].captured_at if logs else None,
    })
