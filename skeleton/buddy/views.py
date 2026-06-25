from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.templatetags.static import static
from .models import Pet
from django.contrib import messages
from community.llm import get_finance_news_top10, get_pet_news, get_pet_recommendation, process_command

# DRF imports
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializers import PetSerializer


# 강아지 전용 옷 및 신발 데이터
CLOTHES_ITEMS = {
    'bow': {'name': '리본', 'icon': '🎀', 'price': 50},
    'jacket': {'name': '청자켓', 'icon': '🧥', 'price': 100},
}

BACKGROUND_ITEMS = {
    'background_01': {'name': '기본 마당', 'image': 'buddy/image/BUDDY_background_01.png', 'price': 0},
    'background_02': {'name': '싱그러운 마당', 'image': 'buddy/image/BUDDY_background_02.png', 'price': 80},
    'background_03': {'name': '노을 마당', 'image': 'buddy/image/BUDDY_background_03.png', 'price': 80},
    'background_04': {'name': '밤하늘 마당', 'image': 'buddy/image/BUDDY_background_04.png', 'price': 80},
}


def _pet_items(pet):
    return pet.items if isinstance(pet.items, list) else []


def _owns_background(pet, background_id):
    return background_id == 'background_01' or background_id in _pet_items(pet)


def _background_image_url(background_id):
    background = BACKGROUND_ITEMS.get(background_id, BACKGROUND_ITEMS['background_01'])
    image_url = static(background['image'])
    return image_url if image_url.startswith('/') else f'/{image_url}'


# 신문 읽기·유튜브 시청으로 하루에 얻을 수 있는 먹이/장난감 상한
DAILY_FOOD_CAP = 5
DAILY_TOY_CAP = 5


def _grant_activity_rewards(pet):
    """신문 읽기/유튜브 시청 등 학습 활동 보상으로 먹이·장난감을 1개씩 지급한다.
    하루 상한(DAILY_*_CAP)에 도달하면 더 주지 않는다. 실제 지급한 개수를 반환한다."""
    pet.check_daily_reset()
    granted_food = 1 if pet.food_earned_today < DAILY_FOOD_CAP else 0
    granted_toys = 1 if pet.toys_earned_today < DAILY_TOY_CAP else 0
    if granted_food:
        pet.food_count += 1
        pet.food_earned_today += 1
    if granted_toys:
        pet.toys_count += 1
        pet.toys_earned_today += 1
    if granted_food or granted_toys:
        pet.save()
    return granted_food, granted_toys


@login_required
def index(request):
    """나의 반려견 메인 화면"""
    pet = getattr(request.user, 'pet', None)
    max_exp = pet.level * 100 if pet else 100
    
    # 현재 장착 중인 아이템 ID
    equipped_id = pet.equipped_item if pet else None
    equipped_icon = CLOTHES_ITEMS[equipped_id]['icon'] if equipped_id in CLOTHES_ITEMS else None
    equipped_background_id = pet.equipped_background if pet else 'background_01'
    current_background = BACKGROUND_ITEMS.get(equipped_background_id, BACKGROUND_ITEMS['background_01'])

    context = {
        'pet': pet,
        'max_exp': max_exp,
        'equipped_id': equipped_id,
        'equipped_icon': equipped_icon,
        'current_background': current_background,
    }
    return render(request, 'buddy/index.html', context)

@login_required
def adopt(request):
    """반려견 입양 (100포인트 소모)"""
    if hasattr(request.user, 'pet'):
        messages.warning(request, "이미 반려견이 있다 멍!")
        return redirect('buddy:index')
    
    if request.user.points < 100:
        messages.error(request, "입양하려면 100포인트가 필요하다 멍! 퀴즈를 더 풀어보자.")
        return redirect('quiz:index')
    
    pet_name = request.POST.get('pet_name', '퍼플독')
    # 포인트 차감 및 반려견 생성
    request.user.points -= 100
    request.user.has_pet = True
    request.user.pet_name = pet_name
    request.user.save()
    
    Pet.objects.create(user=request.user, name=pet_name)
    messages.success(request, f"축하한다 멍! {pet_name}과(와) 이제 가족이다 멍!")
    return redirect('buddy:index')

