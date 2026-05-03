# FundScope 基金透镜

A股场外公募基金实时估值与重仓股追踪工具。

## 功能

- 基金实时估值走势
- 基金最新净值信息
- 基金前十大持仓股票
- 前十大持仓股票的实时涨跌
- 基于前十大持仓权重的粗略估算涨跌
- 自选基金列表管理
- 股票反查（查询哪些基金持有某只股票）

## 技术栈

**前端：** React + Vite + TailwindCSS + React Router + Recharts

**后端：** Python + FastAPI + SQLAlchemy + BeautifulSoup + pandas

**数据库：** SQLite

## 数据来源

| 数据 | 来源 | 接口 |
|------|------|------|
| 基金实时估值 | 天天基金 | fundgz.1234567.com.cn |
| 历史净值 | 东方财富 | fundf10.eastmoney.com |
| 前十大持仓 | 东方财富 | fundf10.eastmoney.com |
| 股票实时行情 | 腾讯财经 | qt.gtimg.cn |

## 快速启动

### 后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端 API 文档：http://localhost:8000/docs

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端页面：http://localhost:5173

## 项目结构

```
fundscope/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI 入口
│   │   ├── database.py       # 数据库配置
│   │   ├── models.py         # SQLAlchemy 模型
│   │   ├── schemas.py        # Pydantic 模式
│   │   ├── routers/          # API 路由
│   │   │   ├── dashboard.py
│   │   │   ├── watchlist.py
│   │   │   ├── funds.py
│   │   │   ├── stocks.py
│   │   │   └── tasks.py
│   │   ├── crawlers/         # 数据爬虫
│   │   │   ├── crawler_utils.py
│   │   │   ├── tiantian_fund_realtime.py
│   │   │   ├── eastmoney_nav_history.py
│   │   │   ├── eastmoney_fund_holdings.py
│   │   │   └── tencent_stock_quote.py
│   │   └── services/         # 业务逻辑
│   │       ├── fund_refresh_service.py
│   │       ├── nav_estimator.py
│   │       └── confidence.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api/client.js
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Watchlist.jsx
│   │   │   ├── FundDetail.jsx
│   │   │   ├── StockReverse.jsx
│   │   │   └── DataTasks.jsx
│   │   └── components/
│   │       ├── Layout.jsx
│   │       ├── StatCard.jsx
│   │       ├── ChangePercent.jsx
│   │       ├── RiskNotice.jsx
│   │       ├── DataSourceBadge.jsx
│   │       ├── LoadingState.jsx
│   │       └── ErrorState.jsx
│   └── package.json
└── README.md
```

## 免责声明

- 本工具仅供学习和参考，不构成投资建议
- 天天基金估值数据为平台估算，非基金公司正式净值
- 东方财富持仓数据来自定期报告，有滞后性
- 前十大持仓不能代表基金全部资产
- 估算结果存在误差，请谨慎参考
