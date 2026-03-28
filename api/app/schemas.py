from datetime import datetime

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CompanyCreateRequest(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    hq_info: str = Field(min_length=1, max_length=255)
    website: str = Field(min_length=1, max_length=255)


class CompetitorOut(BaseModel):
    name: str
    summary: list[str]


class CompanyRunOut(BaseModel):
    id: int
    company_name: str
    hq_info: str
    website: str
    main_summary: list[str]
    competitors: list[CompetitorOut]
    created_at: datetime

    class Config:
        from_attributes = True
