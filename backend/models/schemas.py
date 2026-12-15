"""Pydantic data models for LearnPilot AI."""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


# ── Score & Student Models ──────────────────────────────────────────

class ScoreEntry(BaseModel):
    """A single subject score record."""
    subject: str
    score: float = Field(ge=0, le=100)


class StudentRecord(BaseModel):
    """Complete student profile with academic and behavioral data."""
    student_id: str
    name: str
    scores: list[ScoreEntry]
    attendance: float = Field(ge=0, le=100, description="Attendance percentage")
    quiz_scores: float = Field(ge=0, le=100, description="Average quiz score")
    assignment_completion: float = Field(ge=0, le=100, description="Assignment completion %")
    study_hours: float = Field(ge=0, description="Weekly study hours")


# ── Agent Output Models ─────────────────────────────────────────────

class PerformanceReport(BaseModel):
    """Output from PerformanceAgent."""
    student_id: str
    weak_subjects: dict[str, float]
    strong_subjects: dict[str, float]
    overall_avg: float


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskReport(BaseModel):
    """Output from RiskAgent."""
    student_id: str
    failure_probability: float = Field(ge=0, le=1)
    risk_level: RiskLevel
    risk_factors: list[str]


class StudyPlan(BaseModel):
    """Output from PlanningAgent."""
    student_id: str
    weak_subjects: list[str]
    weekly_schedule: dict[str, list[str]]
    recommendations: list[str]


class InterventionType(str, Enum):
    EXTRA_QUIZ = "extra_quiz"
    REVISION_SESSION = "revision_session"
    TUTOR_RECOMMENDATION = "tutor_recommendation"
    PRACTICE_SET = "practice_set"
    PARENT_NOTIFICATION = "parent_notification"


class InterventionAction(BaseModel):
    """A single intervention recommendation."""
    action_type: InterventionType
    subject: str
    description: str
    priority: int = Field(ge=1, le=5, description="1=highest priority")


class InterventionReport(BaseModel):
    """Output from InterventionAgent."""
    student_id: str
    risk_level: RiskLevel
    actions: list[InterventionAction]


class TrendDirection(str, Enum):
    IMPROVING = "improving"
    DECLINING = "declining"
    STABLE = "stable"


class ReflectionResult(BaseModel):
    """Output from ReflectionAgent."""
    student_id: str
    trend: TrendDirection
    score_change: float
    improvement_subjects: list[str]
    declining_subjects: list[str]
    recommendation: str


# ── Pipeline Models ─────────────────────────────────────────────────

class PipelineRequest(BaseModel):
    """Full pipeline input."""
    student: StudentRecord
    previous_scores: list[ScoreEntry] | None = None


class PipelineResponse(BaseModel):
    """Full pipeline output combining all agent results."""
    performance: PerformanceReport
    risk: RiskReport
    interventions: InterventionReport
    reflection: ReflectionResult | None = None


# ── Phase 3 Models ──────────────────────────────────────────────────

class HighRiskStudent(BaseModel):
    """A student flagged as high risk in teacher analytics."""
    name: str
    student_id: str
    avg_score: float
    risk_level: str
    failure_probability: float


class TeacherAnalyticsReport(BaseModel):
    """Output from TeacherAnalyticsAgent."""
    class_size: int
    class_average: float
    avg_attendance: float
    avg_study_hours: float
    hardest_subject: str | None
    easiest_subject: str | None
    subject_averages: dict[str, float]
    high_risk_students: list[HighRiskStudent]


class ExamPlanRequest(BaseModel):
    """Input for exam strategy planning."""
    exam_days_remaining: int = Field(ge=1, le=90)
    weak_subjects: list[str]
    all_subject_scores: dict[str, float] | None = None
    student_id: str | None = None


class ExamDayPlan(BaseModel):
    """Plan for a single day in the exam schedule."""
    phase: str
    primary_subject: str
    tasks: list[str]


class ExamPlanResponse(BaseModel):
    """Output from ExamStrategyAgent."""
    student_id: str | None
    exam_days_remaining: int
    weak_subjects: list[str]
    strategy_summary: dict
    schedule: dict[str, ExamDayPlan]
    tips: list[str]


class ConceptNode(BaseModel):
    """A node in the concept knowledge graph."""
    id: str
    group: str


class ConceptEdge(BaseModel):
    """An edge representing a prerequisite relationship."""
    source: str = Field(alias="from")
    target: str = Field(alias="to")


class PrerequisiteCheck(BaseModel):
    """Result of checking readiness for a concept."""
    target: str
    is_ready: bool
    prerequisites: list[str]
    missing_prerequisites: list[str]
    readiness_pct: float
