import re
from datetime import datetime


def evaluate_confidence(top10_coverage: float, report_period: str) -> str:
    days_ago = 180
    try:
        if "年" in report_period:
            year_match = re.search(r'(\d{4})年', report_period)
            if year_match:
                year = int(year_match.group(1))
                if "季度" in report_period:
                    q_match = re.search(r'(\d)季度', report_period)
                    if q_match:
                        quarter = int(q_match.group(1))
                        month = quarter * 3
                        report_date = datetime(year, month, 28)
                        days_ago = (datetime.now() - report_date).days
                elif "月" in report_period:
                    rp = report_period.replace("年", "-").replace("月", "-").replace("日", "")
                    parts = rp.split("-")
                    if len(parts) >= 3:
                        report_date = datetime(int(parts[0]), int(parts[1]), int(parts[2]))
                        days_ago = (datetime.now() - report_date).days
    except Exception:
        days_ago = 180

    if top10_coverage >= 60 and days_ago <= 45:
        return "高"
    elif top10_coverage >= 30 and days_ago <= 90:
        return "中"
    else:
        return "低"
