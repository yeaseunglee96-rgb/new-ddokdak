# -*- coding: utf-8 -*-
"""
600개 퀴즈 문항의 세부 취약점(weakness)을 약 50개의 직관적인 매크로 개념으로
묶어주는 분류 체계.

메인 프로젝트(13-pjt)는 weakness 문자열 하나당 Concept 노드를 하나씩 만들기 때문에
지식 그래프에 최대 600개의 고립된 점이 찍힌다. 이 모듈은 그 600개를 의미 기반으로
재그룹화해서, 사람이 한눈에 읽을 수 있는 지식 지도(노드 약 50개, 서로 연결된 엣지 포함)를
만드는 데이터를 제공한다.

구조:
- DOMAINS: 노드 색상/범례용 상위 카테고리 9개
- CONCEPTS: 매크로 개념 53개 (key -> name/domain/description)
- RELATIONSHIPS: 매크로 개념 간 curated edge (학습 로드맵 역할)
- classify_weakness(): 원본 weakness 문자열 -> 매크로 개념 key
- classify_script_chunk(): 영상 자막 구간 텍스트 -> (매크로 개념 key, 매치 점수)
"""

import re as _re

DOMAINS = {
    # 채도를 낮춘 톤온톤 팔레트 (밝기·채도를 비슷하게 맞춰 한 화면에서 같이 봐도 차분하게 어울리도록)
    "macro": {"label": "거시경제", "color": "#3C6E8F"},
    "deposit": {"label": "예적금", "color": "#2E86AB"},
    "tax_pension": {"label": "세금/연금", "color": "#4F9D69"},
    "stock": {"label": "증권", "color": "#C08A2E"},
    "bond": {"label": "채권", "color": "#7B6FA6"},
    "insurance": {"label": "보험", "color": "#B0506E"},
    "realestate": {"label": "부동산", "color": "#BD7B4F"},
    "behavioral": {"label": "투자심리", "color": "#3F8F8F"},
    "consumer_protect": {"label": "안전/소비자보호", "color": "#6B7280"},
}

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

# (from_key, to_key, type) — type: "prerequisite"(선행 개념) | "related"(연관 개념)
RELATIONSHIPS = [
    # 거시경제 내부
    ("mac_basic_term", "mac_gdp", "prerequisite"),
    ("mac_gdp", "mac_inflation", "prerequisite"),
    ("mac_inflation", "mac_monetary", "prerequisite"),
    ("mac_monetary", "mac_fiscal", "related"),
    ("mac_monetary", "mac_fx", "prerequisite"),
    ("mac_monetary", "mac_macro_theory", "prerequisite"),
    ("mac_fx", "mac_global_issue", "prerequisite"),
    ("mac_global_issue", "mac_macro_theory", "related"),
    ("mac_basic_term", "mac_household", "prerequisite"),

    # 투자심리 / 소비자보호
    ("beh_bias", "beh_return_calc", "prerequisite"),
    ("beh_return_calc", "beh_portfolio_theory", "prerequisite"),
    ("beh_bias", "investor_protection", "related"),
    ("investor_protection", "fraud_prevention", "prerequisite"),
    ("mac_household", "investor_protection", "related"),
    ("beh_portfolio_theory", "retirement_planning", "related"),

    # 예적금 내부
    ("dep_protection", "dep_product_basic", "prerequisite"),
    ("dep_product_basic", "dep_interest_calc", "prerequisite"),
    ("dep_interest_calc", "dep_strategy", "prerequisite"),
    ("dep_protection", "dep_rate_macro", "related"),
    ("dep_rate_macro", "dep_strategy", "prerequisite"),
    ("dep_strategy", "dep_tax", "prerequisite"),
    ("dep_product_basic", "dep_digital", "related"),
    ("dep_digital", "dep_protection", "related"),
    ("mac_monetary", "dep_rate_macro", "related"),
    ("mac_inflation", "dep_strategy", "related"),

    # 세금/연금 내부 + 다리
    ("dep_tax", "pension", "prerequisite"),
    ("pension", "inheritance_tax", "related"),
    ("pension", "retirement_planning", "prerequisite"),
    ("inheritance_tax", "re_tax", "related"),

    # 증권 내부
    ("stock_basics", "valuation", "prerequisite"),
    ("valuation", "market_theory_adv", "prerequisite"),
    ("market_theory_adv", "portfolio_alloc_stock", "prerequisite"),
    ("portfolio_alloc_stock", "beh_portfolio_theory", "related"),
    ("stock_basics", "market_mechanism", "prerequisite"),
    ("market_mechanism", "derivatives", "prerequisite"),
    ("stock_basics", "ipo_governance", "related"),
    ("valuation", "etf_etn", "related"),
    ("etf_etn", "derivatives", "related"),
    ("market_trend", "valuation", "related"),
    ("market_trend", "market_theory_adv", "related"),
    ("beh_bias", "portfolio_alloc_stock", "related"),
    ("beh_return_calc", "valuation", "related"),
    ("mac_monetary", "market_trend", "related"),

    # 채권 내부 + 다리
    ("bond_basics", "duration_risk", "prerequisite"),
    ("duration_risk", "yield_curve", "prerequisite"),
    ("yield_curve", "credit_spread", "prerequisite"),
    ("credit_spread", "bond_types", "prerequisite"),
    ("bond_types", "bond_strategy", "prerequisite"),
    ("bond_strategy", "bond_macro", "related"),
    ("bond_basics", "bond_macro", "related"),
    ("duration_risk", "bond_strategy", "related"),
    ("mac_monetary", "bond_macro", "related"),
    ("bond_basics", "stock_basics", "related"),
    ("retirement_planning", "bond_strategy", "related"),

    # 보험 내부 + 다리
    ("ins_basics", "ins_product", "prerequisite"),
    ("ins_product", "ins_strategy", "prerequisite"),
    ("ins_strategy", "ins_protect", "related"),
    ("ins_basics", "ins_industry", "related"),
    ("ins_industry", "ins_protect", "related"),
    ("retirement_planning", "ins_strategy", "related"),

    # 부동산 내부 + 다리
    ("re_loan_reg", "re_tax", "prerequisite"),
    ("re_tax", "re_subscription", "related"),
    ("re_subscription", "re_redevelop", "prerequisite"),
    ("re_redevelop", "re_finance_product", "related"),
    ("re_finance_product", "re_market_macro", "related"),
    ("re_loan_reg", "re_lease", "related"),
    ("re_lease", "re_legal", "prerequisite"),
    ("re_legal", "re_finance_product", "related"),
    ("mac_monetary", "re_loan_reg", "related"),
    ("mac_inflation", "re_market_macro", "related"),
    ("re_finance_product", "bond_types", "related"),
]

