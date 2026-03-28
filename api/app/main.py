import os
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import generate_company_report
from .auth import STATIC_TOKEN, get_current_user, validate_login
from .database import Base, engine, get_db
from .models import CompanyRun
from .schemas import (
    CompanyCreateRequest,
    CompanyRunOut,
    LoginRequest,
    TokenResponse,
)

load_dotenv()

app = FastAPI(title="Revo Case API", version="1.0.0")

ui_origin = os.getenv("UI_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ui_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/auth/login")
def login(payload: LoginRequest) -> TokenResponse:
    if not validate_login(payload.username, payload.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    return TokenResponse(access_token=STATIC_TOKEN)


@app.get("/companies/history", response_model=list[CompanyRunOut])
def get_history(
    _: Annotated[str, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[CompanyRun]:
    return db.query(CompanyRun).order_by(CompanyRun.created_at.desc()).all()


@app.post("/companies/create", response_model=CompanyRunOut)
def create_company(
    payload: CompanyCreateRequest,
    _: Annotated[str, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyRun:
    try:
        report = generate_company_report(
            payload.company_name,
            payload.hq_info,
            payload.website,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI generation failed: {exc}",
        ) from exc

    company_run = CompanyRun(
        company_name=payload.company_name,
        hq_info=payload.hq_info,
        website=payload.website,
        main_summary=report["main_summary"],
        competitors=report["competitors"],
    )
    db.add(company_run)
    db.commit()
    db.refresh(company_run)
    return company_run
