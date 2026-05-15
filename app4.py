import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="스마트 토양 연구소",
    page_icon="🌱",
    layout="wide"
)

# =========================
# 귀여운 앱 디자인
# =========================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #dff8ff 0%, #f8fff0 45%, #fff9e8 100%);
}

.main-title {
    background: linear-gradient(135deg, #5ecfff, #7ee7b8);
    color: white;
    padding: 30px;
    border-radius: 32px;
    text-align: center;
    box-shadow: 0 10px 20px rgba(0,0,0,0.13);
    border: 5px solid #ffffff;
    margin-bottom: 18px;
}

.quest-box {
    background: #fffef5;
    border: 3px dashed #ffd166;
    border-radius: 26px;
    padding: 22px;
    box-shadow: 0 6px 12px rgba(0,0,0,0.08);
    margin-bottom: 20px;
}

.card {
    background: white;
    border-radius: 24px;
    padding: 20px;
    border: 3px solid #d6f5e5;
    box-shadow: 0 6px 12px rgba(0,0,0,0.08);
    margin-bottom: 15px;
}

.result-good {
    background: #eaffef;
    border: 3px solid #57cc99;
    border-radius: 20px;
    padding: 16px;
    font-weight: 600;
}

.result-bad {
    background: #fff0f0;
    border: 3px solid #ff6b6b;
    border-radius: 20px;
    padding: 16px;
    font-weight: 600;
}

.result-mid {
    background: #fff8e8;
    border: 3px solid #ffb703;
    border-radius: 20px;
    padding: 16px;
    font-weight: 600;
}

.badge {
    display: inline-block;
    background: linear-gradient(135deg, #74c0fc, #4dabf7);
    color: white;
    padding: 8px 14px;
    border-radius: 999px;
    font-weight: bold;
    margin: 5px;
    box-shadow: 0 3px 6px rgba(0,0,0,0.1);
}

.tip-box {
    background: #ffffff;
    border-left: 8px solid #7ee7b8;
    border-radius: 18px;
    padding: 16px;
    margin: 12px 0px;
    box-shadow: 0 4px 10px rgba(0,0,0,0.07);
}

.small-note {
    color: #4a5568;
    font-size: 0.92rem;
}
</style>
""", unsafe_allow_html=True)

# =========================
# 작물 데이터
# =========================

CROPS = {
    "상추": {"emoji": "🥬", "ph": (6.0, 7.0), "moisture": (50, 75), "temp": (15, 25), "desc": "수분 유지가 중요하고 비교적 재배가 쉬운 잎채소입니다."},
    "토마토": {"emoji": "🍅", "ph": (6.0, 6.8), "moisture": (45, 70), "temp": (20, 30), "desc": "배수와 pH 관리가 중요한 열매채소입니다."},
    "고추": {"emoji": "🌶️", "ph": (6.0, 6.8), "moisture": (40, 65), "temp": (22, 30), "desc": "과습에 약해 배수와 온도 관리가 중요합니다."},
    "감자": {"emoji": "🥔", "ph": (5.0, 6.0), "moisture": (40, 65), "temp": (15, 23), "desc": "약산성 토양에서도 비교적 잘 자랍니다."},
    "딸기": {"emoji": "🍓", "ph": (5.5, 6.5), "moisture": (50, 75), "temp": (15, 25), "desc": "약산성 토양과 적절한 수분 유지가 중요합니다."},
    "블루베리": {"emoji": "🫐", "ph": (4.5, 5.5), "moisture": (45, 70), "temp": (15, 25), "desc": "산성 토양을 선호하므로 과도한 중화는 피해야 합니다."},
    "당근": {"emoji": "🥕", "ph": (6.0, 7.0), "moisture": (40, 65), "temp": (16, 24), "desc": "배수가 잘 되는 토양에서 뿌리 발달이 좋습니다."},
    "오이": {"emoji": "🥒", "ph": (6.0, 7.0), "moisture": (55, 80), "temp": (22, 30), "desc": "수분 요구량이 높은 작물입니다."},
    "바질": {"emoji": "🌿", "ph": (6.0, 7.5), "moisture": (45, 70), "temp": (20, 30), "desc": "따뜻한 환경과 적절한 수분을 좋아합니다."},
}

# =========================
# 폐자원 데이터
# =========================

WASTE_DATA = {
    "달걀껍데기": {
        "emoji": "🥚", "role": "pH 상승", "component": "탄산칼슘(CaCO₃)",
        "effect": "산성 토양 중화, 칼슘 공급", "speed": "느림",
        "ph_power": 0.35, "moisture_power": 0.05,
        "warning": "효과가 느려 장기 관리에 적합합니다.",
        "reaction": "CaCO₃ + 2H⁺ → Ca²⁺ + CO₂ + H₂O"
    },
    "조개껍데기/굴껍데기": {
        "emoji": "🦪", "role": "pH 장기 안정화", "component": "탄산칼슘(CaCO₃)",
        "effect": "지속적인 산성 완화, 칼슘 공급", "speed": "느림",
        "ph_power": 0.30, "moisture_power": 0.03,
        "warning": "구하기 어려울 수 있으나 지속성이 큽니다.",
        "reaction": "탄산칼슘 기반 산성 중화 반응"
    },
    "목재 재": {
        "emoji": "🪵", "role": "pH 빠른 상승", "component": "칼륨, 칼슘 화합물",
        "effect": "산성 토양을 빠르게 중화", "speed": "빠름",
        "ph_power": 0.65, "moisture_power": -0.05,
        "warning": "과량 사용 시 강한 알칼리화 위험이 있으므로 소량만 사용해야 합니다.",
        "reaction": "알칼리성 무기물에 의한 H⁺ 농도 감소"
    },
    "커피 찌꺼기": {
        "emoji": "☕", "role": "보수력 증가", "component": "유기물",
        "effect": "토양 구조 개선, 수분 유지력 증가, 유기물 공급", "speed": "중간",
        "ph_power": -0.12, "moisture_power": 0.45,
        "warning": "단독 과다 사용 시 산성화 가능성이 있어 달걀껍데기와 조합이 좋습니다.",
        "reaction": "유기물 증가에 따른 보수력 및 토양 구조 개선"
    },
    "바나나 껍질 퇴비": {
        "emoji": "🍌", "role": "영양분 공급", "component": "칼륨, 유기물",
        "effect": "칼륨 공급, 유기물 증가, 장기적 토양 체질 개선", "speed": "느림",
        "ph_power": -0.05, "moisture_power": 0.25,
        "warning": "직접 투입보다 말리거나 퇴비화 후 사용하는 것이 좋습니다.",
        "reaction": "유기물 분해를 통한 영양분 공급"
    },
    "찻잎/차 찌꺼기": {
        "emoji": "🍵", "role": "보수력 보조", "component": "유기물",
        "effect": "유기물 추가, 수분 보유 보조", "speed": "중간",
        "ph_power": -0.08, "moisture_power": 0.22,
        "warning": "산성 경향이 있을 수 있어 산성 토양에는 과량 사용을 피합니다.",
        "reaction": "유기물 기반 토양 구조 개선"
    },
    "폐종이 펄프": {
        "emoji": "📄", "role": "수분 저장", "component": "셀룰로오스",
        "effect": "물 흡수, 보수력 증가", "speed": "느림",
        "ph_power": 0.02, "moisture_power": 0.35,
        "warning": "분해 속도가 느리므로 잘게 분쇄해 소량 혼합합니다.",
        "reaction": "셀룰로오스 섬유의 물리적 수분 저장"
    },
    "코코넛 껍질 섬유": {
        "emoji": "🥥", "role": "보수력/통기성 개선", "component": "식물성 섬유",
        "effect": "수분 보유력 증가, 통기성 개선", "speed": "중간",
        "ph_power": 0.00, "moisture_power": 0.50,
        "warning": "화분용 토양 개량에는 좋지만 구하기 번거로울 수 있습니다.",
        "reaction": "섬유 구조에 의한 수분 저장 및 공극 개선"
    },
}

# =========================
# 복합소재 조합
# =========================

COMPOSITES = {
    "조합 A": {
        "name": "달걀껍데기 + 커피 찌꺼기",
        "emoji": "🥚☕",
        "ratio": "흙 70% + 커피 찌꺼기 20% + 달걀껍데기 분말 10%",
        "purpose": "pH 상승 + 보수력 증가 + 유기물 공급",
        "why": "산성 토양을 중화하면서 수분 저장 능력까지 높일 수 있는 복합소재형 조합입니다."
    },
    "조합 B": {
        "name": "달걀껍데기 + 폐종이 펄프",
        "emoji": "🥚📄",
        "ratio": "흙 80% + 폐종이 펄프 10% + 달걀껍데기 분말 10%",
        "purpose": "pH 중화 + 수분 저장",
        "why": "저비용으로 산성도와 보수력을 동시에 개선할 수 있습니다."
    },
    "조합 C": {
        "name": "목재 재 + 커피 찌꺼기",
        "emoji": "🪵☕",
        "ratio": "흙 80% + 커피 찌꺼기 15% + 목재 재 5% 이하",
        "purpose": "빠른 pH 상승 + 보습",
        "why": "강한 산성 토양을 빠르게 중화할 수 있으나 목재 재는 반드시 소량만 사용해야 합니다."
    },
    "조합 D": {
        "name": "커피 찌꺼기 + 바나나 껍질 퇴비",
        "emoji": "☕🍌",
        "ratio": "흙 75% + 커피 찌꺼기 15% + 바나나 껍질 퇴비 10%",
        "purpose": "유기물 증가 + 영양분 공급 + 토양 체질 개선",
        "why": "pH가 크게 문제되지 않을 때 장기적인 토양 건강 개선에 적합합니다."
    },
}

# =========================
# 함수
# =========================

def center_value(r):
    return (r[0] + r[1]) / 2

def score_crop(crop, ph, moisture, temp):
    data = CROPS[crop]
    ph_score = max(0, 100 - abs(ph - center_value(data["ph"])) * 35)
    moisture_score = max(0, 100 - abs(moisture - center_value(data["moisture"])) * 2.2)
    temp_score = max(0, 100 - abs(temp - center_value(data["temp"])) * 4)
    return round(ph_score * 0.50 + moisture_score * 0.30 + temp_score * 0.20, 1)

def judge_crop(crop, ph, moisture, temp):
    data = CROPS[crop]
    ph_ok = data["ph"][0] <= ph <= data["ph"][1]
    moisture_ok = data["moisture"][0] <= moisture <= data["moisture"][1]
    temp_ok = data["temp"][0] <= temp <= data["temp"][1]

    if ph_ok and moisture_ok and temp_ok:
        return "적합", "현재 토양 조건은 선택 작물을 키우기에 적합합니다."
    elif ph_ok and (moisture_ok or temp_ok):
        return "부분 적합", "pH는 어느 정도 맞지만 수분 또는 온도 조건 조정이 필요합니다."
    else:
        return "부적합", "현재 토양 조건은 선택 작물을 키우기에 부족한 요소가 있습니다."

def ph_state(ph, target):
    if ph < target - 0.3:
        return "산성"
    elif ph > target + 0.3:
        return "알칼리성"
    return "적정"

def moisture_state(moisture, crop):
    low, high = CROPS[crop]["moisture"]
    if moisture < low:
        return "건조"
    elif moisture > high:
        return "과습"
    return "적정"

def recommend_materials(mode, ph_status, moisture_status):
    if mode == "긴급 처방 모드":
        if ph_status == "산성":
            return ["목재 재", "달걀껍데기"]
        if ph_status == "알칼리성":
            return ["커피 찌꺼기", "찻잎/차 찌꺼기"]
        if moisture_status == "건조":
            return ["폐종이 펄프", "코코넛 껍질 섬유"]
        return ["바나나 껍질 퇴비", "커피 찌꺼기"]

    if mode == "완만 관리 모드":
        if ph_status == "산성" and moisture_status == "건조":
            return ["달걀껍데기", "커피 찌꺼기"]
        if ph_status == "산성":
            return ["달걀껍데기", "조개껍데기/굴껍데기"]
        if moisture_status == "건조":
            return ["커피 찌꺼기", "코코넛 껍질 섬유"]
        return ["바나나 껍질 퇴비", "커피 찌꺼기"]

    if ph_status == "산성" and moisture_status == "건조":
        return ["달걀껍데기", "커피 찌꺼기", "바나나 껍질 퇴비"]
    if moisture_status == "건조":
        return ["커피 찌꺼기", "폐종이 펄프", "코코넛 껍질 섬유"]
    if moisture_status == "과습":
        return ["코코넛 껍질 섬유", "바나나 껍질 퇴비"]
    return ["커피 찌꺼기", "바나나 껍질 퇴비"]

def best_composite(ph_status, moisture_status, mode):
    if mode == "긴급 처방 모드" and ph_status == "산성":
        return "조합 C"
    if ph_status == "산성" and moisture_status == "건조":
        return "조합 A"
    if ph_status == "산성":
        return "조합 B"
    if moisture_status == "건조":
        return "조합 D"
    return "조합 D"

def calculate_amounts(crop, ph, moisture, area, mode, materials):
    target_ph = center_value(CROPS[crop]["ph"])
    target_moisture = center_value(CROPS[crop]["moisture"])

    ph_gap = target_ph - ph
    moisture_gap = target_moisture - moisture

    rows = []
    for material in materials:
        data = WASTE_DATA[material]

        ph_need = abs(ph_gap) * 100 * area / max(abs(data["ph_power"]), 0.08)
        moisture_need = max(0, moisture_gap) * 8 * area / max(data["moisture_power"], 0.08)

        if data["role"].startswith("pH") or material in ["달걀껍데기", "목재 재", "조개껍데기/굴껍데기"]:
            estimate = ph_need
        elif "보수력" in data["role"] or "수분" in data["role"]:
            estimate = moisture_need
        else:
            estimate = ph_need * 0.3 + moisture_need * 0.7

        if mode == "긴급 처방 모드":
            estimate *= 0.75
        elif mode == "토양 체질 개선":
            estimate *= 1.15

        rows.append({
            "폐자원": f"{data['emoji']} {material}",
            "역할": data["role"],
            "주요 성분": data["component"],
            "예상 투입량": f"{round(estimate, 1)} g",
            "속도": data["speed"],
            "효과": data["effect"],
        })

    return pd.DataFrame(rows)

def predict_change(crop, ph, moisture, mode):
    target_ph = center_value(CROPS[crop]["ph"])
    target_moisture = center_value(CROPS[crop]["moisture"])

    speed = {
        "긴급 처방 모드": 0.65,
        "완만 관리 모드": 0.38,
        "토양 체질 개선": 0.25,
    }[mode]

    days = np.arange(0, 8)
    predicted_ph = ph + (target_ph - ph) * (1 - np.exp(-speed * days))
    predicted_moisture = moisture + (target_moisture - moisture) * (1 - np.exp(-(speed * 0.8) * days))

    return pd.DataFrame({
        "경과 일수": days,
        "예상 pH": np.round(predicted_ph, 2),
        "예상 보수력/수분(%)": np.round(predicted_moisture, 1),
    })

# =========================
# 앱 화면
# =========================

st.markdown("""
<div class="main-title">
<h1>🌱 스마트 토양 연구소 ♻️</h1>
<h3>폐자원으로 토양을 개선하고 작물 재배 환경을 분석하는 귀여운 농장 연구 앱</h3>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="quest-box">
<h3>📌 오늘의 토양 상태 확인</h3>
<p>
키우고 싶은 작물과 현재 토양 상태를 입력하면  
토양 pH, 보수력, 온도를 분석하여  
현재 환경에 적합한 작물과 폐자원 기반 개선 방법을 추천합니다.
</p>

<span class="badge">🥚 달걀껍데기</span>
<span class="badge">☕ 커피 찌꺼기</span>
<span class="badge">🍌 바나나 껍질</span>
<span class="badge">📄 폐종이</span>
<span class="badge">🪵 목재 재</span>
<span class="badge">🥥 코코넛 섬유</span>
</div>
""", unsafe_allow_html=True)

st.header("1. 키우고 싶은 작물과 토양 상태 입력")

col1, col2 = st.columns(2)

with col1:
    crop = st.selectbox(
        "키우고 싶은 작물",
        list(CROPS.keys()),
        format_func=lambda x: f"{CROPS[x]['emoji']} {x}"
    )
    area = st.number_input("텃밭 면적(㎡)", min_value=0.1, value=1.0, step=0.1)
    st.info(f"{CROPS[crop]['emoji']} {crop}: {CROPS[crop]['desc']}")

with col2:
    ph = st.slider("현재 토양 pH", 3.5, 8.5, 5.2, 0.1)
    moisture = st.slider("현재 토양 수분/보수력 지표(%)", 0, 100, 35)
    temp = st.slider("현재 온도(℃)", 0, 45, 24)

target_ph = center_value(CROPS[crop]["ph"])
target_moisture = center_value(CROPS[crop]["moisture"])
ph_status = ph_state(ph, target_ph)
moisture_status = moisture_state(moisture, crop)

st.divider()

st.header("2. 작물 재배 적합성 분석")

status, message = judge_crop(crop, ph, moisture, temp)
score = score_crop(crop, ph, moisture, temp)

c1, c2, c3, c4 = st.columns(4)
c1.metric("선택 작물", f"{CROPS[crop]['emoji']} {crop}")
c2.metric("적합성", status)
c3.metric("종합 점수", f"{score}점")
c4.metric("토양 상태", f"{ph_status} / {moisture_status}")

if status == "적합":
    st.markdown(f'<div class="result-good">✅ {message}</div>', unsafe_allow_html=True)
elif status == "부분 적합":
    st.markdown(f'<div class="result-mid">⚠️ {message}</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="result-bad">❌ {message}</div>', unsafe_allow_html=True)

rows = []
for item in CROPS:
    rows.append({
        "작물": f"{CROPS[item]['emoji']} {item}",
        "적정 pH": f"{CROPS[item]['ph'][0]}~{CROPS[item]['ph'][1]}",
        "적정 보수력": f"{CROPS[item]['moisture'][0]}~{CROPS[item]['moisture'][1]}%",
        "적정 온도": f"{CROPS[item]['temp'][0]}~{CROPS[item]['temp'][1]}℃",
        "추천 점수": score_crop(item, ph, moisture, temp),
    })

crop_df = pd.DataFrame(rows).sort_values("추천 점수", ascending=False)
best_crop = crop_df.iloc[0]["작물"]

st.subheader("🏆 현재 토양에 가장 적합한 작물")
st.success(f"현재 조건 기준 최상 추천 작물은 **{best_crop}** 입니다.")
st.dataframe(crop_df, use_container_width=True)

st.divider()

st.header("3. 폐자원 기반 토양 처방 추천")

if "show_prescription" not in st.session_state:
    st.session_state.show_prescription = False

if st.button("🌿 토양 처방 확인하기"):
    st.session_state.show_prescription = True

if st.session_state.show_prescription:
    st.subheader(f"🧪 {CROPS[crop]['emoji']} {crop} 재배를 위한 토양 처방")

    mode = st.radio(
        "처방 목적 선택",
        ["긴급 처방 모드", "완만 관리 모드", "토양 체질 개선"],
        format_func=lambda x: {
            "긴급 처방 모드": "🚨 긴급 처방 모드: 너무 산성이라 빠른 중화가 필요함",
            "완만 관리 모드": "🌿 완만 관리 모드: 장기적으로 안정적인 재배 토양 만들기",
            "토양 체질 개선": "🧪 토양 체질 개선: 영양분, 보수력, 공극 구조까지 개선",
        }[x],
        key="selected_mode"
    )

    st.info(f"현재 진단: pH는 **{ph_status}**, 보수력은 **{moisture_status}** 상태입니다.")

    materials = recommend_materials(mode, ph_status, moisture_status)
    prescription_df = calculate_amounts(crop, ph, moisture, area, mode, materials)

    st.subheader("♻️ 추천 폐자원")
    st.dataframe(prescription_df, use_container_width=True)

    composite_key = best_composite(ph_status, moisture_status, mode)
    composite = COMPOSITES[composite_key]

    st.subheader("⚗️ 추천 복합소재 조합")
    st.success(f"{composite['emoji']} **{composite_key}: {composite['name']}**")
    st.write(f"**추천 비율:** {composite['ratio']}")
    st.write(f"**목적:** {composite['purpose']}")
    st.write(f"**추천 이유:** {composite['why']}")

    st.subheader("📚 폐자원 정보")
    for material in materials:
        data = WASTE_DATA[material]
        with st.expander(f"{data['emoji']} {material} 자세히 보기"):
            st.write(f"**역할:** {data['role']}")
            st.write(f"**주요 성분:** {data['component']}")
            st.write(f"**효과:** {data['effect']}")
            st.write(f"**반응 속도:** {data['speed']}")
            st.write(f"**반응/원리:** {data['reaction']}")
            st.warning(data["warning"])

    st.subheader("📊 토양 변화 예측 그래프")
    predict_df = predict_change(crop, ph, moisture, mode)
    st.dataframe(predict_df, use_container_width=True)

    fig, ax = plt.subplots()
    ax.plot(predict_df["경과 일수"], predict_df["예상 pH"], marker="o", label="Predicted pH")
    ax.axhline(target_ph, linestyle="--", label="Target pH")
    ax.set_xlabel("Days")
    ax.set_ylabel("pH")
    ax.set_title("Predicted pH Change")
    ax.legend()
    st.pyplot(fig)

    fig2, ax2 = plt.subplots()
    ax2.plot(predict_df["경과 일수"], predict_df["예상 보수력/수분(%)"], marker="o", label="Predicted Moisture")
    ax2.axhline(target_moisture, linestyle="--", label="Target Moisture")
    ax2.set_xlabel("Days")
    ax2.set_ylabel("Moisture / Water Retention (%)")
    ax2.set_title("Predicted Water Retention Change")
    ax2.legend()
    st.pyplot(fig2)

