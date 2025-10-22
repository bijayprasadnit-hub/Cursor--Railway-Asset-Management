from fastapi import FastAPI

from app.db import init_db
from app.routers import assets, staff, inventory, defects

app = FastAPI(title="Railway Asset Management")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.on_event("startup")
def on_startup() -> None:
    init_db()


app.include_router(assets.router, prefix="/assets", tags=["assets"])
app.include_router(staff.router, prefix="/staff", tags=["staff"])
app.include_router(inventory.router, prefix="/inventory", tags=["inventory"])
app.include_router(defects.router, prefix="/defects", tags=["defects"])
