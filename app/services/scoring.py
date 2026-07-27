from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

from app.profile import CandidateProfile


@dataclass
class ScoreResult:
    overall_score: int
    strengths: list[str]
    gaps: list[str]
    red_flags: list[str]
    recommendation: str


def _terms_found(terms: list[str], text: str) -> list[str]:
    lowered = text.casefold()
    return [term for term in terms if term.casefold() in lowered]


def score_job(
    job: object, profile: CandidateProfile, config_path: str = "config/scoring.yaml"
) -> ScoreResult:
    config = yaml.safe_load(Path(config_path).read_text())
    weights, penalties = config["weights"], config["penalties"]
    title = str(job.title)
    description = str(job.description)
    location = str(getattr(job, "location", ""))
    employment = str(getattr(job, "employment_type", ""))
    remote = str(getattr(job, "remote_status", ""))
    compensation = str(getattr(job, "salary_or_rate", ""))
    corpus = f"{title} {description} {location} {employment} {remote} {compensation}"
    strengths: list[str] = []
    gaps: list[str] = []
    red_flags: list[str] = []
    score = 0.0
    if any(
        role.casefold() in title.casefold() or title.casefold() in role.casefold()
        for role in profile.preferred_roles
    ):
        score += weights["title"]
        strengths.append("Target role title")
    else:
        gaps.append("Title is not an exact target-role match")
    skills = _terms_found(profile.skills, corpus)
    ratio = len(skills) / max(len(profile.skills), 1)
    score += weights["required_skills"] * ratio + weights["preferred_skills"] * ratio
    if skills:
        strengths.append("Skills matched: " + ", ".join(skills))
    missing = [skill for skill in profile.skills if skill not in skills]
    if missing:
        gaps.append("Profile skills not mentioned: " + ", ".join(missing[:6]))
    if any(word in title.casefold() for word in ("senior", "staff", "lead", "architect")):
        score += weights["seniority"]
        strengths.append("Seniority aligned")
    if _terms_found(profile.preferred_locations, location):
        score += weights["location"]
        strengths.append("Preferred location")
    else:
        gaps.append("Location requires review")
    if "remote" in corpus.casefold():
        score += weights["remote"]
        strengths.append("Remote work indicated")
    if _terms_found(profile.employment_preferences, employment):
        score += weights["employment"]
        strengths.append("Employment preference matched")
    if any(term in corpus.casefold() for term in ("bank", "financial", "fintech")):
        score += weights["financial_services"]
        strengths.append("Financial-services relevance")
    if compensation:
        score += weights["compensation"]
        strengths.append("Compensation disclosed; verify threshold")
    required = _terms_found(profile.required_keywords, corpus)
    score += weights["required_keywords"] * len(required) / max(len(profile.required_keywords), 1)
    missing_required = [word for word in profile.required_keywords if word not in required]
    if missing_required:
        score -= penalties["missing_mandatory_skill"] * len(missing_required)
        red_flags.append("Required keywords missing: " + ", ".join(missing_required))
    excluded = _terms_found(profile.excluded_keywords, corpus)
    if excluded:
        score -= penalties["excluded_keyword"] * len(excluded)
        red_flags.append("Excluded keywords: " + ", ".join(excluded))
    overall = round(max(0, min(100, score)))
    return ScoreResult(
        overall,
        strengths,
        gaps,
        red_flags,
        "Strong apply" if overall >= 75 else "Review" if overall >= 50 else "Skip",
    )


def result_dict(result: ScoreResult) -> dict[str, object]:
    return asdict(result)
