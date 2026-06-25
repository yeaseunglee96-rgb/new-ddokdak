# -*- coding: utf-8 -*-
"""
다른 컴퓨터에서 IP 차단을 우회해 유튜브 재생목록의 자막 -> 개념 매칭 결과를 뽑아내기 위한
완전히 독립된(Django 프로젝트 없이 이 파일 하나로 동작) 스크립트.

준비:
    pip install youtube-transcript-api yt-dlp

실행 (기본값으로 두 재생목록을 모두 처리해서 한 JSON 파일로 합쳐 내보냄):
    python standalone_fetch_video_segments.py
    python standalone_fetch_video_segments.py --output my_result.json
    python standalone_fetch_video_segments.py --playlist "<다른 재생목록 URL>"

다 끝나면 만들어진 JSON 파일 하나만 돌려주면 됩니다. 원본 프로젝트에서
`python manage.py import_video_segments <그 파일>` 로 바로 적재합니다.
"""

import argparse
import json
import os
import re as _re
import sys

# ============================================================
# 아래 taxonomy 블록은 neuromap/taxonomy.py 의 CONCEPTS / _RULES /
# classify_script_chunk 를 그대로 옮겨온 것입니다 (Django 의존성 없음).
# 원본이 바뀌면 이 블록도 같이 맞춰줘야 합니다.
# ============================================================

