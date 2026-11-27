import pandas as pd  # 표 형태 데이터를 다루는 라이브러리

# CSV 파일 불러오기 (utf-8-sig: 파일 맨 앞의 보이지 않는 BOM 문자를 자동으로 제거)
df = pd.read_csv("sales_sample.csv", encoding="utf-8-sig")

# 1. 행·열 개수: df.shape는 (행 개수, 열 개수) 묶음
rows, cols = df.shape
print("=== 1. 행·열 개수 ===")
print(f"행: {rows}개, 열: {cols}개")

# 2. 열 이름과 자료형: object는 글자, int64는 정수, float64는 소수
print("\n=== 2. 열 이름과 자료형 ===")
print(df.dtypes)

# 3. 열마다 빈칸(값이 없는 칸) 개수: isna()로 빈칸을 찾고 sum()으로 개수를 셈
print("\n=== 3. 빈칸 개수 ===")
print(df.isna().sum())

# 4. 숫자 열 요약: 개수, 평균, 표준편차, 최솟값, 사분위수, 최댓값
print("\n=== 4. 숫자 열 요약 ===")
print(df.describe().round(1))  # 소수점 첫째 자리까지만 보이게 반올림


# 5. 조건으로 행 고르기: 서울 지역 + 매출 10만 원 이상
is_seoul = df["region"] == "서울"  # 지역이 '서울'인지 행마다 True/False로 표시
is_big = df["sales"] >= 100000  # 매출이 10만 원 이상인지 행마다 True/False로 표시
seoul_big = df[is_seoul & is_big]  # 두 조건이 모두 True인 행만 남김 (&는 '그리고')
print("\n=== 5. 서울 · 매출 10만 원 이상 주문 ===")
print(f"{len(seoul_big)}건")  # 남은 행 개수 = 주문 건수

# 6. 지역별 매출 합계를 큰 순서로
region_sales = df.groupby("region")["sales"].sum()  # 지역끼리 묶어서 매출을 더함
region_sales = region_sales.sort_values(ascending=False)  # ascending=False: 큰 값부터 정렬
print("\n=== 6. 지역별 매출 합계 (큰 순서) ===")
for region, total in region_sales.items():  # 지역 이름과 합계를 하나씩 꺼내 출력
    print(f"{region}: {total:,}원")  # :, 는 천 단위 쉼표

# 7. 부산 지역 매출 합계: 부산 행만 고른 뒤 sales 열을 더함
print("\n=== 7. 부산 매출 합계 ===")
print(df[df["region"] == "부산"]["sales"].sum())

# 8. 카테고리별 평균 매출(주문 1건당)을 큰 순서로
print("\n=== 8. 카테고리별 평균 매출 (큰 순서) ===")
print(df.groupby("category")["sales"].mean().sort_values(ascending=False))

# 9. 3월 + 매출 20만 원 이상 주문 건수
df["date"] = pd.to_datetime(df["date"])  # 글자로 된 날짜를 진짜 날짜로 변환해야 .dt.month를 쓸 수 있음
print("\n=== 9. 3월 · 매출 20만 원 이상 주문 ===")
print(len(df[(df["date"].dt.month == 3) & (df["sales"] >= 200000)]))
