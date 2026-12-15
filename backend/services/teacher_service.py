"""Teacher Service — Business logic for teacher analytics endpoints."""

import json
from pathlib import Path

from backend.agents.teacher_analytics_agent import TeacherAnalyticsAgent
from backend.agents.exam_strategy_agent import ExamStrategyAgent
from backend.services.concept_graph_service import ConceptGraphService
from backend.services.student_service import run_full_pipeline

# Shared instances
teacher_agent = TeacherAnalyticsAgent()
exam_agent = ExamStrategyAgent()
concept_graph = ConceptGraphService()

DATA_PATH_REALISTIC = Path(__file__).resolve().parent.parent.parent / "data" / "realistic_students.json"
DATA_PATH_SAMPLE = Path(__file__).resolve().parent.parent.parent / "data" / "sample_students.json"


def _load_students() -> list[dict]:
    """Load students, preferring the realistic dataset."""
    path = DATA_PATH_REALISTIC if DATA_PATH_REALISTIC.exists() else DATA_PATH_SAMPLE
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    # Normalize: realistic dataset may have different keys
    students = []
    for s in raw:
        # Ensure 'scores' is in the [{subject, score}, ...] format
        scores = s.get("scores", [])
        if not scores and "semesters" in s:
            # Build scores from latest semester
            latest = s["semesters"][-1] if s["semesters"] else {}
            scores = [{"subject": subj, "score": sc} for subj, sc in latest.get("scores", {}).items()]

        students.append({
            "student_id": s["student_id"],
            "name": s["name"],
            "scores": scores,
            "attendance": s.get("attendance", 70),
            "quiz_scores": s.get("quiz_scores", s.get("avg_score", 50)),
            "assignment_completion": s.get("assignment_completion", 60),
            "study_hours": s.get("study_hours", 10),
        })
    return students


def get_teacher_analytics(students: list[dict] | None = None) -> dict:
    """Generate class-level analytics for teachers."""
    if students is None:
        students = _load_students()
    return teacher_agent.analyze_class(students)


def get_student_dashboard(student_id: str) -> dict:
    """
    Aggregate all student data for the dashboard.

    Returns performance, risk, interventions, and concept gaps.
    """
    students = _load_students()

    student = next((s for s in students if s["student_id"] == student_id), None)
    if student is None:
        return {"error": f"Student {student_id} not found"}

    # Run full pipeline
    scores = student["scores"]
    pipeline_result = run_full_pipeline(
        student_id=student["student_id"],
        scores=scores,
        attendance=student["attendance"],
        quiz_scores=student["quiz_scores"],
        assignment_completion=student["assignment_completion"],
        study_hours=student["study_hours"],
    )

    # Get concept gaps for weak subjects
    weak_subjects = list(pipeline_result["performance"]["weak_subjects"].keys())
    concept_gaps = concept_graph.find_prerequisite_gaps(weak_subjects)

    # Generate exam plan for weak subjects
    subject_scores = {}
    from pandas import DataFrame
    df = DataFrame(scores)
    for subj, grp in df.groupby("subject"):
        subject_scores[subj] = round(grp["score"].mean(), 2)

    exam_plan = exam_agent.create_exam_plan(
        exam_days_remaining=14,
        weak_subjects=weak_subjects,
        all_subject_scores=subject_scores,
        student_id=student_id,
    )

    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "attendance": student["attendance"],
        "quiz_scores": student["quiz_scores"],
        "assignment_completion": student["assignment_completion"],
        "study_hours": student["study_hours"],
        "performance": pipeline_result["performance"],
        "risk": pipeline_result["risk"],
        "interventions": pipeline_result["interventions"],
        "concept_gaps": concept_gaps,
        "exam_plan": exam_plan,
    }


def create_exam_plan(
    exam_days_remaining: int,
    weak_subjects: list[str],
    all_subject_scores: dict[str, float] | None = None,
    student_id: str | None = None,
) -> dict:
    """Generate an exam revision schedule."""
    return exam_agent.create_exam_plan(
        exam_days_remaining=exam_days_remaining,
        weak_subjects=weak_subjects,
        all_subject_scores=all_subject_scores,
        student_id=student_id,
    )