CONCEPTS = {
    # --- 거시경제 ---
    "mac_gdp": ("GDP·GNI", "macro", "GDP(국내총생산)와 GNI(국민총소득)가 무엇을 기준으로 다른지 이해합니다."),
    "mac_inflation": ("인플레이션", "macro", "물가 상승이 소비, 고용, 자산가치에 미치는 영향을 이해합니다."),
    "mac_monetary": ("통화정책과 기준금리", "macro", "한국은행 기준금리 결정과 그 파급 경로(예금·대출·주식·채권)를 이해합니다."),
    "mac_fiscal": ("재정정책", "macro", "정부의 지출·세금 정책이 경기에 미치는 효과와 부작용을 이해합니다."),
    "mac_fx": ("환율", "macro", "환율이 결정되는 원리와 환율 변동이 개인 자산·소비에 미치는 영향을 이해합니다."),
    "mac_macro_theory": ("거시경제 심화이론", "macro", "성장이론, 균형이론 등 한 단계 더 깊은 거시경제 모델을 이해합니다."),
    "mac_global_issue": ("글로벌 이슈", "macro", "미중 갈등, 공급망, 탄소규제 등 글로벌 이슈가 국내 경제에 미치는 영향을 이해합니다."),
    "mac_basic_term": ("금융 기초 개념", "macro", "기회비용, 복리 등 금융 의사결정의 출발점이 되는 기초 용어를 이해합니다."),
    "mac_household": ("생활금융 우선순위", "macro", "금리·고용 변화 같은 거시 환경에 맞춰 내 자금의 우선순위를 판단하는 능력을 기릅니다."),

    # --- 투자심리 ---
    "beh_bias": ("투자 심리 편향", "behavioral", "FOMO, 매몰비용 등 투자 판단을 흐리는 심리적 편향을 인식합니다."),
    "beh_return_calc": ("수익률 계산", "behavioral", "세전/세후, 명목/실질 수익률을 정확히 구분해서 계산하는 능력을 기릅니다."),
    "beh_portfolio_theory": ("분산투자와 자산배분", "behavioral", "분산투자와 자산배분의 원리를 이해하고 현실적으로 적용합니다."),
    "investor_protection": ("금융소비자 보호제도", "consumer_protect", "고령자 보호, 적합성 원칙 등 금융소비자를 보호하는 제도를 이해합니다."),
    "fraud_prevention": ("금융사기 예방", "consumer_protect", "보이스피싱 등 금융사기 수법과 대응 방법을 이해합니다."),

    # --- 예적금 ---
    "dep_protection": ("예금자보호제도", "deposit", "예금자보호제도의 한도와 적용 범위를 정확히 이해합니다."),
    "dep_interest_calc": ("단리와 복리", "deposit", "단리와 복리의 계산 방식 차이와 장기적 효과를 이해합니다."),
    "dep_product_basic": ("예적금 상품구조", "deposit", "정기예금·적금, CD, MMDA 등 예적금 상품의 구조를 이해합니다."),
    "dep_rate_macro": ("예금금리와 시장금리", "deposit", "예대금리차 등 시중금리와 예금금리가 어떻게 연동되는지 이해합니다."),
    "dep_tax": ("예금과 세금", "deposit", "예금 이자에 대한 과세 구조와 금융소득종합과세를 이해합니다."),
    "dep_digital": ("디지털 금융", "deposit", "인터넷은행, 디지털 뱅크런 등 디지털 금융 환경의 특징을 이해합니다."),
    "dep_strategy": ("예적금 배치전략", "deposit", "목적과 기간에 맞춰 예적금을 분산·배치하는 전략을 세웁니다."),

    # --- 세금/연금 ---
    "pension": ("연금계좌(IRP·ISA·연금저축)", "tax_pension", "IRP·ISA·연금저축 등 연금계좌의 세제 혜택과 활용법을 이해합니다."),
    "inheritance_tax": ("상속과 증여세", "tax_pension", "상속·증여세의 공제 한도와 신고 의무를 이해합니다."),
    "retirement_planning": ("은퇴자산 설계", "tax_pension", "은퇴 후 현금흐름과 자산 우선순위를 설계하는 능력을 기릅니다."),

    # --- 증권 ---
    "stock_basics": ("주식시장 기초", "stock", "주식시장의 기본 구조와 거래 용어를 이해합니다."),
    "valuation": ("기업가치 평가", "stock", "PER·PBR 등 기업가치 평가 지표를 올바르게 해석합니다."),
    "market_mechanism": ("시장 거래 메커니즘", "stock", "공매도, 반대매매 등 시장 거래의 작동 방식을 이해합니다."),
    "ipo_governance": ("공모주와 기업행위", "stock", "공모주 청약, 자사주 매입 등 기업 행위가 갖는 의미를 이해합니다."),
    "etf_etn": ("ETF·ETN·ELS", "stock", "ETF·ETN·ELS 등 구조화 상품의 원금 보장 여부와 구조를 이해합니다."),
    "derivatives": ("옵션과 선물", "stock", "옵션·선물 등 파생상품의 기본 구조와 위험을 이해합니다."),
    "portfolio_alloc_stock": ("주식 자산배분", "stock", "생애주기와 투자기간에 맞는 주식 자산배분 전략을 세웁니다."),
    "market_theory_adv": ("자산가격결정 이론", "stock", "CAPM, APT 등 한 단계 더 깊은 자산가격결정 이론을 이해합니다."),
    "market_trend": ("증시 트렌드", "stock", "ESG, 반도체 사이클 등 최근 증시 트렌드를 이해합니다."),

    # --- 채권 ---
    "bond_basics": ("채권 가격과 금리", "bond", "채권 가격과 금리가 반대로 움직이는 기본 원리를 이해합니다."),
    "duration_risk": ("듀레이션", "bond", "듀레이션 개념으로 채권의 이자율 위험을 측정합니다."),
    "credit_spread": ("신용등급과 스프레드", "bond", "신용등급과 신용스프레드가 채권 가격에 미치는 영향을 이해합니다."),
    "yield_curve": ("수익률 곡선", "bond", "수익률 곡선의 형태와 그 안에 담긴 경제적 신호를 이해합니다."),
    "bond_strategy": ("채권 투자전략", "bond", "투자 목적에 맞는 채권 만기·전략(사다리, 면역화 등)을 설계합니다."),
    "bond_types": ("채권의 종류", "bond", "국채·회사채·ABS 등 채권의 종류별 특징과 위험을 구분합니다."),
    "bond_macro": ("채권시장과 매크로", "bond", "기준금리·환율 등 매크로 변화가 채권시장에 미치는 영향을 이해합니다."),

    # --- 보험 ---
    "ins_basics": ("보험의 기본원리", "insurance", "보험료와 보험금의 산정 원리(대수의 법칙, 예정이율)를 이해합니다."),
    "ins_product": ("보험상품 구조", "insurance", "실손·암보험·종신·연금보험 등 보험상품의 구조를 구분합니다."),
    "ins_strategy": ("보험 포트폴리오 전략", "insurance", "생애주기에 맞는 보험 포트폴리오 구성과 유지 전략을 세웁니다."),
    "ins_industry": ("보험산업 환경변화", "insurance", "IFRS17, 고령화 등 보험산업을 둘러싼 환경 변화를 이해합니다."),
    "ins_protect": ("보험 소비자 보호", "insurance", "분쟁조정, 청구시효 등 보험 소비자 보호 제도를 이해합니다."),

    # --- 부동산 ---
    "re_loan_reg": ("주택담보대출 규제", "realestate", "LTV·DTI·DSR 등 부동산 대출 규제의 차이를 이해합니다."),
    "re_tax": ("부동산 세금", "realestate", "종부세, 양도세 등 부동산 관련 세금 구조를 이해합니다."),
    "re_lease": ("전월세와 임차인 보호", "realestate", "전월세 계약과 전세사기 예방을 위한 핵심 절차를 이해합니다."),
    "re_subscription": ("청약과 분양제도", "realestate", "청약 가점제와 특별공급 등 분양 제도를 이해합니다."),
    "re_redevelop": ("재건축·재개발", "realestate", "재건축·재개발 사업의 절차와 사업성 판단 기준을 이해합니다."),
    "re_finance_product": ("부동산 금융상품", "realestate", "리츠, 주택연금, PF 등 부동산 관련 금융상품의 구조를 이해합니다."),
    "re_legal": ("부동산 권리관계", "realestate", "등기부등본, 근저당 등 부동산 권리관계 확인 절차를 이해합니다."),
    "re_market_macro": ("부동산시장과 매크로", "realestate", "금리·인구구조 변화가 부동산 시장에 미치는 영향을 이해합니다."),
}

