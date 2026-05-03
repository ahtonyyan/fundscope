from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import WatchlistFund, FundRealtimeEstimate, FundHoldingEstimate

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def get_dashboard(db: Session = Depends(get_db)):
    watchlist = db.query(WatchlistFund).all()
    fund_codes = [f.fund_code for f in watchlist]
    total = len(fund_codes)

    estimates = {}
    if fund_codes:
        for est in db.query(FundHoldingEstimate).filter(
            FundHoldingEstimate.fund_code.in_(fund_codes)
        ).all():
            estimates[est.fund_code] = est

    realtime_map = {}
    if fund_codes:
        for rt in db.query(FundRealtimeEstimate).filter(
            FundRealtimeEstimate.fund_code.in_(fund_codes)
        ).all():
            realtime_map[rt.fund_code] = rt

    up_count = 0
    down_count = 0
    last_update = ""
    fund_items = []

    for f in watchlist:
        code = f.fund_code
        est = estimates.get(code)
        rt = realtime_map.get(code)

        platform_change = rt.estimated_change_percent_by_platform if rt else None
        holding_change = est.estimated_change_percent_by_holdings if est else None
        coverage = est.top10_coverage_ratio if est else None
        confidence = est.confidence_level if est else "无"

        effective_change = holding_change if holding_change is not None else platform_change
        if effective_change is not None:
            if effective_change > 0:
                up_count += 1
            elif effective_change < 0:
                down_count += 1

        if rt and rt.estimate_time > last_update:
            last_update = rt.estimate_time

        fund_items.append({
            "fund_code": code,
            "fund_name": f.fund_name or (rt.fund_name if rt else ""),
            "latest_nav": rt.latest_nav if rt else None,
            "estimated_nav_by_platform": rt.estimated_nav_by_platform if rt else None,
            "estimated_change_percent_by_platform": platform_change,
            "estimated_change_percent_by_holdings": holding_change,
            "top10_coverage_ratio": coverage,
            "confidence_level": confidence,
            "estimate_time": rt.estimate_time if rt else "",
        })

    fund_items.sort(key=lambda x: x.get("estimated_change_percent_by_holdings") or x.get("estimated_change_percent_by_platform") or 0, reverse=True)
    top_gainers = fund_items[:10]

    fund_items.sort(key=lambda x: x.get("estimated_change_percent_by_holdings") or x.get("estimated_change_percent_by_platform") or 0)
    top_losers = fund_items[:10]

    return {
        "total_funds": total,
        "estimate_up": up_count,
        "estimate_down": down_count,
        "last_update": last_update,
        "top_gainers": top_gainers,
        "top_losers": top_losers,
    }
