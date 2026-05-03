import re
import logging
import requests
from typing import Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("fundscope.crawler")

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://fund.eastmoney.com/",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def get_session(retries: int = 3, backoff_factor: float = 0.5) -> requests.Session:
    session = requests.Session()
    retry = Retry(total=retries, backoff_factor=backoff_factor, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(DEFAULT_HEADERS)
    return session


def fetch_url(url: str, timeout: int = 10, encoding: str = "utf-8") -> Optional[str]:
    try:
        session = get_session()
        resp = session.get(url, timeout=timeout)
        resp.encoding = encoding
        return resp.text
    except Exception as e:
        logger.error(f"Fetch failed: {url} -> {e}")
        return None


def parse_jsonp(text: str) -> Optional[str]:
    match = re.search(r'\((\{.*\})\)', text, re.DOTALL)
    if match:
        return match.group(1)
    match = re.search(r'jsonpgz\((\{.*\})\)', text, re.DOTALL)
    if match:
        return match.group(1)
    return None


def parse_percent(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    s = s.strip().replace("%", "").replace("％", "")
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def parse_float(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    s = s.strip().replace(",", "").replace(" ", "")
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def stock_code_to_tencent(code: str) -> str:
    code = code.strip()
    if code.startswith("6") or code.startswith("688"):
        return f"s_sh{code}"
    else:
        return f"s_sz{code}"