_RULES = [
    ("mac_gdp", ["GDP", "GNI", "국내총생산"]),
    ("mac_inflation", ["인플레이션", "물가안정목표", "물가와 고용", "스태그플레이션"]),
    ("mac_monetary", ["통화정책", "한국은행", "기준금리", "QT와 QE", "QT의 채권", "금리 피벗", "양적", "중앙은행"]),
    ("mac_fiscal", ["재정정책", "재정승수", "한계소비성향"]),
    ("mac_fx", ["환율", "PPP와 UIP", "달러 패권", "달러 강세", "외화예금"]),
    ("mac_macro_theory", ["솔로우", "쿠즈네츠", "내쉬균형", "공공재", "국제수지", "시간비일관성", "명목 경직성", "토빈의 q"]),
    ("mac_global_issue", ["반도체", "미중", "탄소 규제", "공급망", "지정학", "기후 리스크를 금융", "핀테크 규제", "AI의 긍정", "글로벌 동조화", "중국 경기", "CBDC와 암호화폐", "디지털 환경에서"]),
    ("mac_basic_term", ["기초 금융 용어", "기회비용", "복리와 단리의 차이", "신용 관리"]),
    ("mac_household", ["생애주기 자산 배분", "가계 재무 설계", "위험 조정 수익률", "거시경제 리스크와 개인"]),

    ("beh_bias", ["편향", "FOMO", "매몰비용", "패닉 매도", "기관 = 합리적", "손실 회피와 위험 회피",
                  "주가 급등을 자동으로", "고수익+원금보장", "DCA를 무조건", "매수가 기준 손절"]),
    ("beh_return_calc", ["명목 수익률과 실질", "세전 수익률과 세후", "절대 수익률만으로", "자금 유출입이 있는",
                          "포트폴리오 드리프트", "위기 시 상관관계", "레버리지의 하방"]),
    ("beh_portfolio_theory", ["분산 투자의 원리", "MPT의 한계", "블랙-숄즈", "팩터 투자", "CAPM 공식에서",
                               "포트폴리오 베타", "완전 음의 상관관계", "베타 계수"]),

    ("dep_protection", ["예금자보호", "예금보험제도", "저축은행의 예금"]),
    ("dep_interest_calc", ["복리와 단리 만기", "단리 계산", "단리와 복리의 10년", "실질금리 계산", "정기예금과 적금의 실제",
                            "정기예금과 정기적금의 이자", "이자 생활 계획"]),
    ("dep_product_basic", ["정기예금의 확정이율", "요구불예금", "MMDA", "CMA와 MMDA", "MMF의", "파킹통장",
                            "거주자외화예금", "CD의", "CD를", "고정금리와 변동금리 예금", "공시이율", "사다리식 예금",
                            "월이자지급형", "특판 예금", "ELD의"]),
    ("dep_rate_macro", ["예대금리차", "예대율 규제", "예금 금리가 기준금리", "장단기 금리 역전의 예금", "기준금리 인하 시 장기",
                         "금리 인상 환경에서 장기", "금리 방향에 따른 예금", "유동성 프리미엄의 의미와 수익률 곡선",
                         "미국 기준금리 인상이 한국 예금"]),
    ("dep_tax", ["금융소득종합과세", "금융소득 종합과세", "금융소득 2,000만", "금융소득 1,800만", "이자소득세",
                 "비과세종합저축"]),
    ("dep_digital", ["인터넷전문은행", "뱅크런", "오픈뱅킹", "예약자금이체", "토큰 증권", "예금토큰", "디지털 뱅크런"]),
    ("dep_strategy", ["우대금리 조건", "예금 중도해지", "목적 자금의 성격", "목적별 자금의 시간", "비상 자금",
                       "자산 규모 증가에 따른 예금", "긴급 자금 조달", "사업 운영 자금", "고액 예금의", "고액 자산의 예금자보호",
                       "대규모 예금 운용", "초고령사회 예금", "자녀 명의 예금", "미성년 손자", "배우자 증여재산",
                       "예금의 표면 금리"]),

    ("pension", ["IRP", "ISA", "연금저축", "DB형과 DC형", "TDF", "디폴트옵션", "3층 연금체계", "퇴직금 과세 이연",
                 "세제 계좌 우선순위", "주택청약종합저축"]),
    ("inheritance_tax", ["증여세", "상속", "소득공제와 세액공제", "세금 구조 및 누진세"]),
    ("retirement_planning", ["은퇴 직전", "장기 은퇴 자산", "은퇴 후 보험", "퇴직 전후 보장", "은퇴 후 과도한 보험료",
                              "고령화에 따른 은행", "고령화·저성장"]),

    ("stock_basics", ["주식 시장 기본 용어", "국내 주식시장 구조", "주식 거래 기본 용어", "코스닥을 코스피",
                       "1인 1표와 1주", "우선주의", "융자와 대주", "액면 분할", "주식 병합", "배당 기준일",
                       "발행 주식 수와 주가"]),
    ("valuation", ["PER", "PBR", "내재가치 평가", "베타 계수와 투자 위험성", "CAPE를", "절대 주가를", "배당금 절대 금액",
                    "배당 수익을 수익률", "배당성향과 성장률"]),
    ("market_mechanism", ["공매도", "무차입 공매도", "반대매매", "숏 스퀴즈", "비드-애스크", "시장 충격 비용",
                           "프로그램 매매", "시장 조성자", "DART를"]),
    ("ipo_governance", ["공모주", "IPO", "자사주 매입"]),
    ("etf_etn", ["ETF 상품 구조", "ETF 운용보수", "ELS를", "ELS의", "DLS의", "ADR과", "ETN의", "콘탱고와 백워데이션",
                  "환헤지", "헤지 수단의 비용", "커버드콜"]),
    ("derivatives", ["옵션", "선물", "델타를", "변동성과 콜옵션", "IRS에서", "IRS 스프레드", "금리 선물", "금리스왑"]),
    ("portfolio_alloc_stock", ["생애주기별 적정 자산", "분산 투자의 원리와 상관관계", "테마주 투기와 가치 투자",
                                "정기 적립식 투자", "집중 투자의 비체계적", "투자 기간과 위험 감내도",
                                "알고리즘 전략의 과거"]),
    ("market_theory_adv", ["MM 이론", "CML과 SML", "APT와 CAPM", "EMH와 팩터", "레버리지 사이클", "역선택의 주식",
                            "금융 전염의", "행동 편향으로", "시장 기대와 주가 선반영", "금융 시장 구조 및 거래",
                            "기업 자본 구조와 가치"]),
    ("market_trend", ["ESG", "밸류업", "반도체 사이클", "MSCI", "스태그플레이션 환경", "수급 데이터", "선물·옵션 만기일",
                       "M&A 시", "배당성장주", "글로벌 주식 시장 주요", "수익률 곡선 정상", "인플레이션 환경에서 업종별"]),

    ("bond_basics", ["채권과 주식의 기본", "채권 가격과 금리의 역관계", "표면금리와 YTM", "표면금리와 만기수익률",
                      "표면금리와 채권 시장", "표면금리와 듀레이션", "채권 가격과 YTM", "할인율과 현재가치",
                      "채권 신용등급 체계", "지방채 발행", "할인채 만기", "만기 도래 시 자동 연장", "이표채, 복리채",
                      "채무불이행과 채무상환유예", "후순위채", "회사채 발행 절차", "채권 만기보유와 중도매도",
                      "신용 등급을 정부", "낙찰 금리 방향", "STRIPS"]),
    ("duration_risk", ["듀레이션", "만기 보유 시에도 이자율", "볼록성", "수정 듀레이션", "면역", "ALM 전략"]),
    ("credit_spread", ["신용 위험과 높은 금리", "신용 스프레드", "신용스프레드", "CDS", "BBB를", "등급 강등",
                        "신용 사이클", "회사채의 신용"]),
    ("yield_curve", ["수익률 곡선", "역전형 수익률", "장단기 금리 역전", "플래트너와 스티프너", "스티프너의 장기금리",
                      "수준 팩터와 기울기", "역전 곡선에서"]),
    ("bond_strategy", ["만기 사다리", "상대가치 거래", "콜 옵션 보유자", "이상 스프레드", "퇴직 시점 고려",
                        "노후 생활비 목적 채권", "채권 투자 전 필수", "물가연동채", "물가채의", "고액 자산가의 채권",
                        "환헤지 미적용 글로벌 채권"]),
    ("bond_types", ["국채의 발행", "국채를 예금자", "은행 채권의 안전성", "채권 펀드를 예금처럼", "ABS의", "ABS 발행",
                     "코코본드", "P-CBO", "ETN의 발행사", "CB 전환", "선불 위험", "물가채의 명목"]),
    ("bond_macro", ["기준금리와 채권 가격", "채권과 예금의 세후", "신용스프레드 확대와 채권 유형", "글로벌 채권 지수 편입",
                     "한미 금리 역전", "채권시장안정펀드", "KP스프레드", "기준금리 인하의 국내·외국인",
                     "채권시가평가와 IRP", "그린본드", "국고채전문딜러", "MOVE 지수", "단일금리방식과 복수금리방식",
                     "KOFR 도입", "국채선물", "유동성 위기 시 모든 채권", "높은 금리를 무조건"]),

    ("ins_basics", ["보험료(납부)와 보험금", "대수의 법칙", "예정이율", "수지상등", "보험 가격 산정", "보험료 구조 및 운용",
                     "확정금리형과 금리연동형", "역선택 방지", "피보험 이익", "손해율의 의미"]),
    ("ins_product", ["4세대 실손", "암보험 대기기간", "CI보험과 암보험", "종신보험을 자산이전", "실손보험 세대별",
                      "유병자보험", "변액·일반 연금보험", "변액보험", "저축성보험 과세", "연금 수령 형태", "간병보험",
                      "급여(건강보험 적용)와 비급여", "단독 실손보험", "치매보험", "ILP의", "한정 고지형",
                      "실버 보험의", "배상책임보험", "보험 종류별"]),
    ("ins_strategy", ["보험 가입 전 약관", "자녀 독립 후에도", "변액연금의 투자 기간", "보험료 납부 곤란",
                       "은퇴 후 과도한 보험료", "보험료 할인 제도", "보험료 부담 시 활용", "생애주기별 보험",
                       "생애주기별 적정 보험", "납입 기간 선택", "동일 보장 수준에서 보험료", "순수 보장형의 보험료",
                       "자동 대출납입", "자영업자의 소득 보장", "납입 완료 종신보험", "은퇴 후 보험의 역할",
                       "장기 유지 보험", "치매 발생 시 보험", "보험의 목적과 필요성", "위험 특성에 맞는 보험",
                       "보험 기간·목적에 따른", "연금 개시 시점", "노후 위험 분류", "보험 필요성 판단",
                       "노후 보험 리모델링", "보험 특약"]),
    ("ins_industry", ["IFRS17", "디지털 보험의", "헬스케어 연계 보험", "저출산·고령화의 보험", "보험사 재무 건전성",
                       "보험 시장 정보 비대칭", "보험사 건전성 평가", "고령화에 따른 보험", "인슈어테크",
                       "인구구조 변화와 보험", "보험사 글로벌"]),
    ("ins_protect", ["보험사의 중요 사항 설명", "보험금 청구 시효", "보험 분쟁 시 금융감독원", "보험사 합병·부실",
                      "보험사기가 모든", "실손보험료 급등의 구조적", "보험 면책 조항", "개인 보험료 세액공제",
                      "재보험 조약", "보험 계약 당사자", "보험 약관 면책", "보험 산업 구조 및 위험 분산",
                      "사회보험 재원 구조", "보험 소비자 권리", "보험 해지 손익", "연금 수령 형태 선택 기준 및 상속",
                      "사회보험과 민영보험", "보험 분쟁 시 권리", "보험 예금자보호", "공적 복지와 민영보험",
                      "보험 소비자 권리 및 판매", "즉시 연금", "연금 유형 선택과 자산 이전", "IFRS17 수익성"]),

    ("re_loan_reg", ["LTV", "DTI", "DSR", "스트레스 DSR"]),
    ("re_lease", ["전세가율", "역전세", "깡통전세", "전세 계약 시", "전세사기", "전월세 전환율", "임대차 3법",
                   "계약갱신청구권", "보증금 미반환", "전입신고", "빌라 전세", "임대사업자 등록", "간주임대료",
                   "임차인 보증금"]),
    ("re_tax", ["1세대 1주택 비과세", "종부세", "공시가격과 실거래가", "개발이익환수제", "다운사이징의 비과세",
                 "매매와 증여의 즉각적", "부동산 이전 방법", "취득세", "개별공시지가", "공시가격·기준시가",
                 "재건축 초과이익환수제", "다주택자 양도세", "상속주택 특례", "일시적 2주택"]),
    ("re_subscription", ["청약 가점제", "생애최초 주택구입", "생애최초 특별공급", "보금자리론", "정책 모기지",
                          "집단대출"]),
    ("re_redevelop", ["재건축", "재개발", "용적률", "분양가 상한제", "조합원 입주권", "도정법", "공공관리제",
                       "안전진단 완화"]),
    ("re_finance_product", ["MBS의 조기상환위험", "리츠의", "주택연금", "갭투자", "영끌 투자", "부동산 임대수익률",
                              "PF대출", "부동산 PF의", "PF 부실", "PFV의", "오피스텔 투자", "상가 투자",
                              "토지 개발사업의 PF", "표면 수익률과 실질 수익률"]),
    ("re_legal", ["등기부등본", "근저당", "가처분등기", "네거티브 에쿼티", "경락잔금대출", "가압류 부동산",
                   "토지거래허가구역"]),
    ("re_market_macro", ["미분양주택", "PIR의", "부동산 군집행태", "고령화·1~2인 가구", "그린벨트 해제",
                          "3기 신도시", "프롭테크", "보유세·거래세", "저출산·고령화가 모든 지역", "공공임대주택",
                          "부동산의 공급 비탄력성", "가계부채 급증", "부동산 장기 투자", "금리와 부동산 가격의 역",
                          "부동산 버블과 가계부채", "부동산의 거시경제 파급", "부동산 과다 보유", "부동산 편중의"]),

    ("fraud_prevention", ["보이스피싱"]),
    ("investor_protection", [
        "적합성 원칙", "계좌추적권", "금융소비자보호법", "적합성 위반", "적정성 위반",
        "설명의무", "불공정영업행위", "부당권유", "청약철회권", "위법계약해지권",
    ]),

    # 2차 보정 (1차 규칙으로 분류되지 않은 항목)
    ("bond_basics", ["금리-채권 가격 역의 관계"]),
    ("dep_protection", ["보호 상품과 비보호"]),
    ("mac_household", ["금리 변화가 개인 금융", "단기 유동성 위기", "기대 수익률과 확정 비용", "채무조정 제도",
                        "고용 불안 시기", "금리 급등+주가 폭락", "자산 편중(부동산 과다)"]),
    ("market_theory_adv", ["정보 효율성"]),
    ("market_trend", ["금리와 채권 가격·성장주", "금리 인상과 섹터별", "금리와 성장주"]),
    ("ins_strategy", ["보험 해지 후 재가입", "은퇴 후 연금 수입 대비 보험료"]),
    ("dep_tax", ["세금우대 상품"]),
    ("beh_portfolio_theory", ["대체투자"]),
    ("etf_etn", ["운용사 파산"]),
    ("yield_curve", ["채권 금리 결정 요인", "유동성 프리미엄 이론"]),
    ("pension", ["국민연금"]),
    ("mac_monetary", ["금리 인하의 맥락"]),
    ("re_finance_product", ["PF 리스크의 금융 시스템"]),
    ("valuation", ["평가 방법 선택 기준", "알파를 단순"]),
    ("beh_bias", ["실적 호조"]),
    ("stock_basics", ["지수 산출 방식"]),
    ("bond_strategy", ["높은 수익률만 보고", "금리 인하 시 단기채", "예금과 채권의 원금 보호", "금리 인하 기대 시 최적"]),
    ("credit_spread", ["경기 침체기에 HY"]),
    ("bond_types", ["채권 발행 주체별"]),
    ("dep_interest_calc", ["단리와 복리 만기 수령액"]),
    ("dep_strategy", ["이자 생활을 위한 원금", "예금 세후 금리와 대출 금리", "확정 목적·시점 자금", "예금 외 자산의 세후"]),
    ("dep_product_basic", ["COFIX", "정기적금과 자유적립식", "적금 납입 연체", "예금 광고 최고금리"]),
    ("retirement_planning", ["가처분소득과 저축 여력"]),
    ("dep_digital", ["AI 예금 추천"]),
    ("ins_product", ["암 진단 시 실손보험과 암보험을 별도로 청구"]),
    ("ins_industry", ["기후 변화로 발생하는 보험"]),
    ("ins_basics", ["고지의무 위반"]),
    ("ins_protect", ["보험사 부실 시 대응 방법"]),
    ("re_loan_reg", ["주택 구매 전 재무적 역량"]),
    ("re_market_macro", ["부동산 양극화에서 지역별"]),
    ("re_redevelop", ["건폐율"]),
    ("re_subscription", ["청약 가점 3요소"]),
]

