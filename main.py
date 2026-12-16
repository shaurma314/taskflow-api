from fastapi import Depends
from connection import get_db
import fastapi
from sqlalchemy import select
from routers.auth import router as router_auth
from routers.users import get_router
from routers.projects import router as router_projects
from routers.tasks import router as router_tasks

app = fastapi.FastAPI()
app.include_router(router_auth)
app.include_router(get_router)
app.include_router(router_projects)
app.include_router(router_tasks)


@app.get("/health")
def get_health():
    return {"status": "ok"}


@app.get("/health/db")
async def get_healthdb(db=Depends(get_db)):
    result = (await db.execute(select(1))).scalar_one()
    return {"database": "ok"}
    