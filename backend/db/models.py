"""SQLAlchemy ORM models for LearnPilot AI.

Tables
------
- students        – core student profile
- scores          – per-subject score entries
- interventions   – recommended actions for at-risk students
- risk_reports    – ML-generated risk assessments
- study_plans     – personalised weekly study schedules
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Float, Text, Enum,
    DateTime, ForeignKey, JSON,
)
from sqlalchemy.orm import relationship

from backend.db.database import Base


# ── Enums ────────────────────────────────────────────────────────────

class RiskLevelEnum(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InterventionTypeEnum(str, enum.Enum):
    EXTRA_QUIZ = "extra_quiz"
    REVISION_SESSION = "revision_session"
    TUTOR_RECOMMENDATION = "tutor_recommendation"
    PRACTICE_SET = "practice_set"
    PARENT_NOTIFICATION = "parent_notification"


# ── Models ───────────────────────────────────────────────────────────

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(32), unique=True, nullable=False, index=True)
    name = Column(String(128), nullable=False)
    attendance = Column(Float, default=0.0)
    quiz_scores = Column(Float, default=0.0)
    assignment_completion = Column(Float, default=0.0)
    study_hours = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    scores = relationship("Score", back_populates="student", cascade="all, delete-orphan")
    interventions = relationship("Intervention", back_populates="student", cascade="all, delete-orphan")
    risk_reports = relationship("RiskReport", back_populates="student", cascade="all, delete-orphan")
    study_plans = relationship("StudyPlan", back_populates="student", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Student {self.student_id} – {self.name}>"


class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(32), ForeignKey("students.student_id"), nullable=False, index=True)
    subject = Column(String(64), nullable=False)
    score = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="scores")

    def __repr__(self):
        return f"<Score {self.student_id} {self.subject}={self.score}>"


class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(32), ForeignKey("students.student_id"), nullable=False, index=True)
    action_type = Column(Enum(InterventionTypeEnum), nullable=False)
    subject = Column(String(64), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(Integer, default=3)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="interventions")

    def __repr__(self):
        return f"<Intervention {self.student_id} {self.action_type.value}>"


class RiskReport(Base):
    __tablename__ = "risk_reports"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(32), ForeignKey("students.student_id"), nullable=False, index=True)
    failure_probability = Column(Float, nullable=False)
    risk_level = Column(Enum(RiskLevelEnum), nullable=False)
    risk_factors = Column(JSON, default=list)
    generated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="risk_reports")

    def __repr__(self):
        return f"<RiskReport {self.student_id} {self.risk_level.value}>"


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(32), ForeignKey("students.student_id"), nullable=False, index=True)
    weak_subjects = Column(JSON, default=list)
    weekly_schedule = Column(JSON, default=dict)
    recommendations = Column(JSON, default=list)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="study_plans")

    def __repr__(self):
        return f"<StudyPlan {self.student_id}>"