_GENERIC_NAME_TOKENS = {
    "금융", "소비자", "보호", "제도", "개념", "기초", "구조", "전략", "이론",
    "관리", "계획", "상품", "시장", "투자", "위험", "수익", "평가", "원리",
    "규제", "보험", "예금", "적금", "자산", "환경", "변화", "기본",
}

_CONCEPT_NAME_TOKENS = {
    key: [
        tok for tok in _re.split(r"[·/()\s]+", name)
        if len(tok) >= 2 and tok not in _GENERIC_NAME_TOKENS
    ]
    for key, (name, _domain, _desc) in CONCEPTS.items()
}


def _compact(s: str) -> str:
    return _re.sub(r"\s+", "", s)


_FILLER_TOKENS = {
    "그리고", "그래서", "그러면", "그런데", "그러니까", "그러고", "그럼", "하지만",
    "근데", "이제", "정말", "그냥", "그게", "여기서", "이렇게", "저렇게", "이거",
    "저거", "그거", "이것", "저것", "그것", "때문에", "그래도", "이때", "사실",
    "보면", "되는", "하는", "있는", "없는", "같은", "위해", "통해", "대해", "대한",
    "경우", "정도", "이상", "이하", "이번", "오늘", "지금", "여러분", "우리가",
    "우리는", "그렇게", "조금", "일단", "음악", "웃음", "박수", "자막", "반드시",
    "특히", "먼저", "다시", "바로", "혹시", "아무리", "무조건",
}

