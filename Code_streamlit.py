import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys


# -----------------------------------
# 사람인 크롤링 함수
# -----------------------------------
def crawl_saramin():

    driver = webdriver.Chrome()

    driver.get("https://www.saramin.co.kr/")
    time.sleep(3)

    
    driver.find_element(By.ID, "btn_search").click()
    time.sleep(2)

    
    search_box = driver.find_element(By.ID, "ipt_keyword_recruit")

    search_box.click()
    time.sleep(1)

    search_box.clear()
    search_box.send_keys("데이터분석")

    search_btn = driver.find_element(By.ID, "btn_search_recruit")
    search_btn.click()

    time.sleep(3)

    data = []

    items = driver.find_elements(By.CSS_SELECTOR, "div.item_recruit")

    for item in items:

        try:
            company = item.find_element(
                By.CSS_SELECTOR,
                "div.area_corp strong a"
            ).text
        except:
            company = None

        try:
            title = item.find_element(
                By.CSS_SELECTOR,
                "div.area_job a"
            ).text
        except:
            title = None

        try:
            link = item.find_element(
                By.CSS_SELECTOR,
                "div.area_job a"
            ).get_attribute("href")
        except:
            link = None

        try:
            detail = item.find_element(
                By.CSS_SELECTOR,
                "div.area_job div.job_condition"
            ).text
        except:
            detail = None

        data.append({
            "Site": "Saramin",
            "Col_Company": company,
            "Col_Recruit": title,
            "Col_detail": detail,
            "Col_url": link
        })

    driver.quit()

    return pd.DataFrame(data)


# -----------------------------------
# 잡코리아 크롤링 함수
# -----------------------------------
def crawl_jobkorea():

    driver = webdriver.Chrome()

    # 메인 페이지 접속
    driver.get("https://www.jobkorea.co.kr/")
    time.sleep(3)

    # 팝업 닫기
    try:
        close_btn = driver.find_element(
            By.CSS_SELECTOR,
            "button[aria-label='닫기']"
        )
        close_btn.click()
    except:
        pass

    time.sleep(1)

    # 검색
    search_box = driver.find_element(By.CSS_SELECTOR, "input")

    search_box.send_keys("데이터분석")
    search_box.send_keys(Keys.RETURN)

    time.sleep(5)

    data = []

    items = driver.find_elements(
        By.CSS_SELECTOR,
        "div.w-full.rounded-2xl"
    )

    for item in items:

        try:
            company = item.find_element(
                By.CSS_SELECTOR,
                "span a"
            ).text
        except:
            company = None

        try:
            title = item.find_element(
                By.CSS_SELECTOR,
                "span.truncate"
            ).text
        except:
            title = None

        try:
            link = item.find_element(
                By.CSS_SELECTOR,
                "a"
            ).get_attribute("href")
        except:
            link = None

        try:
            detail = item.find_element(
                By.CSS_SELECTOR,
                "div.flex.flex-col.gap-\\[10px\\]"
            ).text
        except:
            detail = None

        if not title:
            continue

        data.append({
            "Site": "Jobkorea",
            "Col_Company": company,
            "Col_Recruit": title,
            "Col_detail": detail,
            "Col_url": link
        })

    driver.quit()

    return pd.DataFrame(data)


# -----------------------------------
# Streamlit 화면
# -----------------------------------

st.title("Title")

if st.button("Recruit Searching"):

    with st.spinner("채용 공고 수집 중입니다..."):

        # 크롤링 실행
        df_saramin = crawl_saramin()
        df_jobkorea = crawl_jobkorea()

        # 데이터 합치기
        df = pd.concat(
            [df_jobkorea, df_saramin],
            ignore_index=True
        )

    # 전체 데이터 출력
    st.dataframe(df)

    # 사이트별 개수 계산
    count_df = (
        df["Site"]
        .value_counts()
        .reset_index()
    )

    # 컬럼명 수정
    count_df.columns = ["Site", "Count"]

    # 비율 계산
    count_df["Ratio"] = round(
        count_df["Count"] / count_df["Count"].sum() * 100,
        2
    )

    # 비율 테이블 출력
    st.dataframe(count_df)

    # 파이차트 제목
    st.subheader("Recruitment Ratio")

    # 파이차트
    fig, ax = plt.subplots(figsize=(5, 5))

    ax.pie(
        count_df["Ratio"],
        autopct='%1.1f%%'
    )

    ax.legend(count_df["Site"])

    st.pyplot(fig)