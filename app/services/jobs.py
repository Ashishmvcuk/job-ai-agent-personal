import csv
import io
import json
import re
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import ApplicationStatus, Job
from app.profile import load_profile
from app.schemas import JobCreate
from app.services.generation import TemplateGenerator
from app.services.scoring import result_dict, score_job


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def create_job(db: Session, payload: JobCreate) -> Job:
    url = str(payload.url) if payload.url else None
    duplicate = db.scalar(
        select(Job).where(
            or_(
                Job.url == url if url else False,
                (Job.normalized_company == normalize(payload.company))
                & (Job.normalized_title == normalize(payload.title)),
            )
        )
    )
    if duplicate:
        raise HTTPException(409, "A job with this URL or company/title already exists")
    job = Job(
        **payload.model_dump(exclude={"url"}),
        url=url,
        normalized_company=normalize(payload.company),
        normalized_title=normalize(payload.title),
    )
    profile = load_profile()
    result = score_job(job, profile)
    job.score = result.overall_score
    job.explanation = json.dumps(result_dict(result))
    job.application_content = json.dumps(TemplateGenerator().generate(job, profile))
    db.add(job)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Duplicate job") from exc
    db.refresh(job)
    return job


def import_csv(db: Session, content: bytes) -> tuple[int, list[str]]:
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    count = 0
    errors = []
    for row_number, row in enumerate(reader, 2):
        try:
            create_job(db, JobCreate.model_validate(row))
            count += 1
        except Exception as exc:
            errors.append(f"Row {row_number}: {exc}")
    return count, errors


def update_status(
    db: Session, job: Job, status: ApplicationStatus, notes: str | None = None
) -> Job:
    # The applied state is a user-recorded fact; this app never submits an application.
    job.status = status
    if status == ApplicationStatus.applied and not job.applied_at:
        job.applied_at = datetime.utcnow()
    if notes is not None:
        job.notes = notes
    db.commit()
    db.refresh(job)
    return job
