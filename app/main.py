import json
import logging
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import ApplicationStatus, Job
from app.profile import load_profile
from app.schemas import JobCreate, JobRead, StatusUpdate
from app.services.jobs import create_job, import_csv, update_status

logging.basicConfig(
    level=get_settings().log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger(__name__)
app = FastAPI(title="Personal Job Agent", version="0.1.0")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(engine)
    logger.info("application_started")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/jobs", response_model=list[JobRead])
def api_jobs(
    min_score: float = 0,
    status: ApplicationStatus | None = None,
    location: str | None = None,
    company: str | None = None,
    employment_type: str | None = None,
    remote_status: str | None = None,
    db: Session = Depends(get_db),
) -> list[Job]:
    query = select(Job).where(Job.score >= min_score)
    for column, value in (
        (Job.location, location),
        (Job.company, company),
        (Job.employment_type, employment_type),
        (Job.remote_status, remote_status),
    ):
        if value:
            query = query.where(column.ilike(f"%{value}%"))
    if status:
        query = query.where(Job.status == status)
    return list(db.scalars(query.order_by(Job.score.desc())).all())


@app.post("/api/jobs", response_model=JobRead, status_code=201)
def api_add_job(payload: JobCreate, db: Session = Depends(get_db)) -> Job:
    return create_job(db, payload)


@app.patch("/api/jobs/{job_id}/status", response_model=JobRead)
def api_status(job_id: int, payload: StatusUpdate, db: Session = Depends(get_db)) -> Job:
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return update_status(db, job, payload.status, payload.notes)


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    counts = {
        "total": db.scalar(select(func.count(Job.id))) or 0,
        "strong": db.scalar(select(func.count(Job.id)).where(Job.score >= 75)) or 0,
        "applied": db.scalar(
            select(func.count(Job.id)).where(Job.status == ApplicationStatus.applied)
        )
        or 0,
        "interviews": db.scalar(
            select(func.count(Job.id)).where(Job.status == ApplicationStatus.interview)
        )
        or 0,
        "review": db.scalar(
            select(func.count(Job.id)).where(Job.status == ApplicationStatus.reviewing)
        )
        or 0,
    }
    jobs = db.scalars(select(Job).order_by(Job.discovered_at.desc()).limit(10)).all()
    return templates.TemplateResponse(request, "dashboard.html", {"counts": counts, "jobs": jobs})


@app.get("/jobs", response_class=HTMLResponse)
def jobs_page(
    request: Request,
    min_score: float = 0,
    location: str = "",
    company: str = "",
    status: str = "",
    employment_type: str = "",
    remote_status: str = "",
    db: Session = Depends(get_db),
) -> HTMLResponse:
    query = select(Job).where(Job.score >= min_score)
    for column, value in (
        (Job.location, location),
        (Job.company, company),
        (Job.employment_type, employment_type),
        (Job.remote_status, remote_status),
    ):
        if value:
            query = query.where(column.ilike(f"%{value}%"))
    if status:
        query = query.where(Job.status == ApplicationStatus(status))
    return templates.TemplateResponse(
        request,
        "jobs.html",
        {"jobs": db.scalars(query.order_by(Job.score.desc())).all(), "statuses": ApplicationStatus},
    )


@app.get("/jobs/new", response_class=HTMLResponse)
def new_job(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "new_job.html")


@app.post("/jobs/new")
def new_job_post(
    title: str = Form(),
    company: str = Form(),
    description: str = Form(),
    url: str = Form(""),
    location: str = Form(""),
    employment_type: str = Form(""),
    remote_status: str = Form(""),
    salary_or_rate: str = Form(""),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    job = create_job(
        db,
        JobCreate(
            title=title,
            company=company,
            description=description,
            url=url or None,
            location=location,
            employment_type=employment_type,
            remote_status=remote_status,
            salary_or_rate=salary_or_rate,
        ),
    )
    return RedirectResponse(f"/jobs/{job.id}", 303)


@app.post("/jobs/import")
async def csv_import(file: UploadFile = File(), db: Session = Depends(get_db)) -> RedirectResponse:
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(400, "Upload a CSV file")
    count, errors = import_csv(db, await file.read())
    logger.info("csv_import count=%s errors=%s", count, len(errors))
    return RedirectResponse(f"/jobs?imported={count}&errors={len(errors)}", 303)


@app.get("/jobs/{job_id}", response_class=HTMLResponse)
def job_detail(job_id: int, request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return templates.TemplateResponse(
        request,
        "detail.html",
        {
            "job": job,
            "explanation": json.loads(job.explanation),
            "content": json.loads(job.application_content),
            "statuses": ApplicationStatus,
        },
    )


@app.post("/jobs/{job_id}/status")
def job_status(
    job_id: int,
    status: ApplicationStatus = Form(),
    notes: str = Form(""),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    update_status(db, job, status, notes)
    return RedirectResponse(f"/jobs/{job_id}", 303)


@app.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "profile.html", {"profile": load_profile()})
