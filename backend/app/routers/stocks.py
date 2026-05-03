from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import FundHolding, StockRealtimeQuote, WatchlistFund, FundHoldingEstimate

router = APIRouter(prefix="/api/stocks", tags=["stocks"])


@router.get("/reverse")
def stock_reverse(keyword: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    watchlist_codes = [f.fund_code for f in db.query(WatchlistFund.fund_code).all()]
    if not watchlist_codes:
        return {"keyword": keyword, "results": []}

    holdings = db.query(FundHolding).filter(
        FundHolding.fund_code.in_(watchlist_codes)
    ).all()

    matched = []
    for h in holdings:
        if keyword in h.stock_code or keyword in h.stock_name:
            matched.append(h)

    if not matched:
        return {"keyword": keyword, "results": []}

    stock_codes = list(set(m.stock_code for m in matched if m.stock_code))
    quotes = {}
    if stock_codes:
        for q in db.query(StockRealtimeQuote).filter(
            StockRealtimeQuote.stock_code.in_(stock_codes)
        ).all():
            quotes[q.stock_code] = q

    results = []
    seen = set()
    for h in matched:
        key = (h.fund_code, h.stock_code)
        if key in seen:
            continue
        seen.add(key)

        q = quotes.get(h.stock_code)
        change_pct = q.change_percent if q and q.change_percent else 0.0
        contribution = (h.nav_ratio * change_pct / 100.0) if h.nav_ratio else 0.0

        fund_info = db.query(WatchlistFund).filter(WatchlistFund.fund_code == h.fund_code).first()

        results.append({
            "stock_code": h.stock_code,
            "stock_name": h.stock_name,
            "fund_code": h.fund_code,
            "fund_name": fund_info.fund_name if fund_info else "",
            "holding_rank": h.holding_rank,
            "nav_ratio": h.nav_ratio,
            "change_percent": change_pct,
            "contribution": round(contribution, 4),
            "report_period": h.report_period,
        })

    return {"keyword": keyword, "results": results}
