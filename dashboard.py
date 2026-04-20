import sqlite3
import pandas as pd
import streamlit as st

# ==========================================
# 1. 데이터 불러오기 함수 (DB 연동)
# ==========================================
@st.cache_data  # 데이터를 캐싱하여 화면이 새로고침될 때마다 DB를 다시 읽지 않도록 최적화
def load_data():
    # v5에서 만든 데이터베이스 파일 연결
    conn = sqlite3.connect("social_monitor_v5.db")
    
    # 원문 테이블(raw_posts)과 분석 테이블(analyzed_posts)을 합쳐서 가져오는 SQL 명령어
    query = """
        SELECT r.created_at, r.source_platform, r.content, 
               a.sentiment_label, a.issue_category, a.risk_score, a.action_recommendation
        FROM raw_posts r
        JOIN analyzed_posts a ON r.post_id = a.post_id
        ORDER BY r.created_at DESC
    """
    
    # SQL 결과를 판다스(Pandas) 데이터프레임(표 형태)으로 읽어오기
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# ==========================================
# 2. 웹 대시보드 화면 구성
# ==========================================
# 페이지 기본 설정
st.set_page_config(page_title="GC 평판 모니터링", page_icon="📊", layout="wide")

st.title("📊 GC(녹십자) 소셜 모니터링 대시보드")
st.write("수집된 데이터를 실시간으로 시각화하여 브랜드 평판을 파악합니다.")

# DB에서 데이터 가져오기
df = load_data()

# 데이터가 없을 경우의 처리
if df.empty:
    st.warning("아직 수집된 데이터가 없습니다. 먼저 수집기 파이썬 파일을 실행해 주세요!")
else:
    # ----------------------------------------
    # 📈 핵심 지표 요약 (Metrics)
    # ----------------------------------------
    st.subheader("💡 핵심 지표 요약")
    col1, col2, col3 = st.columns(3) # 화면을 3개의 열로 나눔
    
    col1.metric("총 수집 건수", f"{len(df)} 건")
    
    # 감성 분석 결과 갯수 계산
    sentiment_counts = df['sentiment_label'].value_counts()
    positive_count = sentiment_counts.get("긍정", 0)
    negative_count = sentiment_counts.get("부정", 0)
    
    col2.metric("😊 긍정 언급", f"{positive_count} 건")
    col3.metric("⚠️ 부정 언급", f"{negative_count} 건")

    st.divider() # 화면 구분선

    # ----------------------------------------
    # 📊 시각화 차트 영역
    # ----------------------------------------
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader("😊 감성 분포")
        # 감성 라벨별 카운트를 막대 그래프로 표시
        st.bar_chart(sentiment_counts, color="#4CAF50") 

    with col_chart2:
        st.subheader("📌 이슈 카테고리 분포")
        # 카테고리별 카운트를 막대 그래프로 표시
        issue_counts = df['issue_category'].value_counts()
        st.bar_chart(issue_counts, color="#2196F3")

    st.divider()

    # ----------------------------------------
    # 📝 상세 데이터 표 (Table)
    # ----------------------------------------
    st.subheader("📝 상세 수집 및 분석 데이터")
    # 화면에 보여줄 때 보기 편하도록 컬럼 순서 조정
    display_df = df[['created_at', 'sentiment_label', 'risk_score', 'issue_category', 'content', 'action_recommendation']]
    
    # 데이터프레임을 인터랙티브한 표 형태로 출력 (클릭 정렬 가능)
    st.dataframe(display_df, use_container_width=True)
