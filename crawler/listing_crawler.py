from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from bs4 import BeautifulSoup
from urllib.parse import urljoin
from pathlib import Path
import pandas as pd

# 1. 브라우저 실행
driver = webdriver.Chrome()

try:
    # 2. 채용공고 검색 결과 페이지 접속
    url = "https://www.saramin.co.kr/zf_user/search/recruit?searchType=search&searchword=%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%97%94%EC%A7%80%EB%8B%88%EC%96%B4&company_cd=0%2C1%2C2%2C3%2C4%2C5%2C6%2C7%2C9%2C10&loc_mcd=108000%2C101000%2C102000&cat_kewd=83&panel_type=&search_optional_item=y&search_done=y&panel_count=y&preview=y&recruitPage=1&recruitSort=relation&recruitPageCount=40&inner_com_type=&show_applied=&quick_apply=&except_read=&ai_head_hunting=&has_pay="
    driver.get(url)
    
    # 3. 채용공고가 나타날 때까지 대기
    wait = WebDriverWait(driver, 15)
    
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".item_recruit")
        )
    )
    
    # 4. HTML 가져오기
    html = driver.page_source
    
    # 5. BeautifulSoup 파싱
    soup = BeautifulSoup(html, "html.parser")
    
    # 6. 채용공고 전체 선택
    job_list = soup.select(".item_recruit")
    
    data = []
    
    # 7. 공고별 데이터 추출
    for job in job_list:
        
        title_tag = job.select_one(".job_tit a")
        company_tag = job.select_one(".corp_name a")
        condition_tags = job.select(".job_condition > span")

        title = (
            title_tag.get_text(strip=True)
            if title_tag else None
        )

        company = (
            company_tag.get_text(strip=True)
            if company_tag else None
        )

        job_url = (
            urljoin("https://www.saramin.co.kr", title_tag["href"])
            if title_tag and title_tag.get("href") else None
        )

        location = (
            condition_tags[0].get_text(" ", strip=True)
            if len(condition_tags) > 0 else None
        )

        career = (
            condition_tags[1].get_text(strip=True)
            if len(condition_tags) > 1 else None
        )

        education = (
            condition_tags[2].get_text(strip=True)
            if len(condition_tags) > 2 else None
        )

        employment_type = (
            condition_tags[3].get_text(strip=True)
            if len(condition_tags) > 3 else None
        )

        # 기술 및 직무 태그
        sector_tags = job.select(".job_sector a")

        skills = [
            tag.get_text(strip=True)
            for tag in sector_tags
            if tag.get_text(strip=True)
        ]

        # 마감일
        date_tag = job.select_one(".job_date .date")

        deadline = (
            date_tag.get_text(strip=True)
            if date_tag else None
        )

        # 공고 ID
        job_id = job.get("value")

        data.append({
            "job_id": job_id,
            "title": title,
            "company": company,
            "location": location,
            "career": career,
            "education": education,
            "employment_type": employment_type,
            "skills": ", ".join(skills),
            "deadline": deadline,
            "url": job_url
        })

    # 8. DataFrame 생성
    df = pd.DataFrame(data)
    
    # 9. 중복 제거
    df = df.drop_duplicates(subset=["job_id"])
    
    # 10. CSV 저장
    Path("data").mkdir(exist_ok=True)
    
    # 신입 또는 경력 무관 공고만 필터링
    target_career = ["신입", "경력 1~3년", "경력 2~10년", "경력 1년↑", "경력2년↑", "신입·경력", "경력무관",]

    df = df[df["career"].isin(target_career)]

    print(f"필터링 후 수집 건수: {len(df)}건")
    print(df["career"].value_counts())

    df.to_csv(
        "data/jobs.csv",
        index=False,
        encoding="utf-8-sig"
    )
    
    print(f"수집 완료: {len(df)}건")
    print(df.head())
    
finally:
    driver.quit()
