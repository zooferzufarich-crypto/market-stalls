"""Report scheduling API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..database import get_session
from ..models import ReportJob
from ..schemas.report import ReportJobCreate, ReportJobRead, ReportJobUpdate
from ..services.reporting import trigger_report_generation

router = APIRouter(prefix="/reports/jobs", tags=["Reports"])


@router.post("", response_model=ReportJobRead, status_code=status.HTTP_201_CREATED)
async def create_report_job(
    payload: ReportJobCreate,
    session: AsyncSession = Depends(get_session),
) -> ReportJob:
    """Create new scheduled report job."""

    job = ReportJob.model_validate(payload)
    session.add(job)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await session.refresh(job)
    return job


@router.get("", response_model=list[ReportJobRead])
async def list_report_jobs(
    session: AsyncSession = Depends(get_session),
) -> list[ReportJob]:
    """List configured report jobs."""

    result = await session.execute(select(ReportJob).order_by(ReportJob.name))
    return list(result.scalars().all())


@router.patch("/{job_id}", response_model=ReportJobRead)
async def update_report_job(
    job_id: UUID,
    payload: ReportJobUpdate,
    session: AsyncSession = Depends(get_session),
) -> ReportJob:
    """Update report job attributes."""

    job = await session.get(ReportJob, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report job not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, key, value)

    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job


@router.post("/{job_id}/trigger", summary="Trigger report immediately")
async def trigger_report(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    """Trigger report generation now."""

    job = await session.get(ReportJob, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report job not found")

    task_id = await trigger_report_generation(job, session)
    return {"status": "scheduled", "task_id": task_id}
