import requests
from bs4 import BeautifulSoup
import json
import csv
import time

BASE_LISTING_URL = "https://www.ambitionbox.com/list-of-companies?page={}"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def clean_html_text(html_text):
    """Remove HTML tags and return readable text."""
    if not html_text:
        return "N/A"

    soup = BeautifulSoup(html_text, "html.parser")
    return soup.get_text(" ", strip=True)


def fetch_with_retry(session, url, retries=3):
    """Retry request if it fails due to network issues."""
    for attempt in range(retries):
        try:
            response = session.get(url, timeout=20)
            response.raise_for_status()
            return response
        except requests.RequestException:
            print(f"Retry {attempt + 1}/{retries} failed for {url}")
            time.sleep(2)

    return None


def get_company_urls(session):
    """
    Scrape exactly 10 companies from each of the first 5 pages
    for balanced sampling.
    """
    company_urls = []
    seen_urls = set()

    for page in range(1, 6):
        print(f"Scraping listing page {page}...")

        url = BASE_LISTING_URL.format(page)
        response = fetch_with_retry(session, url)

        if not response:
            print(f"Skipping listing page {page}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        company_cards = soup.find_all("div", class_="companyCardWrapper")

        for card in company_cards[:10]:
            url_tag = card.find("meta", itemprop="url")

            if url_tag:
                company_url = url_tag.get("content")

                # Prevent accidental duplicates
                if company_url and company_url not in seen_urls:
                    company_urls.append(company_url)
                    seen_urls.add(company_url)

        time.sleep(1)

    return company_urls


def extract_company_data(session, company_url):
    """Extract company details from the overview page."""
    response = fetch_with_retry(session, company_url)

    if not response:
        print(f"Skipping {company_url}")
        return None

    try:
        soup = BeautifulSoup(response.text, "html.parser")
        script_tag = soup.find("script", id="__NEXT_DATA__")

        if not script_tag:
            print(f"No structured data found for {company_url}")
            return None

        data = json.loads(script_tag.string)
        page_data = data["props"]["pageProps"]

        company_meta = page_data["companyMetaInformation"]
        ratings_data = page_data["aggregatedRatingsData"]["ratingDistribution"]["data"]
        ratings = ratings_data.get("ratings", {})

        industry_list = []

        for industry in company_meta.get("primaryIndustry", []):
            industry_list.append(industry["name"])

        for industry in company_meta.get("secondaryIndustry", []):
            industry_list.append(industry["name"])

        real_description = clean_html_text(company_meta.get("description"))

        return {
            "company_name": company_meta.get("shortName", "N/A"),
            "url": company_url,
            "overall_rating": round(company_meta.get("rating", 0), 1),
            "total_reviews": ratings_data.get("totalCount", "N/A"),
            "description": real_description if real_description else "N/A",
            "industry_tags": ", ".join(industry_list),
            "salary_rating": ratings.get("compensationBenefitsRating", "N/A"),
            "job_security": ratings.get("jobSecurityRating", "N/A"),
            "work_life_balance": ratings.get("workLifeRating", "N/A"),
            "company_culture": ratings.get("companyCultureRating", "N/A")
        }

    except Exception as e:
        print(f"Error parsing {company_url}: {e}")
        return None


def save_to_csv(data):
    """Save scraped data to CSV."""
    if not data:
        print("No data to save.")
        return

    with open("companies.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "company_name",
                "url",
                "overall_rating",
                "total_reviews",
                "description",
                "industry_tags",
                "salary_rating",
                "job_security",
                "work_life_balance",
                "company_culture"
            ]
        )

        writer.writeheader()
        writer.writerows(data)

    print(f"\nCSV created successfully with {len(data)} companies.")


def main():
    print("Starting scraper...\n")

    session = requests.Session()
    session.headers.update(HEADERS)

    company_urls = get_company_urls(session)

    print(f"\nCollected {len(company_urls)} company URLs")
    print("Scraping detailed company data...\n")

    all_companies_data = []

    for index, company_url in enumerate(company_urls, start=1):
        print(f"Scraping company {index}/{len(company_urls)}")

        company_data = extract_company_data(session, company_url)

        if company_data:
            all_companies_data.append(company_data)

        time.sleep(1)

    save_to_csv(all_companies_data)


if __name__ == "__main__":
    main()