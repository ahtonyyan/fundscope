from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import WatchlistFund
from app.services.fund_refresh_service import (
    refresh_fund_realtime, refresh_fund_nav_history,
    refresh_fund_holdings, refresh_all_stock_quotes,
    run_batch_task
)
from app.services.nav_estimator import calculate_holding_estimate

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/refresh-fund-realtime")
def task_refresh_realtime(db: Session = Depends(get_db)):
    return run_batch_task(db, "刷新实时估值", refresh_fund_realtime)


@router.post("/refresh-fund-nav-history")
def task_refresh_nav_history(db: Session = Depends(get_db)):
    return run_batch_task(db, "刷新历史净值", refresh_fund_nav_history)


@router.post("/refresh-fund-holdings")
def task_refresh_holdings(db: Session = Depends(get_db)):
    return run_batch_task(db, "刷新前十大持仓", refresh_fund_holdings)


@router.post("/refresh-stock-quotes")
def task_refresh_stock_quotes(db: Session = Depends(get_db)):
    from datetime import datetime
    started_at = datetime.now()
    success, fail = refresh_all_stock_quotes(db)
    msg = "全部持仓股票行情已刷新"
    from app.models import TaskLog
    log = TaskLog(
        task_name="刷新持仓股票行情", status="completed",
        success_count=success, fail_count=fail,
        message=msg, started_at=started_at, finished_at=datetime.now()
    )
    db.add(log)
    db.commit()
    return {
        "task_name": "刷新持仓股票行情",
        "status": "completed",
        "success_count": success,
        "fail_count": fail,
        "message": msg,
        "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@router.post("/recalculate-estimates")
def task_recalculate(db: Session = Depends(get_db)):
    from datetime import datetime
    started_at = datetime.now()
    watchlist = db.query(WatchlistFund).all()

    if not watchlist:
        return {
            "task_name": "重新计算持仓估算", "status": "completed",
            "success_count": 0, "fail_count": 0,
            "message": "自选基金列表为空",
            "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    success = 0
    fail = 0
    errors = []

    for fund in watchlist:
        try:
            result = calculate_holding_estimate(db, fund.fund_code)
            if result:
                success += 1
            else:
                fail += 1
                errors.append(f"{fund.fund_code}: 无持仓数据")
        except Exception as e:
            fail += 1
            errors.append(f"{fund.fund_code}: {str(e)}")

    msg = "; ".join(errors[:5]) if errors else "全部成功"
    status = "completed" if fail == 0 else "partial"

    from app.models import TaskLog
    log = TaskLog(
        task_name="重新计算持仓估算", status=status,
        success_count=success, fail_count=fail,
        message=msg, started_at=started_at, finished_at=datetime.now()
    )
    db.add(log)
    db.commit()

    return {
        "task_name": "重新计算持仓估算",
        "status": status,
        "success_count": success,
        "fail_count": fail,
        "message": msg,
        "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
