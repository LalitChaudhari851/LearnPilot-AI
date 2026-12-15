"""Celery background tasks for LearnPilot AI agents.

Tasks
-----
- **nightly_risk_analysis** — re-score every student's failure probability.
- **weekly_reflection_reports** — generate trend/reflection summaries.
- **pre_exam_planning** — build exam revision schedules for upcoming exams.

Usage
-----
Start the worker::

    celery -A backend.jobs.agent_jobs worker --loglevel=info

Start the beat scheduler::

    celery -A backend.jobs.agent_jobs beat --loglevel=info
"""

import os
from datetime import datetime, timezone

from celery import Celery
from celery.schedules import crontab

# ── Celery app ───────────────────────────────────────────────────────

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "learnpilot",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


# ── Beat schedule ────────────────────────────────────────────────────

celery_app.conf.beat_schedule = {
    "nightly-risk-analysis": {
        "task": "backend.jobs.agent_jobs.nightly_risk_analysis",
        "schedule": crontab(hour=2, minute=0),  # Every day at 02:00 UTC
    },
    "weekly-reflection-reports": {
        "task": "backend.jobs.agent_jobs.weekly_reflection_reports",
        "schedule": crontab(hour=6, minute=0, day_of_week="monday"),
    },
    "pre-exam-planning": {
        "task": "backend.jobs.agent_jobs.pre_exam_planning",
        "schedule": crontab(hour=8, minute=0, day_of_week="friday"),
    },
}


# ── Tasks ────────────────────────────────────────────────────────────

@celery_app.task(bind=True, name="backend.jobs.agent_jobs.nightly_risk_analysis")
def nightly_risk_analysis(self):
    """Re-run risk prediction for every student and store results.

    In production this would:
    1. Query all students from the database.
    2. Invoke RiskAgent for each student.
    3. Persist new RiskReport rows.
    """
    from backend.db.database import SessionLocal
    from backend.db.models import Student

    db = SessionLocal()
    try:
        students = db.query(Student).all()
        processed = 0
        for student in students:
            # Placeholder — integrate with RiskAgent.predict_risk() in production
            processed += 1
        return {
            "task": "nightly_risk_analysis",
            "students_processed": processed,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }
    finally:
        db.close()


@celery_app.task(bind=True, name="backend.jobs.agent_jobs.weekly_reflection_reports")
def weekly_reflection_reports(self):
    """Generate weekly reflection / trend reports for all students.

    In production this would:
    1. Fetch recent scores for each student.
    2. Invoke ReflectionAgent to compute trends.
    3. Store ReflectionResult summaries.
    """
    from backend.db.database import SessionLocal
    from backend.db.models import Student

    db = SessionLocal()
    try:
        students = db.query(Student).all()
        processed = 0
        for student in students:
            processed += 1
        return {
            "task": "weekly_reflection_reports",
            "students_processed": processed,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }
    finally:
        db.close()


@celery_app.task(bind=True, name="backend.jobs.agent_jobs.pre_exam_planning")
def pre_exam_planning(self):
    """Build personalised exam revision plans ahead of scheduled exams.

    In production this would:
    1. Identify students with upcoming exams.
    2. Use ExamStrategyAgent to generate plans.
    3. Store StudyPlan rows in the database.
    """
    from backend.db.database import SessionLocal
    from backend.db.models import Student

    db = SessionLocal()
    try:
        students = db.query(Student).all()
        processed = 0
        for student in students:
            processed += 1
        return {
            "task": "pre_exam_planning",
            "students_processed": processed,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }
    finally:
        db.close()
