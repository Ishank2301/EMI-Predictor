import os
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(docs_url=None, redoc_url=None)
root = Path(__file__).resolve().parent


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10, prepare_threshold=None)


@app.get("/")
def index():
    return FileResponse(root / "index.html")


@app.get("/style.css")
def css():
    return FileResponse(root / "style.css")


@app.get("/app.js")
def script():
    return FileResponse(root / "app.js")


@app.get("/api/health")
def health():
    try:
        with database() as db:
            db.execute("SELECT 1 FROM requests_by_day LIMIT 1")
        return {"status": "ok", "database": "connected"}
    except (psycopg.Error, KeyError):
        raise HTTPException(503, "Database unavailable") from None


def count_run():
    # One row per UTC day. No user inputs, account identifiers or outputs.
    with database() as db:
        row = db.execute("""INSERT INTO requests_by_day(day,runs) VALUES ((now() at time zone 'UTC')::date,1)
            ON CONFLICT(day) DO UPDATE SET runs=requests_by_day.runs+1 RETURNING runs""").fetchone()
        return row[0]


@app.on_event("startup")
def schema():
    try:
        initialize_counter()
    except (psycopg.Error, KeyError):
        # Keep the service available to report a retryable outage.
        pass


def initialize_counter():
    with database() as db:
        db.execute("SELECT pg_advisory_xact_lock(597012)")
        db.execute("CREATE TABLE IF NOT EXISTS requests_by_day(day date PRIMARY KEY,runs bigint NOT NULL)")


def record_calculation():
    try:
        return count_run()
    except (psycopg.Error, KeyError):
        raise HTTPException(503, "Counter unavailable. Please retry.", headers={"Retry-After": "5"}) from None


def currency(value):
    return f"₹{value:,.2f}"


if __package__:
    from .loan import annuity_factor
else:
    from loan import annuity_factor


class Loan(BaseModel):
    amount: float = Field(ge=1, le=1e9)
    months: int = Field(ge=1, le=600)
    rate: float = Field(ge=0, le=100)
    budget: float = Field(ge=0, le=1e9)


@app.post("/api/calculate")
def calculate(data: Loan):
    factor = annuity_factor(data.rate, data.months)
    payment = data.amount / factor
    total = payment * data.months
    return {"rows": [
        ("Monthly payment", currency(payment)),
        ("Total interest", currency(max(0, total-data.amount))),
        ("Total payable", currency(total)),
        ("Principal at your budget", currency(data.budget*factor)),
        ("Monthly budget less payment", currency(data.budget-payment)),
    ], "runs": record_calculation()}