_PREDICATE_SUFFIX_RE = _re.compile(
    r"(습니다|ㅂ니다|니다|했다|았다|었다|한다|된다|됩니다|있다|없다|입니다"
    r"|해요|아요|어요|네요|거예요|예요)$"
)

_PARTICLE_SUFFIXES = [
    "으로는", "에서는", "에게서", "한테서", "이라고", "에서", "에게", "한테",
    "까지", "부터", "으로", "이나", "라도", "마저", "조차", "밖에", "처럼", "보다",
    "을", "를", "이", "가", "은", "는", "에", "로", "와", "과", "도", "만", "의",
]


def _strip_particle(token):
    for suf in _PARTICLE_SUFFIXES:
        if token.endswith(suf) and len(token) - len(suf) >= 2:
            return token[: -len(suf)]
    return token


def _extract_highlight(text, exclude):
    cleaned = _re.sub(r"\[[^\]]*\]", " ", text)
    raw_tokens = _re.findall(r"[가-힣]{2,}", cleaned)
    counts = {}
    for raw in raw_tokens:
        if _PREDICATE_SUFFIX_RE.search(raw):
            continue
        tok = _strip_particle(raw)
        if len(tok) < 2 or tok in _FILLER_TOKENS or tok in _GENERIC_NAME_TOKENS or tok in exclude:
            continue
        counts[tok] = counts.get(tok, 0) + 1
    if not counts:
        return None
    return max(counts, key=lambda t: (counts[t], len(t)))


