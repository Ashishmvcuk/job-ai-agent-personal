from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models import ApplicationStatus


class JobCreate(BaseModel):
    url: HttpUrl | None = None
    title: str = Field(min_length=2, max_length=300)
    company: str = Field(min_length=1, max_length=300)
    location: str = ""
    description: str = Field(min_length=10)
    employment_type: str = ""
    remote_status: str = ""
    salary_or_rate: str = ""


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str | None
    title: str
    company: str
    location: str
    score: float
    status: ApplicationStatus


class StatusUpdate(BaseModel):
    status: ApplicationStatus
    notes: str | None = None
