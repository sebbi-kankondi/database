from fastapi import FastAPI

from app.api.routes_dashboard import router as dashboard_router
from app.api.routes_ingest import router as ingest_router
from app.api.routes_transactions import router as transactions_router
from app.db.models import Base
from app.db.session import engine
from app.jobs.scheduler import start_scheduler, stop_scheduler

app = FastAPI(title='Transport Fleet Database API', version='1.0.0')

app.include_router(ingest_router)
app.include_router(transactions_router)
app.include_router(dashboard_router)


@app.on_event('startup')
def startup():
    Base.metadata.create_all(bind=engine)
    start_scheduler()


@app.on_event('shutdown')
def shutdown():
    stop_scheduler()


@app.get('/health')
def health():
    return {'status': 'ok'}
