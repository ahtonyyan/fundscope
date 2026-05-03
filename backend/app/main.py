from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import dashboard, watchlist, funds, stocks, tasks

app = FastAPI(title="FundScope API", version="1.0.0", description="基金透镜 - A股基金实时估值与重仓股追踪")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(watchlist.router)
app.include_router(funds.router)
app.include_router(stocks.router)
app.include_router(tasks.router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {"name": "FundScope API", "version": "1.0.0", "status": "running"}


@app.get("/api/task-logs")
def get_task_logs(limit: int = 20):
    from app.database import SessionLocal
    from app.models import TaskLog
    db = SessionLocal()
    try:
        logs = db.query(TaskLog).order_by(TaskLog.started_at.desc()).limit(limit).all()
        return [
            {
                "id": l.id, "task_name": l.task_name, "status": l.status,
                "success_count": l.success_count, "fail_count": l.fail_count,
                "message": l.message,
                "started_at": str(l.started_at) if l.started_at else "",
                "finished_at": str(l.finished_at) if l.finished_at else "",
            } for l in logs
        ]
    finally:
        db.close()
