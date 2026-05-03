import logging
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import FundHolding, StockRealtimeQuote, FundRealtimeEstimate, FundHoldingEstimate

logger = logging.getLogger("fundscope.services.estimator")


def calculate_holding_estimate(db: Session, fund_code: str) -> Optional[Dict]:
    holdings = (
        db.query(FundHolding)
        .filter(FundHolding.fund_code == fund_code)
        .order_by(FundHolding.holding_rank.asc())
        .all()
    )
    if not holdings:
        logger.info(f"No holdings found for {fund_code}")
        return None

    latest_report = holdings[0].report_period if holdings else ""
    top10_coverage = sum(h.nav_ratio for h in holdings if h.nav_ratio)

    total_contribution = 0.0
    stock_details = []

    for h in holdings:
        if not h.stock_code or not h.nav_ratio:
            continue

        quote = (
            db.query(StockRealtimeQuote)
            .filter(StockRealtimeQuote.stock_code == h.stock_code)
            .first()
        )

        change_pct = quote.change_percent if quote and quote.change_percent else 0.0
        contribution = h.nav_ratio * change_pct / 100.0
        total_contribution += contribution

        stock_details.append({
            "stock_code": h.stock_code,
            "stock_name": h.stock_name,
            "nav_ratio": h.nav_ratio,
            "change_percent": change_pct,
            "contribution": round(contribution, 4),
        })

    realtime = (
        db.query(FundRealtimeEstimate)
        .filter(FundRealtimeEstimate.fund_code == fund_code)
        .first()
    )
    latest_nav = realtime.latest_nav if realtime and realtime.latest_nav else 1.0
    estimated_nav = latest_nav * (1 + total_contribution / 100.0)

    confidence = _calculate_confidence(top10_coverage, latest_report)

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    existing = (
        db.query(FundHoldingEstimate)
        .filter(FundHoldingEstimate.fund_code == fund_code)
        .first()
    )
    if existing:
        existing.estimated_change_percent_by_holdings = round(total_contribution, 4)
        existing.estimated_nav_by_holdings = round(estimated_nav, 4)
        existing.top10_coverage_ratio = round(top10_coverage, 2)
        existing.confidence_level = confidence
        existing.estimate_time = now_str
    else:
        est = FundHoldingEstimate(
            fund_code=fund_code,
            estimate_time=now_str,
            estimated_change_percent_by_holdings=round(total_contribution, 4),
            estimated_nav_by_holdings=round(estimated_nav, 4),
            top10_coverage_ratio=round(top10_coverage, 2),
            confidence_level=confidence,
        )
        db.add(est)

    db.commit()

    return {
        "fund_code": fund_code,
        "estimated_change_percent_by_holdings": round(total_contribution, 4),
        "estimated_nav_by_holdings": round(estimated_nav, 4),
        "top10_coverage_ratio": round(top10_coverage, 2),
        "confidence_level": confidence,
        "estimate_time": now_str,
        "stock_details": stock_details,
    }


def _calculate_confidence(coverage: float, report_period: str) -> str:
    days_ago = 180
    try:
        if "年" in report_period:
            import re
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

    if coverage >= 60 and days_ago <= 45:
        return "高"
    elif coverage >= 30 and days_ago <= 90:
        return "中"
    else:
        return "低"
