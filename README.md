# AmbitionBox Company Data Scraper

A Python web scraper that extracts structured company data from [AmbitionBox](https://www.ambitionbox.com) and exports it to CSV format.

---

## Overview

This scraper collects company information from the first 5 listing pages of AmbitionBox, samples 10 companies per page (50 total), visits each company's overview page, extracts relevant details, and saves everything into a clean tabular dataset.

---

## Data Collected

For each company, the following fields are captured:

| Field | Description |
|---|---|
| `company_name` | Short name of the company |
| `url` | Company overview page URL |
| `overall_rating` | Aggregate rating (rounded to 1 decimal) |
| `total_reviews` | Total number of employee reviews |
| `description` | Company description (HTML-cleaned) |
| `industry_tags` | Primary and secondary industry labels |
| `salary_rating` | Compensation & benefits rating |
| `job_security` | Job security rating |
| `work_life_balance` | Work-life balance rating |
| `company_culture` | Company culture rating |

Output is saved to: `companies.csv`

---

## Tech Stack

| Library | Purpose |
|---|---|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `json` | Parsing embedded structured page data |
| `csv` | Exporting results |
| `time` | Rate limiting and retry delays |

---

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ambitionbox-scraper.git
cd ambitionbox-scraper
```

### 2. Install dependencies

```bash
pip install requests beautifulsoup4
```

### 3. Run the scraper

```bash
python scraper.py
```

Output will be saved to `companies.csv` in the current directory.

---

## Engineering Approach

### Listing Page Parsing (BeautifulSoup)

Listing pages expose company cards and overview URLs directly in the DOM. BeautifulSoup is used to locate `companyCardWrapper` divs and extract the `meta[itemprop="url"]` attribute from each card.

Only the first 10 results per page are collected across 5 pages for balanced sampling.

### Structured JSON Extraction (Primary Strategy)

AmbitionBox injects application state into a `<script id="__NEXT_DATA__">` tag on every company overview page. Instead of scraping fragile visible HTML, the scraper parses this embedded JSON directly.

This approach is:
- More reliable than CSS selectors
- Independent of UI layout changes
- Easier to maintain and extend

### Description Cleaning

Company descriptions may contain inline HTML markup. BeautifulSoup strips tags and returns clean, readable text.

### Retry Logic

All HTTP requests are wrapped in a retry function that attempts up to 3 times with a 2-second delay between failures. This handles transient network issues without crashing the scraper.

### Rate Limiting

A 1-second delay is applied between each request to avoid overwhelming the server and reduce the risk of being blocked.

---

## What Was Intentionally Not Used

| Approach | Reason Not Used |
|---|---|
| **Selenium** | Unnecessary — data is accessible via plain HTTP; browser automation adds overhead and complexity |
| **Regex for extraction** | Fragile against HTML changes, poor readability, difficult to maintain |
| **Async requests** | Scope is moderate (50 companies); synchronous code is simpler and more reliable at this scale |
| **Proxies / anti-bot workarounds** | Standard headers were sufficient for this scraping scale |

---

## Project Structure

```
ambitionbox-scraper/
├── scraper.py       # Main scraper script
├── companies.csv    # Output file (generated after running)
└── README.md
```

---

## Notes

- Scraping is subject to AmbitionBox's terms of service. Use responsibly and at a reasonable rate.
- The `__NEXT_DATA__` JSON structure may change if AmbitionBox updates their frontend. If extraction breaks, inspect the page source to find updated key paths.
- The scraper uses `utf-8-sig` encoding for the CSV to ensure compatibility with Excel on Windows.