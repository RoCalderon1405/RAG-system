from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import get_settings


class HealthResponse(BaseModel):
    status: Literal["ok"]


app = FastAPI(title=get_settings().app_name)


@app.get("/health")
async def health() -> HealthResponse:
    return HealthResponse(status="ok")
