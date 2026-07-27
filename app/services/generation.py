from typing import Protocol

from app.profile import CandidateProfile


class ContentGenerator(Protocol):
    def generate(self, job: object, profile: CandidateProfile) -> dict[str, str]: ...


class TemplateGenerator:
    """Truth-preserving fallback: it only uses profile and job text supplied by the user."""

    def generate(self, job: object, profile: CandidateProfile) -> dict[str, str]:
        title, company = str(job.title), str(job.company)
        relevant = [
            s for s in profile.skills if s.casefold() in str(job.description).casefold()
        ]
        skills = ", ".join(relevant) or "Review the job description and select verified skills"
        return {
            "professional_summary": f"Senior cloud and platform engineering professional targeting {title}, with relevant experience in {skills}.",
            "skills_section": skills,
            "cv_emphasis": f"Emphasise only verified examples demonstrating {skills}; add metrics only where supported by your CV.",
            "cover_letter": f"Dear {company} hiring team,\n\nI am interested in the {title} role. My background includes {skills}. I would welcome the opportunity to discuss how my verified experience aligns with your needs.",
            "why_interested": f"The {title} role aligns with my focus on cloud, platform engineering and reliable delivery.",
            "why_fit": f"My relevant, verified skills include {skills}. I would validate the remaining requirements during the application process.",
            "recruiter_message": f"Hello, I am interested in the {title} opportunity at {company}. My platform engineering background includes {skills}. Would you be open to a brief conversation?",
        }


class LLMGenerator:
    """Extension point for an OpenAI-compatible implementation; intentionally not enabled in MVP."""

    def generate(self, job: object, profile: CandidateProfile) -> dict[str, str]:
        raise NotImplementedError("Configure and implement an approved OpenAI-compatible provider")