# weakness 문자열 -> 매크로 개념 key. 먼저 매치되는 규칙이 우선한다.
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


def classify_weakness(weakness: str) -> str | None:
    """weakness 원문 -> 매크로 개념 key. 매치되지 않으면 None."""
    for key, keywords in _RULES:
        for kw in keywords:
            if kw in weakness:
                return key
    return None


# 여러 개념 이름에 공통으로 들어가는 일반어. 이런 단어만 매치돼서 점수를 받으면
# (예: "보호", "관리", "금융") 거의 모든 영상 구간이 아무 개념에나 다 걸리게 되므로 후보에서 뺀다.
_GENERIC_NAME_TOKENS = {
    "금융", "소비자", "보호", "제도", "개념", "기초", "구조", "전략", "이론",
    "관리", "계획", "상품", "시장", "투자", "위험", "수익", "평가", "원리",
    "규제", "보험", "예금", "적금", "자산", "환경", "변화", "기본",
}

# 개념 이름 자체도 자막에서 그대로 언급되는 경우가 많아 (예: "보이스피싱", "적합성") 키워드로 같이 쓴다.
# 단, 위 일반어는 제외 — 개념마다 다른, 식별력 있는 토큰만 남긴다.
_CONCEPT_NAME_TOKENS = {
    key: [
        tok for tok in _re.split(r"[·/()\s]+", name)
        if len(tok) >= 2 and tok not in _GENERIC_NAME_TOKENS
    ]
    for key, (name, _domain, _desc) in CONCEPTS.items()
}


def _compact(s: str) -> str:
    """공백을 없애고 비교한다 — 자동 자막은 "보이스 피싱"처럼 띄어 쓰지만 규칙은
    "보이스피싱"으로 붙여 써 둔 경우가 많아, 공백 차이로 매치를 놓치는 걸 막는다."""
    return _re.sub(r"\s+", "", s)


