from types import SimpleNamespace

from app.profile import load_profile
from app.services.scoring import score_job


def test_excluded_keyword_creates_red_flag():
    job = SimpleNamespace(
        title="Graduate Cloud Engineer",
        description="Unpaid cloud internship",
        location="UK",
        employment_type="",
        remote_status="",
        salary_or_rate="",
    )
    result = score_job(job, load_profile())
    assert result.red_flags
    assert result.recommendation == "Skip"
    assert 0 <= result.overall_score <= 100
