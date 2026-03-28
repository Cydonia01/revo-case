from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Integer, String

from .database import Base


class CompanyRun(Base):
    __tablename__ = "company_runs"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    hq_info = Column(String(255), nullable=False)
    website = Column(String(255), nullable=False)
    main_summary = Column(JSON, nullable=False)
    competitors = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