# 자막에서 흔히 나오는 접속사/대명사/필러/부사. 이런 단어가 가장 자주 나왔다는
# 이유로 대표 키워드로 뽑히면 의미 없는 라벨이 되므로 후보에서 뺀다.
_FILLER_TOKENS = {
    "그리고", "그래서", "그러면", "그런데", "그러니까", "그러고", "그럼", "하지만",
    "근데", "이제", "정말", "그냥", "그게", "여기서", "이렇게", "저렇게", "이거",
    "저거", "그거", "이것", "저것", "그것", "때문에", "그래도", "이때", "사실",
    "보면", "되는", "하는", "있는", "없는", "같은", "위해", "통해", "대해", "대한",
    "경우", "정도", "이상", "이하", "이번", "오늘", "지금", "여러분", "우리가",
    "우리는", "그렇게", "조금", "일단", "음악", "웃음", "박수", "자막", "반드시",
    "특히", "먼저", "다시", "바로", "혹시", "아무리", "무조건",
}

# 자막에 흔히 붙는 종결형 어미. 이런 패턴으로 끝나는 단어는 동사/형용사 활용형이라
# (예: "있습니다", "기억해야합니다") 명사가 아니므로 라벨 후보에서 제외한다.
_PREDICATE_SUFFIX_RE = _re.compile(
    r"(습니다|ㅂ니다|니다|했다|았다|었다|한다|된다|됩니다|있다|없다|입니다"
    r"|해요|아요|어요|네요|거예요|예요)$"
)

# 자막 단어에 흔히 붙는 조사. 떼어내면 진짜 명사가 드러난다(예: "잔액을" -> "잔액").
_PARTICLE_SUFFIXES = [
    "으로는", "에서는", "에게서", "한테서", "이라고", "에서", "에게", "한테",
    "까지", "부터", "으로", "이나", "라도", "마저", "조차", "밖에", "처럼", "보다",
    "을", "를", "이", "가", "은", "는", "에", "로", "와", "과", "도", "만", "의",
]


def _strip_particle(token: str) -> str:
    for suf in _PARTICLE_SUFFIXES:
        if token.endswith(suf) and len(token) - len(suf) >= 2:
            return token[: -len(suf)]
    return token


def _extract_highlight(text: str, exclude: set[str]) -> str | None:
    """이 구간 자막 텍스트에서 그 구간만의 특징적인 단어를 뽑는다.

    같은 개념으로 묶인 구간이라도("보이스피싱"처럼 _RULES 키워드가 하나뿐인 개념은
    특히) 실제 자막 내용은 구간마다 다른데, 대표 키워드를 매치된 규칙 중 가장 긴 것
    하나로만 고르면 같은 개념의 모든 구간이 똑같은 라벨("보이스피싱 핵심 포인트")로
    보이는 문제가 있었다. 그래서 매치된 개념 키워드(exclude)와 흔한 필러/일반어,
    동사·형용사 활용형을 뺀 뒤, 조사를 떼어내고 남는 단어 중 가장 자주(같으면 더
    길게) 나온 것을 그 구간의 "내용"으로 삼는다 — 형태소 분석기 없이 쓰는 간단한
    휴리스틱이라 완벽하진 않지만, 자막 그대로의 문장을 보여주는 것보다는 구간을
    구분하는 짧은 라벨로 충분하다.
    """
    cleaned = _re.sub(r"\[[^\]]*\]", " ", text)  # [음악], [웃음] 같은 자동 자막 태그 제거
    raw_tokens = _re.findall(r"[가-힣]{2,}", cleaned)
    counts: dict[str, int] = {}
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


def classify_script_chunk(text: str, min_score: int = 2) -> tuple[str, int, str] | None:
    """영상 자막 구간 텍스트 -> (매크로 개념 key, 매치 점수, 대표 라벨). 매치 없으면 None.

    weakness 문자열과 달리 영상 자막은 길고 구어체라 한 구간에 여러 개념의 키워드가
    섞여 들어오므로, classify_weakness처럼 "첫 매치 우선"이 아니라 점수 기반으로
    가장 관련 있는 개념을 고른다. _RULES 매치는 가중치 2, 개념 이름 토큰 매치는
    가중치 1 — _RULES가 더 구체적인 규칙이라 더 신뢰한다.

    라벨은 화면에 "OOO 핵심 포인트"처럼 보여주는 짧은 제목이다. 매치된 개념
    키워드만으로는 같은 개념의 모든 구간이 똑같아지므로, 먼저 _extract_highlight로
    그 구간 자막 자체에서 특징적인 단어를 찾고, 그게 없을 때만(너무 짧은 구간 등)
    매치된 키워드로 대체한다.
    """
    compact_text = _compact(text)
    scores: dict[str, int] = {}
    matched_terms: dict[str, list[str]] = {}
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
