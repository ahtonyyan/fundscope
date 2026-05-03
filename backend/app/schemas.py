from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WatchlistCreate(BaseModel):
    fund_code: str


class WatchlistOut(BaseModel):
    id: int
    fund_code: str
    fund_name: str
    added_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FundRealtimeOut(BaseModel):
    fund_code: str
    fund_name: str
    nav_date: str
    latest_nav: Optional[float] = None
    estimated_nav_by_platform: Optional[float] = None
    estimated_change_percent_by_platform: Optional[float] = None
    estimate_time: str
    source: str

    class Config:
        from_attributes = True


class NavHistoryOut(BaseModel):
    fund_code: str
    nav_date: str
    unit_nav: Optional[float] = None
    accumulated_nav: Optional[float] = None
    daily_growth_rate: str

    class Config:
        from_attributes = True


class HoldingOut(BaseModel):
    fund_code: str
    report_period: str
    stock_code: str
    stock_name: str
    holding_rank: Optional[int] = None
    nav_ratio: Optional[float] = None
    holding_shares: Optional[float] = None
    holding_value: Optional[float] = None

    class Config:
        from_attributes = True


class StockQuoteOut(BaseModel):
    stock_code: str
    stock_name: str
    latest_price: Optional[float] = None
    change_percent: Optional[float] = None
    quote_time: str

    class Config:
        from_attributes = True


class HoldingEstimateOut(BaseModel):
    fund_code: str
    estimate_time: str
    estimated_change_percent_by_holdings: Optional[float] = None
    estimated_nav_by_holdings: Optional[float] = None
    top10_coverage_ratio: Optional[float] = None
    confidence_level: str

    class Config:
        from_attributes = True


class TaskLogOut(BaseModel):
    id: int
    task_name: str
    status: str
    success_count: int
    fail_count: int
    message: str
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DashboardOut(BaseModel):
    total_funds: int
    estimate_up: int
    estimate_down: int
    last_update: str
    top_gainers: list
    top_losers: list


class FundDetailOut(BaseModel):
    realtime: Optional[FundRealtimeOut] = None
    nav_history: list[NavHistoryOut] = []
    holdings: list[HoldingOut] = []
    stock_quotes: list[StockQuoteOut] = []
    estimate: Optional[HoldingEstimateOut] = None


class StockReverseOut(BaseModel):
    stock_code: str
    stock_name: str
    funds: list


class TaskResult(BaseModel):
    task_name: str
    status: str
    success_count: int
    fail_count: int
    message: str
    finished_at: str
