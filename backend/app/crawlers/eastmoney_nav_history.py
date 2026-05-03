import re
import logging
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from app.crawlers.crawler_utils import fetch_url, parse_float

logger = logging.getLogger("fundscope.crawler.eastmoney_nav")


def fetch_nav_history(fund_code: str, per: int = 20) -> List[Dict]:
    url = f"https://fundf10.eastmoney.com/F10DataApi.aspx?type=lsjz&code={fund_code}&page=1&per={per}&sdate=&edate="
    text = fetch_url(url, timeout=15, encoding="utf-8")
    if not text:
        logger.warning(f"Eastmoney nav history fetch failed for {fund_code}")
        return []

    html_match = re.search(r'content:"(.*?)"', text, re.DOTALL)
    if not html_match:
        logger.warning(f"Eastmoney nav history: no HTML content found for {fund_code}")
        return []

    html_content = html_match.group(1).replace('\\"', '"').replace('\\/', '/')
    return _parse_nav_table(fund_code, html_content)


def _parse_nav_table(fund_code: str, html: str) -> List[Dict]:
    results = []
    try:
        soup = BeautifulSoup(html, "lxml")
        rows = soup.select("table tbody tr")

        for row in rows:
            cells = row.find_all("td")
            if len(cells) < 7:
                continue

            nav_date = cells[0].get_text(strip=True)
            unit_nav = parse_float(cells[1].get_text(strip=True))
            accumulated_nav = parse_float(cells[2].get_text(strip=True))
            daily_growth = cells[3].get_text(strip=True)
            purchase_status = cells[4].get_text(strip=True)
            redeem_status = cells[5].get_text(strip=True)
            dividend = cells[6].get_text(strip=True)

            results.append({
                "fund_code": fund_code,
                "nav_date": nav_date,
                "unit_nav": unit_nav,
                "accumulated_nav": accumulated_nav,
                "daily_growth_rate": daily_growth,
                "purchase_status": purchase_status,
                "redeem_status": redeem_status,
                "dividend": dividend,
                "source": "eastmoney",
            })
    except Exception as e:
        logger.error(f"Eastmoney nav history parse error for {fund_code}: {e}")

    return results
