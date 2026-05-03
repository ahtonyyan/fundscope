from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import WatchlistFund, FundRealtimeEstimate, FundHoldingEstimate, FundHolding
from app.schemas import WatchlistCreate
from app.services.fund_refresh_service import refresh_single_fund_all

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@router.get("")
def get_watchlist(db: Session = Depends(get_db)):
    funds = db.query(WatchlistFund).order_by(WatchlistFund.added_at.desc()).all()
    result = []

    for f in funds:
        rt = db.query(FundRealtimeEstimate).filter(
            FundRealtimeEstimate.fund_code == f.fund_code
        ).first()

        est = db.query(FundHoldingEstimate).filter(
            FundHoldingEstimate.fund_code == f.fund_code
        ).first()

        holdings = db.query(FundHolding).filter(
            FundHolding.fund_code == f.fund_code
        ).all()
        report_period = holdings[0].report_period if holdings else ""

        result.append({
            "id": f.id,
            "fund_code": f.fund_code,
            "fund_name": f.fund_name or (rt.fund_name if rt else ""),
            "added_at": str(f.added_at) if f.added_at else "",
            "latest_nav": rt.latest_nav if rt else None,
            "estimated_nav_by_platform": rt.estimated_nav_by_platform if rt else None,
            "estimated_change_percent_by_platform": rt.estimated_change_percent_by_platform if rt else None,
            "estimate_time": rt.estimate_time if rt else "",
            "report_period": report_period,
            "top10_coverage_ratio": est.top10_coverage_ratio if est else None,
            "confidence_level": est.confidence_level if est else "无",
        })

    return result


@router.post("")
def add_to_watchlist(body: WatchlistCreate, db: Session = Depends(get_db)):
    fund_code = body.fund_code.strip()
    if not fund_code:
        raise HTTPException(400, "基金代码不能为空")

    existing = db.query(WatchlistFund).filter(WatchlistFund.fund_code == fund_code).first()
    if existing:
        raise HTTPException(400, f"基金 {fund_code} 已在自选列表中")

    fund = WatchlistFund(fund_code=fund_code)
    db.add(fund)
    db.commit()
    db.refresh(fund)

    refresh_result = refresh_single_fund_all(db, fund_code)

    rt = db.query(FundRealtimeEstimate).filter(
        FundRealtimeEstimate.fund_code == fund_code
    ).first()
    if rt and rt.fund_name:
        fund.fund_name = rt.fund_name
        db.commit()

    return {
        "message": f"基金 {fund_code} 已添加",
        "fund_code": fund_code,
        "refresh_result": refresh_result,
    }


@router.delete("/{fund_code}")
def remove_from_watchlist(fund_code: str, db: Session = Depends(get_db)):
    fund = db.query(WatchlistFund).filter(WatchlistFund.fund_code == fund_code).first()
    if not fund:
        raise HTTPException(404, f"基金 {fund_code} 不在自选列表中")

    db.delete(fund)
    db.commit()
    return {"message": f"基金 {fund_code} 已从自选列表移除"}
