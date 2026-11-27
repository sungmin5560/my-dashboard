import streamlit as st  # 웹 대시보드 화면을 만드는 라이브러리
import pandas as pd  # 표 형태 데이터를 다루는 라이브러리

# 페이지 기본 설정: 브라우저 탭 제목과 넓은 화면 배치
st.set_page_config(page_title="매출 대시보드", layout="wide")


@st.cache_data  # 같은 파일을 매번 다시 읽지 않도록 결과를 저장해 둠
def load_data():
    # utf-8-sig: 파일 맨 앞의 BOM(보이지 않는 문자)을 자동으로 제거
    df = pd.read_csv("sales_sample.csv", encoding="utf-8-sig")
    df["date"] = pd.to_datetime(df["date"])  # 글자로 된 날짜를 진짜 날짜 형식으로 변환
    return df


df = load_data()

# ---------------- 왼쪽 사이드바: 필터 ----------------
st.sidebar.header("필터")

# 지역 선택: 여러 지역을 고를 수 있고, 처음엔 전체가 선택된 상태
regions = sorted(df["region"].unique())
selected_regions = st.sidebar.multiselect("지역", regions, default=regions)

# 기간 선택: 데이터의 처음 날짜 ~ 마지막 날짜 범위 안에서 고름
min_date = df["date"].min().date()
max_date = df["date"].max().date()
period = st.sidebar.date_input(
    "기간",
    value=(min_date, max_date),  # 처음엔 전체 기간
    min_value=min_date,
    max_value=max_date,
)

# 달력에서 시작일만 누른 상태면 값이 1개뿐이므로, 그때는 시작일 하루로 처리
if len(period) == 2:
    start_date, end_date = period
else:
    start_date = end_date = period[0]

# 선택한 지역과 기간에 맞는 행만 남기기
filtered = df[
    df["region"].isin(selected_regions)
    & (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
]

# ---------------- 제목 ----------------
st.title("📊 매출 대시보드")
st.caption(f"기간: {start_date} ~ {end_date} · 지역: {', '.join(selected_regions) or '없음'}")

# 조건에 맞는 데이터가 없으면 안내 문구만 보여 주고 멈춤
if filtered.empty:
    st.warning("선택한 조건에 맞는 데이터가 없습니다. 지역이나 기간을 다시 골라 주세요.")
    st.stop()

# ---------------- 위: 핵심 지표 ----------------
col1, col2 = st.columns(2)  # 화면을 2칸으로 나눔
col1.metric("총 매출", f"{filtered['sales'].sum():,.0f}원")  # 천 단위 쉼표 표시
col2.metric("주문 건수", f"{len(filtered):,}건")  # 행 1개 = 주문 1건

# ---------------- 가운데: 월별 매출 그래프 ----------------
st.subheader("월별 매출")
monthly = (
    filtered.groupby(filtered["date"].dt.strftime("%Y-%m"))["sales"]  # '2026-01' 같은 월 단위로 묶기
    .sum()
    .rename("매출(원)")
)
monthly.index.name = "월"
st.bar_chart(monthly)  # 월별 합계를 막대그래프로 표시

# ---------------- 아래: 상세 표 ----------------
st.subheader("상세 데이터")
table = filtered.sort_values("date").copy()  # 날짜 순으로 정렬
table["date"] = table["date"].dt.strftime("%Y-%m-%d")  # 시간 없이 날짜만 보이게
table = table.rename(
    columns={"date": "날짜", "region": "지역", "category": "카테고리", "sales": "매출(원)", "quantity": "수량"}
)
st.dataframe(table, hide_index=True, use_container_width=True)  # 표를 화면 너비에 맞춰 표시
