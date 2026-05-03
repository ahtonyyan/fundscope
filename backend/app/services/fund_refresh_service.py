import logging
from datetime import datetime
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from app.models import (
    WatchlistFund, FundRealtimeEstimate, FundNavHistory,
    FundHolding, StockRealtimeQuote, TaskLog
)
from app.crawlers.tiantian_fund_realtime import fetch_fund_realtime
from app.crawlers.eastmoney_nav_history import fetch_nav_history
from app.crawlers.eastmoney_fund_holdings import fetch_fund_holdings
from app.crawlers.tencent_stock_quote import fetch_stock_quotes
from app.services.nav_estimator import calculate_holding_estimate

logger = logging.getLogger("fundscope.services.refresh")


def _log_task(db: Session, task_name: str, status: str, success: int, fail: int, msg: str, started_at: datetime):
    log = TaskLog(
        task_name=task_name, status=status,
        success_count=success, fail_count=fail,
        message=msg, started_at=started_at, finished_at=datetime.now()
    )
    db.add(log)
    db.commit()
    return log


def refresh_fund_realtime(db: Session, fund_code: str) -> bool:
    data = fetch_fund_realtime(fund_code)
    if not data:
        return False

    existing = db.query(FundRealtimeEstimate).filter(
        FundRealtimeEstimate.fund_code == fund_code
    ).first()

    if existing:
        for k, v in data.items():
            if hasattr(existing, k):
                setattr(existing, k, v)
    else:
        record = FundRealtimeEstimate(**data)
        db.add(record)

    db.commit()
    return True


def refresh_fund_nav_history(db: Session, fund_code: str) -> bool:
    records = fetch_nav_history(fund_code)
    if not records:
        return False

    existing_dates = {
        r.nav_date for r in
        db.query(FundNavHistory.nav_date).filter(FundNavHistory.fund_code == fund_code).all()
    }

    added = 0
    for rec in records:
        if rec["nav_date"] in existing_dates:
            continue
        db.add(FundNavHistory(**rec))
        added += 1

    db.commit()
    return added > 0


def refresh_fund_holdings(db: Session, fund_code: str) -> bool:
    records = fetch_fund_holdings(fund_code)
    if not records:
        return False

    db.query(FundHolding).filter(FundHolding.fund_code == fund_code).delete()
    for rec in records:
        db.add(FundHolding(**rec))

    db.commit()
    return True


def refresh_stock_quotes_for_fund(db: Session, fund_code: str) -> bool:
    holdings = db.query(FundHolding).filter(
        FundHolding.fund_code == fund_code
    ).all()

    stock_codes = list(set(h.stock_code for h in holdings if h.stock_code))
    if not stock_codes:
        return False

    quotes = fetch_stock_quotes(stock_codes)
    if not quotes:
        return False

    for q in quotes:
        existing = db.query(StockRealtimeQuote).filter(
            StockRealtimeQuote.stock_code == q["stock_code"]
        ).first()
        if existing:
            for k, v in q.items():
                if hasattr(existing, k):
                    setattr(existing, k, v)
        else:
            db.add(StockRealtimeQuote(**q))

    db.commit()
    return True


def refresh_all_stock_quotes(db: Session) -> Tuple[int, int]:
    all_holdings = db.query(FundHolding).all()
    stock_codes = list(set(h.stock_code for h in all_holdings if h.stock_code))

    if not stock_codes:
        return 0, 0

    batch_size = 20
    success = 0
    fail = 0

    for i in range(0, len(stock_codes), batch_size):
        batch = stock_codes[i:i + batch_size]
        quotes = fetch_stock_quotes(batch)
        if quotes:
            for q in quotes:
                existing = db.query(StockRealtimeQuote).filter(
                    StockRealtimeQuote.stock_code == q["stock_code"]
                ).first()
                if existing:
                    for k, v in q.items():
                        if hasattr(existing, k):
                            setattr(existing, k, v)
                else:
                    db.add(StockRealtimeQuote(**q))
            success += len(quotes)
        else:
            fail += len(batch)

    db.commit()
    return success, fail


def refresh_single_fund_all(db: Session, fund_code: str) -> Dict:
    results = {"realtime": False, "nav_history": False, "holdings": False, "stock_quotes": False, "estimate": None}

    results["realtime"] = refresh_fund_realtime(db, fund_code)
    results["nav_history"] = refresh_fund_nav_history(db, fund_code)
    results["holdings"] = refresh_fund_holdings(db, fund_code)
    results["stock_quotes"] = refresh_stock_quotes_for_fund(db, fund_code)

    if results["holdings"] or results["stock_quotes"]:
        results["estimate"] = calculate_holding_estimate(db, fund_code)

    return results


def run_batch_task(db: Session, task_name: str, func, *args) -> Dict:
    started_at = datetime.now()
    watchlist = db.query(WatchlistFund).all()

    if not watchlist:
        msg = "自选基金列表为空"
        _log_task(db, task_name, "completed", 0, 0, msg, started_at)
        return {"task_name": task_name, "status": "completed", "success_count": 0, "fail_count": 0, "message": msg}

    success = 0
    fail = 0
    errors = []

    for fund in watchlist:
        try:
            if args:
                result = func(db, fund.fund_code, *args)
            else:
                result = func(db, fund.fund_code)
            if result:
                success += 1
            else:
                fail += 1
                errors.append(f"{fund.fund_code}: 返回数据为空")
        except Exception as e:
            fail += 1
            errors.append(f"{fund.fund_code}: {str(e)}")

    msg = "; ".join(errors[:5]) if errors else "全部成功"
    status = "completed" if fail == 0 else "partial"

    _log_task(db, task_name, status, success, fail, msg, started_at)

    return {
        "task_name": task_name,
        "status": status,
        "success_count": success,
        "fail_count": fail,
        "message": msg,
        "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
