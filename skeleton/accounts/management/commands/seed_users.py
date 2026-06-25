"""
python manage.py seed_users

media/profile/ 폴더의 이미지 파일명(이름.확장자)으로 사용자를 생성하고,
퀴즈/자산/처방전/커뮤니티/버디/지식그래프 등 모든 데이터를 실제처럼 채웁니다.
실행 전 기존 더미 데이터(관리자 제외)를 전부 삭제합니다.
"""

import os
import random
from pathlib import Path
from datetime import timedelta, date

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from quiz.models import QuizQuestion, QuizOption, QuizAttempt
from assets.models import Asset
from community.models import Post, Comment, PostLike, Poll, Vote
from recommend.models import Prescription
from buddy.models import Pet
from graph.models import Concept, UserKnowledge
from finlife.models import DepositOptions, SavingOptions, DepositSubscription, SavingSubscription

User = get_user_model()

# ── 한글 로마자 변환 ────────────────────────────────────────────────
_INIT  = ['g','kk','n','d','tt','r','m','b','pp','s','ss','','j','jj','ch','k','t','p','h']
_VOWEL = ['a','ae','ya','yae','eo','e','yeo','ye','o','wa','wae','oe','yo','u','weo','we','wi','yu','eu','ui','i']
_FINAL = ['','k','k','k','n','n','n','t','l','k','m','p','l','l','p','l','m','p','p','t','t','ng','t','t','k','t','p','t']

