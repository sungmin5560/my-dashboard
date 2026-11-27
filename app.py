import streamlit as st  # 웹 화면을 만드는 라이브러리
import pandas as pd  # 표 형태 데이터를 다루는 라이브러리

# 페이지 기본 설정: 브라우저 탭 제목과 넓은 화면 배치
st.set_page_config(page_title="매출 현황", layout="wide")


# ---------------- 데이터 불러오기 ----------------
@st.cache_data  # 처음 한 번만 파일을 읽고, 그 뒤엔 저장해 둔 결과를 재사용 (조건을 바꿔도 다시 읽지 않음)
def load_data():
    df = pd.read_csv(
        "sales_sample.csv",
        encoding="utf-8-sig",  # 파일 맨 앞의 보이지 않는 BOM 문자를 자동으로 제거
        parse_dates=["date"],  # date 열을 글자가 아닌 날짜로 읽음
    )
    return df


df = load_data()  # 불러온 표를 df라는 이름에 저장

# ---------------- 제목과 캡션 ----------------
st.title("영업팀 지역별 매출 현황")  # 화면 맨 위 큰 제목
st.caption("영업팀장이 지역과 기간을 고르면 월별 매출 추이와 지역별 실적을 볼 수 있는 화면 · 데이터 기준: 2026년 1~10월")  # 제목 아래 작은 회색 설명 글

# ---------------- 왼쪽 사이드바 ----------------
st.sidebar.header("조건 선택")  # 사이드바 소제목

# 1) 지역: 여러 개 선택 가능, 처음엔 전체 지역이 선택된 상태
regions = sorted(df["region"].unique())  # 데이터에 있는 지역 이름을 가나다순으로
selected_regions = st.sidebar.multiselect("지역", regions, default=regions)

# 2) 카테고리: 드롭다운에서 하나만 선택, 맨 앞에 '전체'를 넣어 둠
categories = ["전체"] + sorted(df["category"].unique())
selected_category = st.sidebar.selectbox("카테고리", categories)

# 3) 기간: 시작일과 끝날을 고르는 슬라이더 (손잡이 2개)
min_date = df["date"].min().date()  # 데이터의 첫 날짜
max_date = df["date"].max().date()  # 데이터의 마지막 날짜
start_date, end_date = st.sidebar.slider(
    "기간",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),  # 처음엔 전체 기간
    format="YYYY-MM-DD",  # 슬라이더 위 날짜 표시 형식
)

# ---------------- 조건으로 데이터 거르기 → filtered ----------------
is_region = df["region"].isin(selected_regions)  # 고른 지역 목록 안에 있는지 (True/False)
if selected_category == "전체":
    is_category = pd.Series(True, index=df.index)  # '전체'면 모든 행을 통과시킴
else:
    is_category = df["category"] == selected_category  # 고른 카테고리와 같은지
is_period = (df["date"].dt.date >= start_date) & (df["date"].dt.date <= end_date)  # 기간 안에 있는지
filtered = df[is_region & is_category & is_period]  # 세 조건을 모두 만족하는 행만 남김

# 필터 아래에 몇 건이 남았는지 표시
st.sidebar.write(f"선택 조건: {len(filtered):,}건 / 전체 {len(df):,}건")

# ---------------- 본문: 탭 두 개 ----------------
tab_summary, tab_detail = st.tabs(["요약", "상세 데이터"])  # 탭 이름 목록 → 탭 2개 생성

# 조건에 맞는 데이터가 하나도 없으면 안내만 보여 주고 아래 코드는 실행하지 않음 (0으로 나누기 오류 방지)
if filtered.empty:
    st.warning("선택한 조건에 맞는 데이터가 없습니다. 사이드바에서 조건을 바꿔 주세요.")
    st.stop()

with tab_summary:  # '요약' 탭 안에 들어갈 내용
    # 핵심 숫자 3개 계산
    total_sales = filtered["sales"].sum()  # 총 매출: sales 열을 모두 더함
    order_count = len(filtered)  # 주문 건수: 행 1개 = 주문 1건
    avg_order = total_sales / order_count  # 평균 주문액: 총 매출 ÷ 주문 건수

    # 화면을 가로로 3칸 나누고, 칸마다 숫자 하나씩 표시
    col1, col2, col3 = st.columns(3)
    col1.metric("총 매출", f"{total_sales:,}원")  # :, 는 천 단위 쉼표
    col2.metric("주문 건수", f"{order_count:,}건")
    col3.metric("평균 주문액", f"{avg_order:,.0f}원")  # :,.0f 는 쉼표 + 소수점 없이 반올림

    # ----- 월별 매출 추이: 선 그래프 -----
    st.subheader("월별 매출 추이")  # 그래프 소제목
    monthly = filtered.groupby(filtered["date"].dt.strftime("%Y-%m"))["sales"].sum()  # '2026-01' 같은 월 단위로 묶어 매출 합계
    # 주문이 없는 달은 위 결과에서 아예 빠지므로, 고른 기간의 모든 달 목록을 만들어 빈 달은 0원으로 채움
    all_months = pd.period_range(start_date, end_date, freq="M").strftime("%Y-%m")  # 시작 달 ~ 끝 달 ('2026-01', '2026-02', ...)
    monthly = monthly.reindex(all_months, fill_value=0)  # 목록 순서대로 다시 정렬, 없는 달은 0
    st.line_chart(monthly, x_label="월", y_label="매출(원)")  # 월 순서대로 선으로 연결

    # ----- 지역별 매출: 큰 순서 막대 그래프 -----
    st.subheader("지역별 매출")  # 그래프 소제목
    region_sales = filtered.groupby("region")["sales"].sum().sort_values(ascending=False)  # 지역별 합계를 큰 순서로 정렬
    # 막대 그래프는 이름의 가나다순으로 막대를 놓기 때문에, 이름 앞에 순위를 붙여 큰 순서가 유지되게 함
    region_sales.index = [f"{rank}위 {name}" for rank, name in enumerate(region_sales.index, start=1)]
    st.bar_chart(region_sales, x_label="지역", y_label="매출(원)")

with tab_detail:  # '상세 데이터' 탭 안에 들어갈 내용
    st.dataframe(
        filtered,  # 조건으로 걸러낸 데이터
        use_container_width=True,  # 표 너비를 화면 폭에 맞춤
        hide_index=True,  # 맨 왼쪽 행 번호(0, 1, 2, ...)를 숨김
        column_config={"date": st.column_config.DateColumn(format="YYYY-MM-DD")},  # 날짜만 보이고 시간(00:00:00)은 안 보이게
    )

