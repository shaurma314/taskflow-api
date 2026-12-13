from fastapi import Depends
from connection import get_db
import fastapi
from sqlalchemy import select
from routers.auth import router as router_auth
from routers.users import get_router

app = fastapi.FastAPI()
app.include_router(router_auth)
app.include_router(get_router)


@app.get("/health")
def get_health():
    return {"status": "ok"}


@app.get("/health/db")
async def get_healthdb(db=Depends(get_db)):
    result = (await db.execute(select(1))).scalar_one()
    return {"database": "ok"}
    