@login_required
def talk(request, mode):
    """강아지와 대화 (레벨에 따라 제공 정보 차별화)"""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        return redirect('buddy:index')
    
    response = ""
    title = ""

    if mode == 'news':
        # Lv.1 이상 공통: 기본 뉴스
        response = get_pet_news()
        title = "📰 오늘의 금융 뉴스"
        
        # [추가] 장난감 획득 로직 (하루 최대 2개)
        pet.check_daily_reset()
        if pet.toys_earned_today < 2:
            pet.toys_count += 1
            pet.toys_earned_today += 1
            pet.save()
            messages.info(request, "📰 뉴스를 읽고 장난감을 하나 얻었다 멍! (오늘 획득: {}/2)".format(pet.toys_earned_today))

    elif mode == 'stock':
        # 레벨별 혜택 로직
        if pet.level >= 3:
            # Lv.3 이상: 상세 종목 추천 및 분석
            response = get_pet_recommendation(request.user.interest_stocks, detailed=True)
            title = "🔥 전문가급 상세 종목 추천"
        elif pet.level >= 2:
            # Lv.2: 기본 추천
            response = get_pet_recommendation(request.user.interest_stocks, detailed=False)
            title = "💡 멍설턴트의 일반 추천"
        else:
            # Lv.1: 권한 부족
            messages.info(request, "레벨 2가 되면 종목 추천을 받을 수 있다 멍! 먹이를 주거나 같이 놀아달라 멍!")
            return redirect('buddy:index')
    
    context = {
        'pet': pet,
        'response': response,
        'title': title,
        'level': pet.level
    }
    return render(request, 'buddy/talk.html', context)

@login_required
def interact(request, action):
    """강아지와 상호작용 (먹이주기, 놀아주기)"""
    pet = get_object_or_404(Pet, user=request.user)
    old_level = pet.level
    
    if action == 'feed':
        if request.user.points < 20:
            messages.error(request, "먹이를 살 포인트(20P)가 부족하다 멍!")
        else:
            request.user.points -= 20
            request.user.save()
            pet.gain_exp(30, affection_amount=10)
            messages.success(request, f"냠냠! {pet.name}이(가) 정말 맛있게 먹었다 멍! (경험치+30, 애정도+10)")
            
    elif action == 'play':
        # [수정] 놀아주기 시 장난감 소모
        if pet.toys_count > 0:
            pet.toys_count -= 1
            pet.gain_exp(10, affection_amount=20)
            pet.save()
            messages.success(request, f"헤헤! 장난감을 가지고 {pet.name}과(와) 즐겁게 놀았다 멍! (남은 장난감: {pet.toys_count}개)")
        else:
            messages.warning(request, "장난감이 없다 멍! 금융 뉴스를 읽어서 장난감을 찾아달라 멍! (하루 최대 2개)")
    
    # 레벨업 메시지 추가
    if pet.level > old_level:
        messages.success(request, f"🎉 와아! {pet.name}의 레벨이 {pet.level}(으)로 올랐다 멍! 축하해줘 멍!")
        
    return redirect('buddy:index')

@login_required
def shop(request):
    """강아지 옷 상점"""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        messages.error(request, "강아지를 먼저 입양해야 한다 멍!")
        return redirect('buddy:index')
    
    # 보유 중인 아이템인지 확인하는 로직 포함
    items_with_status = []
    for item_id, info in CLOTHES_ITEMS.items():
        items_with_status.append({
            'id': item_id,
            'name': info['name'],
            'icon': info['icon'],
            'price': info['price'],
            'owned': item_id in _pet_items(pet)
        })

    backgrounds_with_status = []
    for background_id, info in BACKGROUND_ITEMS.items():
        backgrounds_with_status.append({
            'id': background_id,
            'name': info['name'],
            'image': info['image'],
            'price': info['price'],
            'owned': _owns_background(pet, background_id),
            'equipped': pet.equipped_background == background_id,
        })
    
    context = {
        'pet': pet,
        'items': items_with_status,
        'backgrounds': backgrounds_with_status,
        'points': request.user.points
    }
    return render(request, 'buddy/shop.html', context)

