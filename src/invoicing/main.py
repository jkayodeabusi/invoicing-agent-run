from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api import auth, invoices
from .seed import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="invoicing-service", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(invoices.router)