def _romanize(text: str) -> str:
    import unicodedata
    text = unicodedata.normalize('NFC', text)   # macOS NFD → 완성형 한글
    out = []
    for ch in text:
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            s = code - 0xAC00
            out.append(_INIT[s // (21*28)] + _VOWEL[(s % (21*28)) // 28] + _FINAL[s % 28])
        elif ch.isalpha():
            out.append(ch.lower())
    return ''.join(out)

def _email(korean_name: str) -> str:
    given = korean_name[1:]          # 성(첫 글자) 제거
    return f"{_romanize(given)}@gmail.com"

# ── 사용자 프로필 (레벨별 특성, 최대 30레벨) ─────────────────────────
# LEVEL_POINT_THRESHOLDS:
#  [0,50,120,220,350,520,720,950,1200,1500,1830,2200,2600,3030,3500,
#   4000,4550,5150,5800,6500,7250,8050,8900,9800,10750,11750,12800,13900,15100,16400]
# (level, points, knowledge_score, investment_exp, preferred_assets, diag_level, diag_score, tokens, free_rx)
_PROFILES = [
    ( 1,    20, 0.04, '초보',   '예금,적금',                        'beginner',     28,  0, 5),
    ( 2,    80, 0.08, '초보',   '예금,적금',                        'beginner',     35,  0, 5),
    ( 3,   160, 0.12, '초보',   '예금,적금,펀드',                   'beginner',     41,  0, 5),
    ( 4,   270, 0.17, '초보',   '예금,적금,펀드',                   'beginner',     47,  0, 5),
    ( 5,   420, 0.22, '초보',   '주식,ETF',                        'elementary',   53,  1, 4),
    ( 6,   600, 0.27, '초보',   '주식,ETF',                        'elementary',   58,  1, 4),
    ( 7,   820, 0.32, '초보',   '주식,ETF',                        'elementary',   63,  2, 4),
    ( 8,  1060, 0.37, '초보',   '주식,ETF,암호화폐',               'elementary',   67,  2, 4),
    ( 9,  1320, 0.42, '중급',   '주식,ETF,암호화폐',               'intermediate', 71,  3, 3),
    (10,  1640, 0.47, '중급',   '주식,ETF,암호화폐',               'intermediate', 74,  4, 3),
    (11,  2000, 0.51, '중급',   '주식,ETF,부동산',                 'intermediate', 77,  5, 3),
    (12,  2380, 0.55, '중급',   '주식,ETF,부동산',                 'intermediate', 80,  6, 3),
    (13,  2790, 0.59, '중급',   'ETF,채권,부동산',                 'intermediate', 82,  7, 3),
    (14,  3200, 0.63, '중급',   'ETF,채권,부동산',                 'intermediate', 84,  8, 2),
    (15,  3700, 0.66, '중급',   'ETF,채권,부동산,금',              'intermediate', 85,  9, 2),
    (16,  4200, 0.69, '중급',   '주식,ETF,채권,부동산',            'advanced',     87, 10, 2),
    (17,  4800, 0.72, '고급',   '주식,ETF,채권,부동산',            'advanced',     88, 12, 2),
    (18,  5400, 0.75, '고급',   '주식,ETF,채권,부동산,금',         'advanced',     89, 13, 2),
    (19,  6100, 0.77, '고급',   '주식,ETF,채권,부동산,금',         'advanced',     90, 15, 1),
    (20,  6800, 0.80, '고급',   '주식,ETF,채권,부동산,금',         'advanced',     91, 17, 1),
    (21,  7600, 0.82, '고급',   '주식,ETF,채권,부동산,금,암호화폐','advanced',     92, 18, 1),
    (22,  8400, 0.84, '고급',   '주식,ETF,채권,부동산,금,암호화폐','advanced',     93, 20, 1),
    (23,  9300, 0.86, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       94, 22, 1),
    (24, 10200, 0.88, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       95, 23, 0),
    (25, 11200, 0.90, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       96, 24, 0),
    (26, 12200, 0.91, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       96, 25, 0),
    (27, 13300, 0.92, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       97, 26, 0),
    (28, 14400, 0.93, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       97, 27, 0),
    (29, 15500, 0.95, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       98, 28, 0),
    (30, 17000, 0.97, '전문가', '주식,ETF,채권,부동산,금,암호화폐','expert',       99, 30, 0),
]

# ── 버디 펫 종류 ─────────────────────────────────────────────────────
_PET_TYPES  = ['리트리버', '비글', '포메라니안', '말티즈', '시바이누', '허스키', '푸들', '코기']
_PET_NAMES  = ['콩이', '두부', '순대', '감자', '호떡', '만두', '떡볶이', '닭강정', '솜사탕', '단팥']
_BG_ITEMS   = ['background_01', 'background_02', 'background_03']
_EQUIP_ITEMS= ['hat_01', 'glasses_01', 'scarf_01', None, None]

# ── 커뮤니티 게시글 풀 ───────────────────────────────────────────────
_POSTS = [
    # (asset_id, title, content, post_type)
    ('securities', '삼성전자 지금 분할매수 시작해도 될까요?',
     '반도체 업황이 바닥을 찍고 슬슬 회복되는 것 같아서 삼성전자를 조금씩 담아볼까 생각 중입니다. 평단이 너무 높아서 물타기는 아니고 신규 매수인데요, HBM 경쟁에서 뒤처지고 있다는 뉴스가 계속 나와서 불안하기도 하고... 다들 어떻게 보시나요? 목표가는 9만원대로 잡고 있어요.',
     'discussion'),
    ('securities', 'TIGER 미국S&P500 적립식 2년 후기',
     '2년 전부터 매달 30만 원씩 TIGER 미국S&P500을 적립식으로 사고 있는데요. 총 수익률이 41%가 나왔어요. 환율 영향도 있긴 하지만 그냥 꾸준히 사는 게 답인 것 같더라고요. 중간에 떨어질 때 무서워서 팔고 싶었는데 꾹 참았더니 결과적으로 잘됐어요. 여러분도 흔들리지 마세요!',
     'discussion'),
    ('securities', 'QQQ vs TIGER 나스닥100 어떤 게 더 나을까요?',
     '미국 나스닥에 투자하려는데 직접 미국 ETF(QQQ)를 살지 아니면 국내 상장된 TIGER 나스닥100을 살지 고민 중입니다. 세금이나 환전 수수료 면에서 차이가 있는 것 같던데 국내 ETF가 편하긴 한데 괴리율 이슈가 있다고도 하고... 경험자분들 의견 부탁드려요.',
     'discussion'),
    ('deposit-saving', 'KB스타뱅킹 정기예금 4.2% 특판 경험 공유',
     '지난달에 KB국민은행 앱에서 특판 예금 4.2% 1년짜리가 떴길래 바로 3천만원 넣었어요. 요즘 시중 금리가 많이 떨어져서 4%대면 꽤 괜찮은 편이더라고요. 특판은 순식간에 마감되니까 알람 설정해두고 기다리는 게 좋을 것 같아요. 혹시 요즘 괜찮은 특판 정보 아시는 분 공유 부탁드립니다!',
     'discussion'),
    ('deposit-saving', '청년희망적금 만기 후 다음 단계 고민',
     '청년희망적금이 드디어 만기가 됐어요. 2년 동안 매달 50만원씩 넣었더니 이자 포함 1500만원 정도 받았네요. 이 돈을 어디에 굴려야 할지 고민인데요. 일단 CMA에 파킹 해두고 ETF 분할 매수할까 싶기도 하고, 주택청약에 넣을까 싶기도 하고... 비슷한 상황이신 분들 어떻게 하셨어요?',
     'discussion'),
    ('real-estate', '생애최초 주택 구입 후기 - 드디어 내 집 마련!',
     '2년 동안 모은 돈 + 대출로 드디어 수도권 구축 아파트 한 채 샀어요. 생애최초라서 취득세 감면 혜택 받았고 특례보금자리론으로 연 3.7%에 대출도 됐어요. 청약은 포기하고 기존 아파트로 방향 틀길 잘한 것 같아요. 집 사고 나니 월세 걱정 없어서 너무 홀가분합니다. 관심 있으신 분들 생애최초 혜택 꼭 챙기세요!',
     'discussion'),
    ('real-estate', '오피스텔 vs 소형 아파트 투자, 어느 쪽이 나을까요?',
     '월 100만원 이하 임대수익을 목표로 투자를 고민 중인데요. 부동산 유튜브 보면 오피스텔은 공실 위험이 크고 아파트는 진입장벽이 높다고 하더라고요. 수도권 소형 오피스텔이랑 지방 소형 아파트 중에서 고민인데 각각 장단점이 뭔지 경험자분들 의견 듣고 싶어요.',
     'discussion'),
    ('bonds', '채권 ETF로 금리 인하 수혜 노리기',
     '미국이 금리를 내리기 시작하면서 채권 ETF가 슬슬 오르고 있네요. TIGER 미국채10년선물이나 ACE 미국30년국채 같은 장기채 ETF 비중을 늘렸는데 생각보다 수익이 잘 나오고 있어요. 다만 환율이 낮아지면 환차손이 생길 수 있어서 환헤지 상품이랑 일반 상품 비율을 6:4로 가져가고 있어요.',
     'discussion'),
    ('bonds', '채권 처음 접근하는 분들께 - 기초 개념 정리',
     '채권 투자 시작하려는데 뭐가 뭔지 모르겠다는 분들이 많을 것 같아서 제가 공부하면서 정리한 내용 공유할게요. 채권 가격과 금리는 반대로 움직입니다. 금리가 오르면 채권 가격 하락, 금리가 내리면 채권 가격 상승. 만기가 길수록 금리 변동에 더 민감해요. 이 두 가지만 알아도 채권 투자 절반은 이해한 겁니다.',
     'discussion'),
    ('insurance', '실손보험 리모델링 하신 분들 계신가요?',
     '10년 전에 가입한 1세대 실손보험을 유지할지 4세대로 전환할지 고민 중이에요. 1세대는 보장이 넓지만 보험료가 매년 오르고 있고, 4세대는 자기부담금이 있지만 보험료가 낮다더라고요. 30대 초반인데 아직 건강한 편이라 갱신 때마다 올라가는 보험료가 부담스러워요. 리모델링 경험자분들 어떻게 결정하셨나요?',
     'discussion'),
    ('insurance', '연금저축펀드 vs IRP 세액공제 전략',
     '연말정산 때 세액공제 받으려고 연금저축이랑 IRP를 둘 다 쓰고 있는데요. 연금저축펀드 400 + IRP 300 해서 총 700만원 한도를 채우고 있어요. 연금저축은 ETF로 운용하고 IRP는 안전자산 비중을 유지해야 해서 채권ETF 넣어뒀어요. 연봉이 오르면서 세액공제율이 13.2%로 줄었는데 그래도 절세 효과가 확실히 좋더라고요.',
     'journal'),
    ('finance-general', '25살에 1000만원 모았는데 어디 투자해야 할까요',
     '취업 첫해에 열심히 모아서 1000만원이 생겼어요. CMA에 넣어뒀는데 이대로 두기가 아까운 것 같아서요. 아직 투자 경험이 없어서 겁이 나기도 하는데, 주변에서는 인덱스 ETF가 무조건 정답이라고 하고, 어떤 분은 일단 비상금 먼저 확보하라고 하고... 저처럼 사회 초년생인 분들 처음에 어떻게 시작하셨나요?',
     'discussion'),
    ('finance-general', '금융 초보가 1년 동안 배운 것들',
     '1년 전에 재테크 시작할 때 아무것도 몰랐는데 이제 좀 정리가 됐어요. 1) 비상금 3~6개월치 CMA에 먼저 쌓기 2) 소득의 30%는 무조건 저축 자동이체 설정 3) ETF 적립식으로 매달 꾸준히 4) 유튜브 재테크 채널 3개 이상은 보지 말기 (혼란만 가중됨). 이 네 가지만 지켜도 돈이 쌓이더라고요. 초보분들 화이팅!',
     'journal'),
    ('finance-general', '재테크 시작 전에 꼭 알아야 할 세금 종류',
     '투자하면서 세금 때문에 헷갈리는 분들 많죠? 간단히 정리해 드릴게요. 국내 주식: 매매차익 비과세(대주주 제외), 배당소득세 15.4% / 미국 주식: 매매차익 양도세 22%(250만원 공제), 배당 원천징수 15% / ETF: 과세 기준이 상품마다 달라서 꼭 확인 필요. 연금저축/IRP는 세액공제 + 과세이연 혜택이라 안 하면 손해예요.',
     'discussion'),
    ('securities', '포트폴리오 리밸런싱 얼마나 자주 하세요?',
     '국내주식 30%, 미국ETF 50%, 채권ETF 10%, 현금 10% 비율로 가져가고 있는데요. 미국 주식이 많이 오르면서 비율이 깨졌어요. 분기마다 리밸런싱 하는 게 맞는지, 아니면 비율이 5~10% 이상 벗어날 때만 하는 게 나은지 궁금합니다. 세금 문제도 있어서 매도 없이 매수로만 리밸런싱 하려고 하는데 이게 효율적인 방법인지도요.',
     'discussion'),
]

# ── 댓글 풀 ──────────────────────────────────────────────────────────
_COMMENTS = [
    '저도 같은 고민 중이에요. 좋은 글 감사합니다!',
    '좋은 정보 공유 감사해요. 저도 비슷한 방식으로 운용하고 있어요.',
    '이 방법 진짜 좋네요. 따라 해봐야겠어요.',
    '저는 좀 다른 방향으로 접근하고 있는데 일단 지켜보고 있어요.',
    '경험 공유 감사합니다. 저도 비슷한 상황인데 도움이 됐어요.',
    '세금 부분은 저도 항상 헷갈리는 부분이에요. 설명 감사합니다.',
    '좀 더 자세한 내용이 궁금한데 DM 드려도 될까요?',
    '저도 작년에 비슷한 경험 했어요. 결국 꾸준함이 답인 것 같더라고요.',
    '리밸런싱은 저도 분기마다 하고 있어요. 매수로만 하는 게 세금 면에서 유리하죠.',
    '좋은 글이에요. 초보인 저한테 많이 도움됐어요!',
    '채권 ETF는 환헤지 여부가 중요한데 잘 정리해주셨네요.',
    '청년희망적금 저도 만기됐는데 CMA 파킹 후 ETF 분할매수 선택했어요.',
    '오피스텔은 관리비 이슈가 있어서 저는 패스했어요. 소형 아파트 추천해요.',
    '삼성전자는 아직 좀 더 기다리는 게 맞을 것 같아요. 저도 관망 중이에요.',
    '1세대 실손 유지하세요. 나중에 건강 문제 생기면 그게 훨씬 이득이에요.',
    '적립식 ETF 진짜 답입니다. 2년 넘게 하고 있는데 큰 수익 나고 있어요.',
    '세액공제 한도 꽉 채우는 거 필수죠. 안 하는 사람이 손해예요.',
    '와 생애최초 축하드려요! 취득세 감면 얼마나 받으셨어요?',
    '저는 QQQ 직접 매수하는데 괴리율 별로 신경 안 써도 되더라고요.',
    '사회 초년생 때 비상금 먼저 쌓은 게 정말 잘한 것 같아요. 조언 감사해요.',
    '연금저축펀드는 S&P500 ETF 하나로 운용하는 게 제일 편하더라고요.',
    'KB 특판 알림 어디서 받으세요? 저도 놓쳐서 아쉬웠어요.',
    '금리 인하기에 장기채 비중 늘리는 거 맞는 전략 같아요. 저도 비슷하게 가고 있어요.',
    '1000만원이면 일단 인덱스 ETF 적립식으로 시작하는 게 가장 무난할 것 같아요.',
    '포트폴리오 비율 비슷하네요. 저는 현금 비중을 좀 더 줄이고 채권 늘렸어요.',
]

# ── 처방전 내용 샘플 ─────────────────────────────────────────────────
_PRESCRIPTIONS = [
    {
        "recommendation": {
            "diagnosis": "현재 포트폴리오는 예금·적금 비중이 높아 안정적이지만 인플레이션 헷지가 부족합니다. 장기적 자산 성장을 위해 주식·ETF 비중을 점진적으로 확대하는 것이 좋습니다.",
            "prescription_items": [
                {"name": "TIGER 미국S&P500", "type": "ETF", "weight_pct": 30, "reason": "장기 인덱스 투자의 핵심. 분산 효과와 안정적 성장 기대"},
                {"name": "KB스타뱅킹 정기예금", "type": "예금", "weight_pct": 40, "reason": "유동성 확보 및 안전자산 비중 유지"},
                {"name": "삼성전자", "type": "주식", "weight_pct": 20, "reason": "국내 대형주로 포트폴리오 다각화"},
                {"name": "CMA", "type": "현금성", "weight_pct": 10, "reason": "비상금 및 기회 자금"}
            ],
            "precautions": ["단기 급등락에 반응하지 말 것", "월 1회 이상 매매 자제"],
            "follow_up": "3개월 후 포트폴리오 비율 재점검 권장"
        },
        "market_report": {
            "report_summary": "미국 기준금리 동결 기조 속 국내 증시는 박스권 흐름. 반도체 업황 회복 기대감이 긍정적으로 작용하나 글로벌 공급망 불안이 변수. 채권시장은 금리 인하 기대로 장기채 강세.",
            "risks": [
                {"factor": "미중 무역갈등", "impact": "중간", "description": "반도체 수출 규제 확대 가능성"},
                {"factor": "원/달러 환율 변동", "impact": "중간", "description": "1350원 이상 유지 시 수출주 수혜"},
                {"factor": "가계부채 증가", "impact": "낮음", "description": "내수 소비 둔화 우려"}
            ]
        }
    },
    {
        "recommendation": {
            "diagnosis": "주식·ETF 비중이 높아 공격적 포트폴리오를 운용 중입니다. 변동성 헷지를 위해 채권·금 비중을 소폭 늘리고, 세제혜택 계좌(IRP/연금저축)를 최대한 활용할 것을 권장합니다.",
            "prescription_items": [
                {"name": "TIGER 미국나스닥100", "type": "ETF", "weight_pct": 35, "reason": "빅테크 중심 성장 포트폴리오의 핵심"},
                {"name": "ACE 미국30년국채", "type": "채권ETF", "weight_pct": 15, "reason": "금리 인하 수혜 및 주식 헷지"},
                {"name": "KODEX 금선물", "type": "원자재ETF", "weight_pct": 10, "reason": "인플레이션·지정학 리스크 헷지"},
                {"name": "삼성전자/SK하이닉스", "type": "주식", "weight_pct": 30, "reason": "반도체 업황 회복 모멘텀"},
                {"name": "IRP 안전자산", "type": "채권", "weight_pct": 10, "reason": "세액공제 활용 및 안전자산 의무비율"}
            ],
            "precautions": ["환노출 ETF는 환율 변동 모니터링 필수", "IRP 안전자산 30% 의무 비율 확인"],
            "follow_up": "연말 세액공제 한도 700만원 채우기 권장"
        },
        "market_report": {
            "report_summary": "글로벌 AI 인프라 투자 확대로 반도체·데이터센터 관련주 강세 지속. 미 연준의 금리 인하 신호로 장기채 매력 증가. 유가 안정화로 에너지 섹터 숨 고르기.",
            "risks": [
                {"factor": "AI 버블 우려", "impact": "높음", "description": "나스닥 밸류에이션 부담 확대"},
                {"factor": "엔화 약세 지속", "impact": "중간", "description": "일본계 투자자금 이동 가능성"},
                {"factor": "중동 지정학 리스크", "impact": "중간", "description": "유가 변동성 확대 가능성"}
            ]
        }
    },
    {
        "recommendation": {
            "diagnosis": "부동산 비중이 전체 자산의 절반 이상을 차지해 유동성이 낮습니다. 금융자산 비중을 높이고, 특히 연금자산을 통한 노후 준비를 강화할 것을 권장합니다.",
            "prescription_items": [
                {"name": "연금저축펀드 (S&P500)", "type": "연금", "weight_pct": 20, "reason": "세액공제 400만원 한도 활용 + 장기 복리"},
                {"name": "IRP", "type": "연금", "weight_pct": 15, "reason": "추가 세액공제 300만원 한도 활용"},
                {"name": "TIGER 미국S&P500", "type": "ETF", "weight_pct": 25, "reason": "글로벌 분산 투자의 기본"},
                {"name": "KB 정기예금", "type": "예금", "weight_pct": 25, "reason": "유동성 확보 및 단기 자금 운용"},
                {"name": "부동산(현 보유)", "type": "부동산", "weight_pct": 15, "reason": "실거주 유지, 추가 투자는 자제"}
            ],
            "precautions": ["부동산 추가 취득 자제", "금융자산 비중 50% 이상 목표"],
            "follow_up": "6개월 후 금융자산 비중 재점검"
        },
        "market_report": {
            "report_summary": "국내 부동산 시장은 고금리 영향으로 거래량 감소 추세. 수도권과 지방 양극화 심화. 금융시장은 AI 관련주와 전통 가치주 간 로테이션 활발.",
            "risks": [
                {"factor": "기준금리 장기 고착", "impact": "높음", "description": "부동산 가격 추가 조정 가능성"},
                {"factor": "전세 사기 후폭풍", "impact": "중간", "description": "임대차 시장 구조 변화"},
                {"factor": "DSR 규제 강화", "impact": "중간", "description": "대출 한도 축소로 매수 심리 위축"}
            ]
        }
    },
]

# ── 자산 샘플 풀 ─────────────────────────────────────────────────────
_ASSET_POOLS = {
    'beginner': [
        {'category': 'HOLD_INVEST', 'asset_type': 'DEPOSIT',  'institution': 'KB국민은행',   'item_name': 'KB Star 정기예금', 'amount': 5000000},
        {'category': 'HOLD_INVEST', 'asset_type': 'SAVINGS',  'institution': '카카오뱅크',   'item_name': '카카오뱅크 자유적금', 'amount': 1800000},
        {'category': 'HOLD_INVEST', 'asset_type': 'SAVINGS',  'institution': '토스뱅크',     'item_name': '토스 먹여살리기 적금', 'amount': 1200000},
        {'category': 'HOLD_INVEST', 'asset_type': 'FUND',     'institution': '미래에셋증권', 'item_name': '미래에셋 배당프리미엄펀드', 'amount': 2000000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'INSURANCE', 'institution': '삼성생명', 'item_name': '삼성생명 보장성보험', 'amount': 3600000},
    ],
    'intermediate': [
        {'category': 'HOLD_INVEST', 'asset_type': 'STOCK',  'institution': '키움증권',     'item_name': '삼성전자',          'amount': 8500000,  'quantity': '130.000000', 'current_price': '65000.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'ETF',    'institution': '키움증권',     'item_name': 'TIGER 미국S&P500',  'amount': 6200000,  'quantity': '92.000000',  'current_price': '67391.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'ETF',    'institution': '키움증권',     'item_name': 'KODEX 200',         'amount': 3100000,  'quantity': '79.000000',  'current_price': '39240.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'DEPOSIT','institution': '신한은행',     'item_name': '신한 쏠편한 정기예금', 'amount': 10000000},
        {'category': 'HOLD_INVEST', 'asset_type': 'SAVINGS','institution': '카카오뱅크',   'item_name': '카카오뱅크 26주적금', 'amount': 2600000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'PENSION', 'institution': '미래에셋증권', 'item_name': '연금저축펀드 S&P500', 'amount': 4800000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'INSURANCE','institution': '한화생명', 'item_name': '한화생명 실손보험', 'amount': 1200000},
    ],
    'advanced': [
        {'category': 'HOLD_INVEST', 'asset_type': 'STOCK',  'institution': 'NH투자증권',   'item_name': '삼성전자',          'amount': 19500000, 'quantity': '300.000000', 'current_price': '65000.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'STOCK',  'institution': 'NH투자증권',   'item_name': 'SK하이닉스',        'amount': 24000000, 'quantity': '148.000000', 'current_price': '162000.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'ETF',    'institution': 'NH투자증권',   'item_name': 'TIGER 미국나스닥100','amount': 15000000, 'quantity': '182.000000', 'current_price': '82417.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'ETF',    'institution': 'NH투자증권',   'item_name': 'ACE 미국30년국채',  'amount': 8000000,  'quantity': '595.000000', 'current_price': '13445.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'CRYPTO', 'institution': '업비트',       'item_name': '비트코인(BTC)',      'amount': 5000000,  'quantity': '0.05500000', 'current_price': '90909090.00'},
        {'category': 'HOLD_INVEST', 'asset_type': 'FOREIGN_CURRENCY','institution': '하나은행','item_name': '달러예금(USD)', 'amount': 6700000},
        {'category': 'HOLD_INVEST', 'asset_type': 'DEPOSIT','institution': 'KB국민은행',   'item_name': 'KB 회전정기예금',   'amount': 20000000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'PENSION', 'institution': '삼성증권', 'item_name': '연금저축펀드 나스닥100', 'amount': 12000000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'PENSION', 'institution': '미래에셋증권', 'item_name': 'IRP 채권혼합형', 'amount': 9800000},
        {'category': 'INSURANCE_PENSION', 'asset_type': 'INSURANCE','institution': 'DB손해보험','item_name': 'DB 실손의료보험', 'amount': 2400000},
        {'category': 'REAL_ESTATE_ETC', 'asset_type': 'REAL_ESTATE', 'institution': '',    'item_name': '경기도 구축아파트 84㎡', 'amount': 420000000},
    ],
}

def _assign_profiles(n: int) -> list:
    """
    N명에게 레벨을 배분.
    이미지 수가 적어도 반드시 고레벨 사용자가 포함되도록
    4개 그룹(초보/중급/중상급/고급)으로 비율을 보장한다.

    그룹별 레벨 범위:
      초보   Lv. 1~ 7  → 전체의 25%
      중급   Lv. 8~15  → 전체의 35%
      중상급 Lv.16~22  → 전체의 20%
      고급   Lv.23~30  → 전체의 20%
    """
    if n == 0:
        return []

    groups = [
        list(range(1, 8)),    # 초보   (Lv 1-7)
        list(range(8, 16)),   # 중급   (Lv 8-15)
        list(range(16, 23)),  # 중상급 (Lv 16-22)
        list(range(23, 31)),  # 고급   (Lv 23-30)
    ]
    # n이 4 미만이면 고레벨부터 우선 배정
    if n < 4:
        priority = [29, 24, 18, 10, 4, 6, 14, 20]  # 고→저 순
        chosen = [_PROFILES[lv - 1] for lv in priority[:n]]
        random.shuffle(chosen)
        return chosen

    # 각 그룹 인원 계산 (최소 1명씩 보장)
    weights = [0.25, 0.35, 0.20, 0.20]
    counts  = [max(1, round(n * w)) for w in weights]

    # 반올림 오차 보정
    diff = n - sum(counts)
    counts[1] += diff          # 중급 그룹으로 오차 흡수

    levels = []
    for group, cnt in zip(groups, counts):
        # 그룹 내에서 골고루 퍼지도록 (같은 레벨 중복 최소화)
        pool = group * (cnt // len(group) + 1)
        levels += random.sample(pool, cnt)

    random.shuffle(levels)
    return [_PROFILES[lv - 1] for lv in levels]


INTEREST_STOCKS_POOL = [
    '삼성전자,SK하이닉스,TIGER 미국S&P500',
    'TIGER 미국나스닥100,애플,마이크로소프트',
    'KODEX 200,삼성전자,현대차',
    '카카오,네이버,크래프톤',
    'TIGER 차이나전기차SOLACTIVE,비트코인,이더리움',
    '삼성바이오로직스,셀트리온,한미약품',
    'ACE 미국30년국채,KODEX 단기채권,TIGER 단기통안채',
    '현대건설,DL이앤씨,GS건설',
    'LG에너지솔루션,삼성SDI,에코프로비엠',
    '엔비디아,AMD,ASML',
]


class Command(BaseCommand):
    help = 'media/profile/ 이미지 파일로 더미 사용자 및 전체 데이터 생성'

    def handle(self, *args, **options):
        self._clear_data()
        images = self._get_images()
        if not images:
            self.stdout.write(self.style.ERROR(
                'media/profile/ 에 이미지 파일이 없습니다. 파일을 넣고 다시 실행하세요.'
            ))
            return

        self.stdout.write(f'총 {len(images)}명 사용자 데이터 생성 시작...')
        assigned = _assign_profiles(len(images))
        users = [
            self._create_user(name, rel_path, profile)
            for (name, rel_path), profile in zip(images, assigned)
        ]

        self._create_quiz_attempts(users)
        self._create_assets(users)
        self._create_prescriptions(users)
        self._create_community(users)
        self._create_pets(users)
        self._create_knowledge(users)
        self._create_subscriptions(users)

        self.stdout.write(self.style.SUCCESS(
            f'\n완료! {len(users)}명 생성됨 / 비밀번호: busan / 어드민: admin/ddokdak1234!'
        ))

    # ── 기존 더미 데이터 삭제 ─────────────────────────────────────────
    def _clear_data(self):
        self.stdout.write('기존 더미 데이터 삭제 중...')
        deleted, _ = User.objects.filter(is_superuser=False).delete()
        self.stdout.write(f'  삭제된 비관리자 계정: {deleted}건 (관련 데이터 cascade 삭제)')

    # ── media/profile/ 이미지 목록 ────────────────────────────────────
    def _get_images(self):
        import unicodedata
        profile_dir = Path(settings.MEDIA_ROOT) / 'profile'
        exts = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
        results = []
        for f in sorted(profile_dir.iterdir()):
            if f.suffix.lower() in exts and f.is_file():
                # macOS는 파일명을 NFD로 저장 → NFC(완성형)로 변환 필수
                name = unicodedata.normalize('NFC', f.stem)
                rel  = f'profile/{f.name}'
                results.append((name, rel))
        return results

    # ── 사용자 생성 ───────────────────────────────────────────────────
    def _create_user(self, name: str, profile_image_rel: str, profile: tuple):
        (level, points, k_score, inv_exp, pref_assets,
         diag_level, diag_score, tokens, free_rx) = profile

        # 같은 레벨 안에서 약간의 변동
        points   = int(points * random.uniform(0.88, 1.12))
        k_score  = round(min(k_score * random.uniform(0.90, 1.10), 0.99), 4)
        diag_score = max(0, min(diag_score + random.randint(-3, 3), 100))

        user = User.objects.create_user(
            username=name,
            nickname=name,
            email=_email(name),
            password='busan',
            age=25,
            level=level,
            points=points,
            knowledge_score=k_score,
            investment_experience=inv_exp,
            preferred_asset_types=pref_assets,
            interest_stocks=random.choice(INTEREST_STOCKS_POOL),
            diagnostic_level=diag_level,
            diagnostic_score=diag_score,
            has_pet=(level >= 2),
            pet_name=random.choice(_PET_NAMES) if level >= 2 else '',
            tokens=tokens,
            free_prescriptions_remaining=free_rx,
            profile_image=profile_image_rel,
        )
        self.stdout.write(f'  ✓ {name} (레벨 {level}, {inv_exp}) → {_email(name)}')
        return user

    # ── 퀴즈 풀이 내역 ────────────────────────────────────────────────
    def _create_quiz_attempts(self, users):
        self.stdout.write('퀴즈 풀이 내역 생성 중...')
        questions = list(QuizQuestion.objects.prefetch_related('options').all())
        if not questions:
            self.stdout.write('  (퀴즈 데이터 없음 — 건너뜀)')
            return

        for user in users:
            level = user.level
            n_attempts = {
                1:15,  2:25,  3:40,  4:55,  5:70,
                6:90,  7:110, 8:135, 9:160, 10:190,
                11:220,12:255,13:290,14:325,15:360,
                16:395,17:430,18:465,19:500,20:535,
                21:570,22:600,23:600,24:600,25:600,
                26:600,27:600,28:600,29:600,30:600,
            }.get(level, 30)
            n_attempts = int(n_attempts * random.uniform(0.85, 1.15))
            sampled = random.sample(questions, min(n_attempts, len(questions)))

            attempts = []
            base_dt  = timezone.now() - timedelta(days=90)
            # 정답률: 레벨 낮을수록 낮게 (1→35%, 30→91%)
            correct_rate = 0.35 + level * 0.019

            for i, q in enumerate(sampled):
                is_correct  = random.random() < correct_rate
                options     = list(q.options.all())
                if not options:
                    continue
                if is_correct:
                    sel = next((o for o in options if o.is_correct), random.choice(options))
                else:
                    wrongs = [o for o in options if not o.is_correct]
                    sel = random.choice(wrongs) if wrongs else random.choice(options)

                answered_at = base_dt + timedelta(
                    minutes=i * random.randint(15, 180)
                )
                attempts.append(QuizAttempt(
                    user=user,
                    question=q,
                    selected_option=sel,
                    is_correct=is_correct,
                    answered_at=answered_at,
                ))

            QuizAttempt.objects.bulk_create(attempts, ignore_conflicts=True)

        self.stdout.write(f'  ✓ 완료')

    # ── 자산 생성 ─────────────────────────────────────────────────────
    def _create_assets(self, users):
        self.stdout.write('자산 데이터 생성 중...')
        for user in users:
            level = user.level
            if level <= 4:
                pool_key = 'beginner'
            elif level <= 15:
                pool_key = 'intermediate'
            else:
                pool_key = 'advanced'

            pool = _ASSET_POOLS[pool_key]
            # 사용자마다 조금씩 다른 금액
            for item in random.sample(pool, min(len(pool), random.randint(3, len(pool)))):
                amount = int(item['amount'] * random.uniform(0.6, 1.4))
                Asset.objects.get_or_create(
                    user=user,
                    category=item['category'],
                    item_name=item['item_name'],
                    defaults={
                        'asset_type':    item['asset_type'],
                        'institution':   item.get('institution', ''),
                        'amount':        amount,
                        'quantity':      item.get('quantity'),
                        'current_price': item.get('current_price'),
                        'memo':          '',
                    }
                )
        self.stdout.write('  ✓ 완료')

    # ── 처방전 생성 ───────────────────────────────────────────────────
    def _create_prescriptions(self, users):
        self.stdout.write('처방전 생성 중...')
        for user in users:
            n = max(0, min(5, (user.level - 1) // 6))
            for i in range(n):
                data = random.choice(_PRESCRIPTIONS)
                Prescription.objects.create(
                    user=user,
                    tier_at_creation=user.level,
                    cost_type='free' if user.free_prescriptions_remaining > 0 else 'token',
                    recommendation_content=data['recommendation'],
                    market_report_content=data['market_report'],
                    created_at=timezone.now() - timedelta(days=i * random.randint(7, 30)),
                )
        self.stdout.write('  ✓ 완료')

    # ── 커뮤니티 게시글·댓글·좋아요 ─────────────────────────────────
    def _create_community(self, users):
        self.stdout.write('커뮤니티 게시글/댓글 생성 중...')
        created_posts = []
        random.shuffle(users)

        # 게시글 생성 — 레벨 높을수록 더 많이
        for user in users:
            n_posts = max(1, user.level // 2)
            for post_data in random.sample(_POSTS, min(n_posts, len(_POSTS))):
                post = Post.objects.create(
                    author=user,
                    asset_id=post_data[0],
                    title=post_data[1],
                    content=post_data[2],
                    post_type=post_data[3],
                    author_mastery_snapshot=user.knowledge_score,
                    view_count=random.randint(8, 340),
                    created_at=timezone.now() - timedelta(
                        days=random.randint(0, 60),
                        hours=random.randint(0, 23),
                    ),
                )
                created_posts.append(post)

        # 댓글·좋아요 — 서로의 게시글에
        for post in created_posts:
            commenters = random.sample(
                [u for u in users if u != post.author],
                min(random.randint(1, 6), len(users) - 1)
            )
            for commenter in commenters:
                Comment.objects.create(
                    post=post,
                    author=commenter,
                    content=random.choice(_COMMENTS),
                    author_mastery_snapshot=commenter.knowledge_score,
                    created_at=post.created_at + timedelta(
                        hours=random.randint(1, 72)
                    ),
                )

            likers = random.sample(
                [u for u in users if u != post.author],
                min(random.randint(0, 8), len(users) - 1)
            )
            for liker in likers:
                PostLike.objects.get_or_create(post=post, user=liker)

        self.stdout.write(f'  ✓ 게시글 {len(created_posts)}개 완료')

    # ── 버디(펫) 생성 ─────────────────────────────────────────────────
    def _create_pets(self, users):
        self.stdout.write('버디(펫) 생성 중...')
        for user in users:
            if not user.has_pet:
                continue
            lv = user.level
            Pet.objects.get_or_create(
                user=user,
                defaults={
                    'name':               user.pet_name or random.choice(_PET_NAMES),
                    'pet_type':           random.choice(_PET_TYPES),
                    'level':              max(1, lv - random.randint(0, 2)),
                    'exp':                random.randint(lv * 100, lv * 300),
                    'affection':          random.randint(lv * 5, lv * 20),
                    'food_count':         random.randint(0, lv * 3),
                    'food_earned_today':  random.randint(0, 3),
                    'toys_count':         random.randint(0, lv * 2),
                    'toys_earned_today':  random.randint(0, 2),
                    'last_toy_date':      date.today(),
                    'equipped_item':      random.choice(_EQUIP_ITEMS),
                    'equipped_background': random.choice(_BG_ITEMS),
                }
            )
        self.stdout.write('  ✓ 완료')

    # ── 지식 그래프 ───────────────────────────────────────────────────
    def _create_knowledge(self, users):
        self.stdout.write('지식 그래프 데이터 생성 중...')
        concepts = list(Concept.objects.all())
        if not concepts:
            self.stdout.write('  (Concept 데이터 없음 — 건너뜀)')
            return

        for user in users:
            n = min(int(len(concepts) * user.knowledge_score * random.uniform(0.7, 1.0)), len(concepts))
            sampled = random.sample(concepts, n)
            bulk = []
            for concept in sampled:
                mastery = min(user.knowledge_score * random.uniform(0.5, 1.3), 1.0)
                total   = random.randint(3, 20)
                correct = int(total * mastery)
                bulk.append(UserKnowledge(
                    user=user,
                    concept=concept,
                    mastery_level=round(mastery, 4),
                    correct_count=correct,
                    total_attempts=total,
                ))
            UserKnowledge.objects.bulk_create(bulk, ignore_conflicts=True)
        self.stdout.write('  ✓ 완료')

    # ── 금융상품 구독 ─────────────────────────────────────────────────
    def _create_subscriptions(self, users):
        self.stdout.write('금융상품 구독 생성 중...')
        deposit_opts = list(DepositOptions.objects.all())
        saving_opts  = list(SavingOptions.objects.all())

        for user in users:
            if deposit_opts:
                n = random.randint(1, min(3, len(deposit_opts)))
                for opt in random.sample(deposit_opts, n):
                    DepositSubscription.objects.get_or_create(user=user, option=opt)

            if saving_opts:
                n = random.randint(0, min(2, len(saving_opts)))
                for opt in random.sample(saving_opts, n):
                    SavingSubscription.objects.get_or_create(user=user, option=opt)

        self.stdout.write('  ✓ 완료')
