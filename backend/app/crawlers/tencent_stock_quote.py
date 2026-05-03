import re
import logging
from typing import List, Dict, Optional
from app.crawlers.crawler_utils import fetch_url, stock_code_to_tencent

logger = logging.getLogger("fundscope.crawler.tencent")


def fetch_stock_quotes(stock_codes: List[str]) -> List[Dict]:
    if not stock_codes:
        return []

    tencent_codes = [stock_code_to_tencent(c) for c in stock_codes]
    codes_str = ",".join(tencent_codes)
    url = f"https://qt.gtimg.cn/q={codes_str}"

    text = fetch_url(url, timeout=10, encoding="gbk")
    if not text:
        logger.warning("Tencent stock quote fetch failed")
        return []

    return _parse_tencent_quotes(text)


def _parse_tencent_quotes(text: str) -> List[Dict]:
    results = []
    lines = text.strip().split("\n")

    for line in lines:
        line = line.strip()
        if not line or "=" not in line:
            continue

        try:
            var_part, data_part = line.split("=", 1)
            data_part = data_part.strip().strip(";").strip('"')
            if not data_part:
                continue

            fields = data_part.split("~")
            if len(fields) < 6:
                continue

            # Simplified quote format (s_ prefix):
            # 0: market(1=sh,51=sz) 1: name 2: code 3: price 4: change_amount 5: change_percent ...
            stock_name = fields[1].replace(" ", "")
            stock_code = fields[2]
            latest_price = _safe_float(fields[3])
            change_percent = _safe_float(fields[5])

            # Try to get quote time if available
            quote_time = ""
            if len(fields) > 12 and fields[12]:
                quote_time = fields[12]

            results.append({
                "stock_code": stock_code,
                "stock_name": stock_name,
                "latest_price": latest_price,
                "change_percent": change_percent,
                "quote_time": quote_time,
                "source": "tencent",
            })
        except Exception as e:
            logger.debug(f"Tencent quote parse line error: {e}, line: {line[:100]}")
            continue

    return results


def _safe_float(s: str) -> Optional[float]:
    try:
        v = float(s)
        return v if v != 0 else 0.0
    except (ValueError, TypeError):
        return None