def classify_script_chunk(text, min_score=2):
    compact_text = _compact(text)
    scores = {}
    matched_terms = {}
    for key, keywords in _RULES:
        for kw in keywords:
            if _compact(kw) in compact_text:
                scores[key] = scores.get(key, 0) + 2
                matched_terms.setdefault(key, []).append(kw)
    for key, tokens in _CONCEPT_NAME_TOKENS.items():
        for tok in tokens:
            if _compact(tok) in compact_text:
                scores[key] = scores.get(key, 0) + 1
                matched_terms.setdefault(key, []).append(tok)

    if not scores:
        return None
    best_key = max(scores, key=lambda k: scores[k])
    if scores[best_key] < min_score:
        return None
    terms = matched_terms.get(best_key, [])
    fallback_label = max(terms, key=len) if terms else CONCEPTS[best_key][0]
    label = _extract_highlight(text, exclude=set(terms)) or fallback_label
    return best_key, scores[best_key], label


# ============================================================
# 여기부터는 fetch_video_segments 관리 커맨드의 비-Django 부분
# (재생목록 영상 목록 가져오기 + 자막 구간 묶기 + main 진입점)
# ============================================================

DEFAULT_PLAYLISTS = [
    "https://www.youtube.com/playlist?list=PLolOdz0YW97_yn4kKAh85K2nVyKe12gYZ",
    "https://www.youtube.com/playlist?list=PLolOdz0YW979IP1SbFcqJdTUlMQz_oY28",
]
WINDOW_SECONDS = 45


