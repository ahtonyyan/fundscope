import json
import time
import logging
from typing import Optional, Dict
from app.crawlers.crawler_utils import fetch_url, parse_jsonp

logger = logging.getLogger("fundscope.crawler.tiantian")


def fetch_fund_realtime(fund_code: str) -> Optional[Dict]:
    ts = int(time.time() * 1000)
    url = f"https://fundgz.1234567.com.cn/js/{fund_code}.js?rt={ts}"
    text = fetch_url(url, timeout=8)
    if not text:
        logger.warning(f"Tiantian realtime fetch failed for {fund_code}")
        return None

    json_str = parse_jsonp(text)
    if not json_str:
        logger.warning(f"Tiantian JSONP parse failed for {fund_code}: {text[:200]}")
        return None

    try:
        data = json.loads(json_str)
        return {
            "fund_code": data.get("fundcode", fund_code),
            "fund_name": data.get("name", ""),
            "nav_date": data.get("jzrq", ""),
            "latest_nav": float(data.get("dwjz", 0)) if data.get("dwjz") else None,
            "estimated_nav_by_platform": float(data.get("gsz", 0)) if data.get("gsz") else None,
            "estimated_change_percent_by_platform": float(data.get("gszzl", 0)) if data.get("gszzl") else None,
            "estimate_time": data.get("gztime", ""),
            "source": "tiantian",
        }
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Tiantian JSON parse error for {fund_code}: {e}")
        return None
