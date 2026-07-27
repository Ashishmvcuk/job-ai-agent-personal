from app.database import Base, SessionLocal, engine
from app.schemas import JobCreate
from app.services.jobs import create_job

Base.metadata.create_all(engine)
with SessionLocal() as db:
    create_job(
        db,
        JobCreate(
            title="Senior Platform Engineer",
            company="Demo Financial Services",
            location="UK remote",
            description="Demo role using Kubernetes, Terraform, GCP, GitOps and observability in banking.",
            employment_type="contract outside IR35",
            remote_status="remote",
            salary_or_rate="£700/day",
        ),
    )
print("Demo job created")
