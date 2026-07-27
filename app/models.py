import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, Float, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ApplicationStatus(enum.StrEnum):
    saved = "saved"
    reviewing = "reviewing"
    approved = "approved"
    applied = "applied"
    interview = "interview"
    rejected = "rejected"
    offer = "offer"
    withdrawn = "withdrawn"


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("normalized_company", "normalized_title", name="uq_job_identity"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str | None] = mapped_column(String(1000), unique=True, nullable=True)
    title: Mapped[str] = mapped_column(String(300))
    company: Mapped[str] = mapped_column(String(300))
    normalized_title: Mapped[str] = mapped_column(String(300))
    normalized_company: Mapped[str] = mapped_column(String(300))
    location: Mapped[str] = mapped_column(String(300), default="")
    description: Mapped[str] = mapped_column(Text)
    employment_type: Mapped[str] = mapped_column(String(100), default="")
    remote_status: Mapped[str] = mapped_column(String(100), default="")
    salary_or_rate: Mapped[str] = mapped_column(String(200), default="")
    score: Mapped[float] = mapped_column(Float, default=0)
    explanation: Mapped[str] = mapped_column(Text, default="{}")
    application_content: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[ApplicationStatus] = mapped_column(
        Enum(ApplicationStatus), default=ApplicationStatus.saved
    )
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    recruiter_details: Mapped[str] = mapped_column(Text, default="")
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True)
