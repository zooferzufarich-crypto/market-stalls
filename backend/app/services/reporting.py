"""Reporting service stubs."""

from __future__ import annotations

from datetime import datetime

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import ReportJob, SyncEvent


async def trigger_report_generation(
    report_job: ReportJob,
    session: AsyncSession,
) -> str:
    """Trigger report generation and enqueue sync event. Returns task identifier."""

    task_id = f"report-{report_job.id}-{int(datetime.utcnow().timestamp())}"
    logger.bind(
        job_id=str(report_job.id),
        channel=report_job.channel,
        destination=report_job.destination,
        task_id=task_id,
    ).info("Scheduling report generation")

    sync_event = SyncEvent(
        entity="report",
        payload=f'{{"job_id": "{report_job.id}", "task_id": "{task_id}"}}',
    )
    session.add(sync_event)
    report_job.last_run_at = datetime.utcnow()
    session.add(report_job)
    await session.commit()
    return task_id