def fetch_playlist_videos(yt_dlp, playlist_url):
    flat_opts = {"extract_flat": True, "quiet": True, "skip_download": True}
    with yt_dlp.YoutubeDL(flat_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)
    entries = [e for e in (info.get("entries") or []) if e.get("id")]

    full_opts = {"quiet": True, "skip_download": True, "extract_flat": False}
    videos = []
    with yt_dlp.YoutubeDL(full_opts) as ydl:
        for e in entries:
            video_id = e["id"]
            try:
                full_info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
                title = full_info.get("title") or e.get("title") or video_id
            except Exception:
                title = e.get("title") or video_id
            videos.append({"id": video_id, "title": title})
    return videos


def chunk_transcript(raw_segments, window_seconds):
    windows = []
    cur_texts = []
    cur_start = None
    cur_end = 0.0

    for seg in raw_segments:
        if cur_start is None:
            cur_start = seg["start"]
        cur_texts.append(seg["text"])
        cur_end = seg["start"] + seg["duration"]
        if cur_end - cur_start >= window_seconds:
            windows.append((cur_start, cur_end, " ".join(cur_texts)))
            cur_texts, cur_start = [], None

    if cur_texts and cur_start is not None:
        windows.append((cur_start, cur_end, " ".join(cur_texts)))

    return windows