@login_required
def buy_item(request, item_id):
    """아이템 구매"""
    pet = get_object_or_404(Pet, user=request.user)
    item_info = CLOTHES_ITEMS.get(item_id)
    
    if not item_info:
        messages.error(request, "존재하지 않는 아이템이다 멍!")
        return redirect('buddy:shop')
    
    pet_items = _pet_items(pet)
    if item_id in pet_items:
        messages.warning(request, "이미 가지고 있는 아이템이다 멍!")
        return redirect('buddy:shop')
    
    if request.user.points < item_info['price']:
        messages.error(request, "포인트가 부족하다 멍!")
        return redirect('buddy:shop')
    
    # 구매 처리
    request.user.points -= item_info['price']
    request.user.save()
    
    pet_items.append(item_id)
    pet.items = pet_items
    pet.equipped_item = item_id
    pet.save()
    
    messages.success(request, f"{item_info['name']}을(를) 샀다 멍! 바로 입었다 멍!")
    return redirect('buddy:shop')

@login_required
def equip_item(request, item_id):
    """아이템 장착/해제 (토글)"""
    pet = get_object_or_404(Pet, user=request.user)
    
    if item_id not in _pet_items(pet):
        messages.error(request, "가지고 있지 않은 아이템이다 멍!")
        return redirect('buddy:shop')
    
    # 토글 로직
    if pet.equipped_item == item_id:
        pet.equipped_item = None
        messages.success(request, f"{CLOTHES_ITEMS[item_id]['name']}을(를) 해제했다 멍!")
    else:
        pet.equipped_item = item_id
        messages.success(request, f"{CLOTHES_ITEMS[item_id]['name']}을(를) 장착했다 멍!")
    
    pet.save()
    return redirect('buddy:shop')


@login_required
def buy_background(request, background_id):
    pet = get_object_or_404(Pet, user=request.user)
    background_info = BACKGROUND_ITEMS.get(background_id)

    if not background_info:
        messages.error(request, "존재하지 않는 배경입니다.")
        return redirect('buddy:shop')

    if _owns_background(pet, background_id):
        messages.warning(request, "이미 보유한 배경입니다.")
        return redirect('buddy:shop')

    if request.user.points < background_info['price']:
        messages.error(request, "포인트가 부족합니다.")
        return redirect('buddy:shop')

    pet_items = _pet_items(pet)
    request.user.points -= background_info['price']
    request.user.save()

    pet_items.append(background_id)
    pet.items = pet_items
    pet.equipped_background = background_id
    pet.save()

    messages.success(request, f"{background_info['name']} 배경을 구매하고 적용했습니다.")
    return redirect('buddy:shop')


@login_required
def equip_background(request, background_id):
    pet = get_object_or_404(Pet, user=request.user)
    background_info = BACKGROUND_ITEMS.get(background_id)

    if not background_info:
        messages.error(request, "존재하지 않는 배경입니다.")
        return redirect('buddy:shop')

    if not _owns_background(pet, background_id):
        messages.error(request, "구매한 배경만 적용할 수 있습니다.")
        return redirect('buddy:shop')

    pet.equipped_background = background_id
    pet.save()

    messages.success(request, f"{background_info['name']} 배경을 적용했습니다.")
    return redirect('buddy:shop')


