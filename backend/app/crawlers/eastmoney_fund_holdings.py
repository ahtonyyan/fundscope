import re
import time
import logging
from typing import List, Dict
from bs4 import BeautifulSoup
from app.crawlers.crawler_utils import fetch_url, parse_float, parse_percent

logger = logging.getLogger("fundscope.crawler.eastmoney_holdings")


def fetch_fund_holdings(fund_code: str) -> List[Dict]:
    ts = int(time.time() * 1000)
    url = f"https://fundf10.eastmoney.com/FundArchivesDatas.aspx?type=jjcc&code={fund_code}&topline=10&year=&month=&_={ts}"
    text = fetch_url(url, timeout=15, encoding="utf-8")
    if not text:
        logger.warning(f"Eastmoney holdings fetch failed for {fund_code}")
        return []

    return _parse_holdings_html(fund_code, text)


def _parse_holdings_html(fund_code: str, html: str) -> List[Dict]:
    results = []
    try:
        html_match = re.search(r'content:"(.*?)"', html, re.DOTALL)
        if html_match:
            html = html_match.group(1).replace('\\"', '"').replace('\\/', '/')

        soup = BeautifulSoup(html, "lxml")

        # Extract report period from <h4> label
        report_period = ""
        disclosure_date = ""
        h4 = soup.find("h4", class_="t")
        if h4:
            h4_text = h4.get_text()
            # Match "2026年1季度" or "2026年12月31日"
            period_match = re.search(r'(\d{4}年\d{1,2}(?:季度|月\d{1,2}日)?)', h4_text)
            if period_match:
                report_period = period_match.group(1)
            # Match "截止至：2026-03-31"
            date_match = re.search(r'截止至[：:]\s*(\d{4}-\d{2}-\d{2})', h4_text)
            if date_match:
                disclosure_date = date_match.group(1)

        tables = soup.find_all("table")
        for table in tables:
            rows = table.select("tbody tr")
            for row in rows:
                cells = row.find_all("td")
                if len(cells) < 7:
                    continue

                # Column 0: rank
                rank_text = cells[0].get_text(strip=True)
                try:
                    rank = int(rank_text)
                except ValueError:
                    continue

                # Column 1: stock code (in <a> tag)
                stock_code = ""
                code_cell = cells[1]
                code_link = code_cell.find("a")
                if code_link:
                    code_text = code_link.get_text(strip=True)
                    if re.match(r'^\d{6}$', code_text):
                        stock_code = code_text
                else:
                    code_text = code_cell.get_text(strip=True)
                    if re.match(r'^\d{6}$', code_text):
                        stock_code = code_text

                # Column 2: stock name (class='tol')
                stock_name = ""
                name_cell = cells[2]
                name_link = name_cell.find("a")
                if name_link:
                    stock_name = name_link.get_text(strip=True)
                else:
                    stock_name = name_cell.get_text(strip=True)

                # Column 6: nav_ratio (占净值比例, class='tor')
                nav_ratio = None
                if len(cells) > 6:
                    ratio_text = cells[6].get_text(strip=True)
                    nav_ratio = parse_percent(ratio_text)

                # Column 7: holding_shares (持股数万股)
                holding_shares = None
                if len(cells) > 7:
                    holding_shares = parse_float(cells[7].get_text(strip=True))

                # Column 8: holding_value (持仓市值万元)
                holding_value = None
                if len(cells) > 8:
                    holding_value = parse_float(cells[8].get_text(strip=True))

                if stock_code:
                    results.append({
                        "fund_code": fund_code,
                        "report_period": report_period,
                        "disclosure_date": disclosure_date,
                        "stock_code": stock_code,
                        "stock_name": stock_name,
                        "holding_rank": rank,
                        "nav_ratio": nav_ratio,
                        "holding_shares": holding_shares,
                        "holding_value": holding_value,
                        "source": "eastmoney",
                    })

    except Exception as e:
        logger.error(f"Eastmoney holdings parse error for {fund_code}: {e}")

    return results
