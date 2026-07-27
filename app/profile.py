from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.config import get_settings


class CandidateProfile(BaseModel):
    name: str = "Candidate"
    years_experience: int = Field(ge=0)
    skills: list[str]
    preferred_roles: list[str]
    preferred_locations: list[str]
    employment_preferences: list[str]
    minimum_salary: int | None = None
    minimum_day_rate: int | None = None
    required_keywords: list[str] = []
    excluded_keywords: list[str] = []
    visa_constraints: str = ""


def load_profile(path: str | None = None) -> CandidateProfile:
    data = yaml.safe_load(Path(path or get_settings().profile_path).read_text())
    return CandidateProfile.model_validate(data)