# --- API Views for Vue.js Frontend ---

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_pet_status(request):
    """반려견 상태 조회 API"""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        return Response({"has_pet": False})
    
    serializer = PetSerializer(pet)
    data = serializer.data
    data['has_pet'] = True
    data['max_exp'] = pet.level * 100
    data['equipped_icon'] = CLOTHES_ITEMS[pet.equipped_item]['icon'] if pet.equipped_item in CLOTHES_ITEMS else None
    data['equipped_background_image'] = _background_image_url(pet.equipped_background)
    
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_adopt(request):
    """반려견 입양 API"""
    if hasattr(request.user, 'pet'):
        return Response({"error": "Already has a pet"}, status=status.HTTP_400_BAD_REQUEST)
    
    if request.user.points < 100:
        return Response({"error": "Insufficient points (100P required)"}, status=status.HTTP_400_BAD_REQUEST)
    
    pet_name = request.data.get('pet_name', '퍼플독').strip()
    if not pet_name:
        return Response({"error": "Pet name is required"}, status=status.HTTP_400_BAD_REQUEST)

    # 포인트 차감 및 반려견 생성
    request.user.points -= 100
    request.user.has_pet = True
    request.user.pet_name = pet_name
    request.user.save()
    
    pet = Pet.objects.create(user=request.user, name=pet_name)
    serializer = PetSerializer(pet)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_pet_talk(request, mode):
    """강아지와 대화 API"""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        return Response({"error": "No pet found"}, status=status.HTTP_404_NOT_FOUND)
    
    response = ""
    title = ""

    if mode == 'news':
        response = get_pet_news()
        title = "📰 오늘의 금융 뉴스"
        pet.check_daily_reset()
        if pet.toys_earned_today < 2:
            pet.toys_count += 1
            pet.toys_earned_today += 1
            pet.save()

    elif mode == 'stock':
        if pet.level >= 3:
            response = get_pet_recommendation(request.user.interest_stocks, detailed=True)
            title = "🔥 전문가급 상세 종목 추천"
        elif pet.level >= 2:
            response = get_pet_recommendation(request.user.interest_stocks, detailed=False)
            title = "💡 멍설턴트의 일반 추천"
        else:
            return Response({"error": "Level 2 required for stock recommendations"}, status=status.HTTP_403_FORBIDDEN)
    
    return Response({
        "title": title,
        "response": response,
        "toys_count": pet.toys_count,
        "toys_earned_today": pet.toys_earned_today
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_finance_news(request):
    """Yahoo Finance 기반 금융 뉴스 TOP 10 API"""
    articles = get_finance_news_top10()
    return Response({
        "updated_at": articles[0]["published_at"] if articles else None,
        "items": articles,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_interact(request, action):
    """강아지 상호작용 API"""
    pet = get_object_or_404(Pet, user=request.user)
    
    if action == 'feed':
        # 먹이는 신문 읽기/유튜브 시청으로 모은 보유 먹이를 1개 소모한다 (장난감 ↔ 놀아주기와 대칭)
        if pet.food_count <= 0:
            return Response({"error": "No food available"}, status=status.HTTP_400_BAD_REQUEST)
        pet.food_count -= 1
        pet.gain_exp(30, affection_amount=10)
        message = f"냠냠! {pet.name}이(가) 정말 맛있게 먹었다 멍! (남은 먹이: {pet.food_count}개)"

    elif action == 'play':
        if pet.toys_count <= 0:
            return Response({"error": "No toys available"}, status=status.HTTP_400_BAD_REQUEST)
        pet.toys_count -= 1
        pet.gain_exp(10, affection_amount=20)
        pet.save()
        message = f"헤헤! 장난감을 가지고 {pet.name}과(와) 즐겁게 놀았다 멍!"
    else:
        return Response({"error": "Invalid action"}, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = PetSerializer(pet)
    pet_data = serializer.data
    pet_data['equipped_background_image'] = _background_image_url(pet.equipped_background)
    return Response({
        "message": message,
        "pet": pet_data,
        "equipped_background_image": _background_image_url(pet.equipped_background),
        "user_points": request.user.points
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_reward(request):
    """학습 활동(신문 읽기·유튜브 시청) 보상으로 먹이·장난감을 지급한다.
    body: { "activity": "news" | "youtube" }. 펫이 없으면 조용히 무시한다(에러 아님)."""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        return Response({"has_pet": False, "granted_food": 0, "granted_toys": 0})

    activity = request.data.get('activity', '')
    granted_food, granted_toys = _grant_activity_rewards(pet)
    return Response({
        "has_pet": True,
        "activity": activity,
        "granted_food": granted_food,
        "granted_toys": granted_toys,
        "food_count": pet.food_count,
        "toys_count": pet.toys_count,
        "food_earned_today": pet.food_earned_today,
        "toys_earned_today": pet.toys_earned_today,
        "daily_food_cap": DAILY_FOOD_CAP,
        "daily_toy_cap": DAILY_TOY_CAP,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_pet_shop(request):
    """강아지 옷 상점 API"""
    pet = getattr(request.user, 'pet', None)
    if not pet:
        return Response({"error": "No pet found"}, status=status.HTTP_404_NOT_FOUND)
    
    items = []
    for item_id, info in CLOTHES_ITEMS.items():
        items.append({
            'id': item_id,
            'name': info['name'],
            'icon': info['icon'],
            'price': info['price'],
            'owned': item_id in _pet_items(pet),
            'equipped': pet.equipped_item == item_id
        })

    backgrounds = []
    for background_id, info in BACKGROUND_ITEMS.items():
        backgrounds.append({
            'id': background_id,
            'name': info['name'],
            'image': info['image'],
            'price': info['price'],
            'owned': _owns_background(pet, background_id),
            'equipped': pet.equipped_background == background_id,
        })
    
    return Response({
        "items": items,
        "backgrounds": backgrounds,
        "user_points": request.user.points
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_buy(request, item_id):
    """아이템 구매 API"""
    pet = get_object_or_404(Pet, user=request.user)
    item_info = CLOTHES_ITEMS.get(item_id)
    
    if not item_info:
        return Response({"error": "Item not found"}, status=status.HTTP_404_NOT_FOUND)
    
    pet_items = _pet_items(pet)
    if item_id in pet_items:
        return Response({"error": "Already owned"}, status=status.HTTP_400_BAD_REQUEST)
    
    if request.user.points < item_info['price']:
        return Response({"error": "Insufficient points"}, status=status.HTTP_400_BAD_REQUEST)
    
    request.user.points -= item_info['price']
    request.user.save()
    
    pet_items.append(item_id)
    pet.items = pet_items
    pet.equipped_item = item_id
    pet.save()
    
    return Response({
        "message": f"Purchased and equipped {item_info['name']}",
        "user_points": request.user.points,
        "equipped_item": pet.equipped_item,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_equip(request, item_id):
    """아이템 장착/해제 API"""
    pet = get_object_or_404(Pet, user=request.user)
    
    if item_id not in _pet_items(pet):
        return Response({"error": "Item not owned"}, status=status.HTTP_400_BAD_REQUEST)
    
    if pet.equipped_item == item_id:
        pet.equipped_item = None
        message = "Item unequipped"
    else:
        pet.equipped_item = item_id
        message = "Item equipped"
    
    pet.save()
    return Response({"message": message, "equipped_item": pet.equipped_item})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_buy_background(request, background_id):
    """배경 구매 API"""
    pet = get_object_or_404(Pet, user=request.user)
    background_info = BACKGROUND_ITEMS.get(background_id)

    if not background_info:
        return Response({"error": "Background not found"}, status=status.HTTP_404_NOT_FOUND)

    if _owns_background(pet, background_id):
        return Response({"error": "Already owned"}, status=status.HTTP_400_BAD_REQUEST)

    if request.user.points < background_info['price']:
        return Response({"error": "Insufficient points"}, status=status.HTTP_400_BAD_REQUEST)

    pet_items = _pet_items(pet)
    request.user.points -= background_info['price']
    request.user.save()

    pet_items.append(background_id)
    pet.items = pet_items
    pet.equipped_background = background_id
    pet.save()

    return Response({
        "message": f"Purchased and equipped {background_info['name']}",
        "user_points": request.user.points,
        "equipped_background": pet.equipped_background,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_equip_background(request, background_id):
    """배경 적용 API"""
    pet = get_object_or_404(Pet, user=request.user)
    background_info = BACKGROUND_ITEMS.get(background_id)

    if not background_info:
        return Response({"error": "Background not found"}, status=status.HTTP_404_NOT_FOUND)

    if not _owns_background(pet, background_id):
        return Response({"error": "Background not owned"}, status=status.HTTP_400_BAD_REQUEST)

    pet.equipped_background = background_id
    pet.save()

    return Response({
        "message": f"Equipped {background_info['name']}",
        "equipped_background": pet.equipped_background,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_pet_command(request):
    """사용자의 자연어 명령을 처리하는 AI 에이전트 API"""
    command_text = request.data.get('command', '').strip()
    if not command_text:
        return Response({"error": "Command text is required"}, status=status.HTTP_400_BAD_REQUEST)
    
    result = process_command(command_text)
    return Response(result)
