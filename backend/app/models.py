from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class WatchlistFund(Base):
    __tablename__ = "watchlist_funds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fund_code = Column(String(10), unique=True, nullable=False, index=True)
    fund_name = Column(String(100), default="")
    added_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class FundRealtimeEstimate(Base):
    __tablename__ = "fund_realtime_estimates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fund_code = Column(String(10), nullable=False, index=True)
    fund_name = Column(String(100), default="")
    nav_date = Column(String(20), default="")
    latest_nav = Column(Float, nullable=True)
    estimated_nav_by_platform = Column(Float, nullable=True)
    estimated_change_percent_by_platform = Column(Float, nullable=True)
    estimate_time = Column(String(30), default="")
    source = Column(String(50), default="tiantian")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class FundNavHistory(Base):
    __tablename__ = "fund_nav_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fund_code = Column(String(10), nullable=False, index=True)
    nav_date = Column(String(20), default="")
    unit_nav = Column(Float, nullable=True)
    accumulated_nav = Column(Float, nullable=True)
    daily_growth_rate = Column(String(20), default="")
    purchase_status = Column(String(20), default="")
    redeem_status = Column(String(20), default="")
    dividend = Column(String(50), default="")
    source = Column(String(50), default="eastmoney")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class FundHolding(Base):
    __tablename__ = "fund_holdings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fund_code = Column(String(10), nullable=False, index=True)
    report_period = Column(String(30), default="")
    disclosure_date = Column(String(30), default="")
    stock_code = Column(String(10), default="")
    stock_name = Column(String(50), default="")
    holding_rank = Column(Integer, nullable=True)
    nav_ratio = Column(Float, nullable=True)
    holding_shares = Column(Float, nullable=True)
    holding_value = Column(Float, nullable=True)
    source = Column(String(50), default="eastmoney")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockRealtimeQuote(Base):
    __tablename__ = "stock_realtime_quotes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), nullable=False, index=True)
    stock_name = Column(String(50), default="")
    latest_price = Column(Float, nullable=True)
    change_percent = Column(Float, nullable=True)
    quote_time = Column(String(30), default="")
    source = Column(String(50), default="tencent")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class FundHoldingEstimate(Base):
    __tablename__ = "fund_holding_estimates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fund_code = Column(String(10), nullable=False, index=True)
    estimate_time = Column(String(30), default="")
    estimated_change_percent_by_holdings = Column(Float, nullable=True)
    estimated_nav_by_holdings = Column(Float, nullable=True)
    top10_coverage_ratio = Column(Float, nullable=True)
    confidence_level = Column(String(10), default="低")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class TaskLog(Base):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_name = Column(String(100), nullable=False)
    status = Column(String(20), default="running")
    success_count = Column(Integer, default=0)
    fail_count = Column(Integer, default=0)
    message = Column(Text, default="")
    started_at = Column(DateTime, server_default=func.now())
    finished_at = Column(DateTime, nullable=True)