def load_progress(output_path):
    """기존 출력 파일이 있으면 읽어서 (처리된 video_id 집합, 기존 row 목록)을 돌려준다.
    중간에 막히거나 에러나서 멈췄을 때, 같은 --output 경로로 다시 실행하면 이미 처리한
    영상은 건너뛰고 나머지부터 이어서 진행하기 위한 것 (재시작/resume 지원).

    예전 버전은 그냥 row 배열만 저장했었는데, 그 형식도 그대로 읽어들인다 — 그 경우
    "처리됨"은 결과에 등장한 video_id로만 추정한다(매칭이 0개였던 영상은 또 시도될 수
    있지만, 그래도 데이터가 틀려지진 않는다. 그냥 약간 비효율적일 뿐).
    """
    if not os.path.exists(output_path):
        return set(), []

    with open(output_path, encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        rows = data.get("rows", [])
        processed = set(data.get("processed_video_ids", []))
    else:
        rows = data
        processed = set()

    processed |= {row["video_id"] for row in rows}
    print(f"기존 결과 {output_path} 발견: row {len(rows)}개, 처리된 영상 {len(processed)}개 -> 이어서 진행합니다.")
    return processed, rows


def save_progress(output_path, processed_video_ids, rows):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"processed_video_ids": sorted(processed_video_ids), "rows": rows}, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description="유튜브 재생목록 자막 -> 개념 매칭 JSON 추출 (독립 실행)")
    parser.add_argument("--playlist", action="append", default=None, help="처리할 재생목록 URL (여러 번 줄 수 있음). 안 주면 기본 2개를 처리.")
    parser.add_argument("--window", type=int, default=WINDOW_SECONDS)
    parser.add_argument("--min-score", type=int, default=2)
    parser.add_argument("--output", default="video_segments_export.json")
    parser.add_argument("--restart", action="store_true", help="기존 --output 파일을 무시하고 처음부터 다시 시작")
    args = parser.parse_args()

    try:
        import yt_dlp
        from youtube_transcript_api import YouTubeTranscriptApi
        from youtube_transcript_api._errors import (
            TranscriptsDisabled,
            NoTranscriptFound,
            RequestBlocked,
            VideoUnplayable,
        )
    except ImportError:
        print("youtube-transcript-api / yt-dlp 가 설치되어 있지 않습니다.")
        print("먼저 실행: pip install youtube-transcript-api yt-dlp")
        sys.exit(1)

    playlists = args.playlist or DEFAULT_PLAYLISTS
    transcript_api = YouTubeTranscriptApi()
    valid_keys = set(CONCEPTS.keys())

    if args.restart:
        processed_video_ids, all_rows = set(), []
    else:
        processed_video_ids, all_rows = load_progress(args.output)

    blocked = False
    newly_processed = 0

    for playlist_url in playlists:
        print(f"== 재생목록 처리 시작: {playlist_url}")
        videos = fetch_playlist_videos(yt_dlp, playlist_url)
        todo = [v for v in videos if v["id"] not in processed_video_ids]
        print(f"   영상 {len(videos)}개 확인 (이미 처리됨 {len(videos) - len(todo)}개, 남음 {len(todo)}개)")

        for video in todo:
            try:
                transcript = transcript_api.fetch(video["id"], languages=["ko", "ko-KR"])
            except (TranscriptsDisabled, NoTranscriptFound):
                print(f"   자막 없음, 건너뜀: {video['title']}")
                processed_video_ids.add(video["id"])
                save_progress(args.output, processed_video_ids, all_rows)
                continue
            except VideoUnplayable:
                # 비공개 처리된 영상 등 — IP 차단과 무관하게 영구적으로 못 가져온다.
                # 재시도해도 절대 안 되므로 "처리됨"으로 표시해서 다음 실행에서 또
                # 시도하지 않게 한다.
                print(f"   비공개/재생불가 영상, 건너뜀: {video['title']}")
                processed_video_ids.add(video["id"])
                save_progress(args.output, processed_video_ids, all_rows)
                continue
            except RequestBlocked:
                print("   !! YouTube가 이 IP의 자막 요청을 막았습니다(너무 많은 요청). 여기서 중단합니다.")
                blocked = True
                break
            except Exception as exc:
                print(f"   자막 가져오기 실패({exc}), 건너뜀: {video['title']}")
                # 막힌 게 아니라 이 영상만의 일시적 문제일 수 있으니, "처리됨"으로 표시하지
                # 않는다 — 다음 실행에서 다시 시도하게 둔다.
                continue

            windows = chunk_transcript(transcript.to_raw_data(), args.window)
            matched_for_video = 0
            for start_seconds, end_seconds, text in windows:
                result = classify_script_chunk(text, min_score=args.min_score)
                if result is None:
                    continue
                concept_key, score, label = result
                if concept_key not in valid_keys:
                    continue
                all_rows.append(
                    {
                        "concept_key": concept_key,
                        "video_id": video["id"],
                        "video_title": video["title"],
                        "start_seconds": int(start_seconds),
                        "end_seconds": int(end_seconds),
                        "text": text,
                        "score": score,
                        "label": label,
                    }
                )
                matched_for_video += 1

            processed_video_ids.add(video["id"])
            newly_processed += 1
            # 영상 하나 끝날 때마다 바로 저장 — 중간에 또 막히거나 에러가 나도 그때까지의
            # 진행은 파일에 남아있어서, 다시 실행하면 그 다음부터 이어진다.
            save_progress(args.output, processed_video_ids, all_rows)

            print(f"   {video['title']}: 구간 {len(windows)}개 중 {matched_for_video}개 매칭")

        if blocked:
            break

    concept_hit_counts = {}
    for row in all_rows:
        concept_hit_counts[row["concept_key"]] = concept_hit_counts.get(row["concept_key"], 0) + 1

    print(f"\n이번 실행에서 새로 처리한 영상 {newly_processed}개. 누적 총 {len(all_rows)}개 구간 -> {args.output}")
    print(f"매칭된 개념 {len(concept_hit_counts)}/{len(valid_keys)}개")
    if blocked:
        print("주의: IP 차단으로 중간에 멈췄습니다. 같은 명령을 잠시 후 다시 실행하면 처리 안 된 영상부터 이어집니다.")

    uncovered = sorted(valid_keys - set(concept_hit_counts.keys()))
    if uncovered:
        names = [CONCEPTS[k][0] for k in uncovered]
        print(f"매칭 안 된 개념 {len(uncovered)}개: {', '.join(names[:10])}{' ...' if len(names) > 10 else ''}")


if __name__ == "__main__":
    main()
