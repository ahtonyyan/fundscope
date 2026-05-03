from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    FundRealtimeEstimate, FundNavHistory, FundHolding,
    StockRealtimeQuote, FundHoldingEstimate
)
from app.services.fund_refresh_service import refresh_single_fund_all
from app.services.nav_estimator import calculate_holding_estimate

router = APIRouter(prefix="/api/funds", tags=["funds"])


@router.get("/{fund_code}")
def get_fund_detail(fund_code: str, db: Session = Depends(get_db)):
    rt = db.query(FundRealtimeEstimate).filter(
        FundRealtimeEstimate.fund_code == fund_code
    ).first()

    nav_history = db.query(FundNavHistory).filter(
        FundNavHistory.fund_code == fund_code
    ).order_by(FundNavHistory.nav_date.desc()).limit(20).all()

    holdings = db.query(FundHolding).filter(
        FundHolding.fund_code == fund_code
    ).order_by(FundHolding.holding_rank.asc()).all()

    stock_codes = list(set(h.stock_code for h in holdings if h.stock_code))
    stock_quotes = []
    if stock_codes:
        stock_quotes = db.query(StockRealtimeQuote).filter(
            StockRealtimeQuote.stock_code.in_(stock_codes)
        ).all()

    estimate = db.query(FundHoldingEstimate).filter(
        FundHoldingEstimate.fund_code == fund_code
    ).first()

    stock_details = []
    if holdings and stock_quotes:
        quote_map = {q.stock_code: q for q in stock_quotes}
        for h in holdings:
            q = quote_map.get(h.stock_code)
            change_pct = q.change_percent if q and q.change_percent else 0.0
            contribution = (h.nav_ratio * change_pct / 100.0) if h.nav_ratio else 0.0
            stock_details.append({
                "stock_code": h.stock_code,
                "stock_name": h.stock_name,
                "nav_ratio": h.nav_ratio,
                "holding_rank": h.holding_rank,
                "change_percent": change_pct,
                "contribution": round(contribution, 4),
                "latest_price": q.latest_price if q else None,
            })

    return {
        "realtime": {
            "fund_code": fund_code,
            "fund_name": rt.fund_name if rt else "",
            "nav_date": rt.nav_date if rt else "",
            "latest_nav": rt.latest_nav if rt else None,
            "estimated_nav_by_platform": rt.estimated_nav_by_platform if rt else None,
            "estimated_change_percent_by_platform": rt.estimated_change_percent_by_platform if rt else None,
            "estimate_time": rt.estimate_time if rt else "",
            "source": rt.source if rt else "",
        } if rt else None,
        "nav_history": [
            {
                "fund_code": n.fund_code,
                "nav_date": n.nav_date,
                "unit_nav": n.unit_nav,
                "accumulated_nav": n.accumulated_nav,
                "daily_growth_rate": n.daily_growth_rate,
            } for n in nav_history
        ],
        "holdings": [
            {
                "fund_code": h.fund_code,
                "report_period": h.report_period,
                "stock_code": h.stock_code,
                "stock_name": h.stock_name,
                "holding_rank": h.holding_rank,
                "nav_ratio": h.nav_ratio,
                "holding_shares": h.holding_shares,
                "holding_value": h.holding_value,
            } for h in holdings
        ],
        "stock_quotes": [
            {
                "stock_code": q.stock_code,
                "stock_name": q.stock_name,
                "latest_price": q.latest_price,
                "change_percent": q.change_percent,
                "quote_time": q.quote_time,
            } for q in stock_quotes
        ],
        "stock_details": stock_details,
        "estimate": {
            "fund_code": estimate.fund_code,
            "estimated_change_percent_by_holdings": estimate.estimated_change_percent_by_holdings,
            "estimated_nav_by_holdings": estimate.estimated_nav_by_holdings,
            "top10_coverage_ratio": estimate.top10_coverage_ratio,
            "confidence_level": estimate.confidence_level,
            "estimate_time": estimate.estimate_time,
        } if estimate else None,
    }


@router.post("/{fund_code}/refresh")
def refresh_fund(fund_code: str, db: Session = Depends(get_db)):
    result = refresh_single_fund_all(db, fund_code)
    return {
        "fund_code": fund_code,
        "message": "刷新完成",
        "result": result,
    }
