"""Student Service — Business logic layer connecting API to agents."""

from backend.agents.performance_agent import PerformanceAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.intervention_agent import InterventionAgent
from backend.agents.reflection_agent import ReflectionAgent
from backend.agents.orchestrator import graph, LearningState


# Shared agent instances
performance_agent = PerformanceAgent()
risk_agent = RiskAgent()
intervention_agent = InterventionAgent()
reflection_agent = ReflectionAgent()


def analyze_student_performance(scores: list[dict]) -> dict:
    """Run performance analysis on a list of scores."""
    result = performance_agent.analyze_performance(scores)
    all_scores_vals = [s["score"] for s in scores]
    overall_avg = round(sum(all_scores_vals) / len(all_scores_vals), 2) if all_scores_vals else 0
    result["overall_avg"] = overall_avg
    return result


def predict_student_risk(student_data: dict) -> dict:
    """Predict failure risk for a student."""
    return risk_agent.predict_risk(student_data)


def generate_student_interventions(
    student_id: str,
    weak_subjects: dict,
    risk_level: str,
    risk_factors: list[str],
) -> dict:
    """Generate intervention recommendations."""
    return intervention_agent.generate_interventions(
        student_id=student_id,
        weak_subjects=weak_subjects,
        risk_level=risk_level,
        risk_factors=risk_factors,
    )


def evaluate_student_reflection(
    current_scores: list[dict],
    previous_scores: list[dict],
) -> dict:
    """Evaluate performance trend over time."""
    return reflection_agent.evaluate_improvement(
        current_scores=current_scores,
        previous_scores=previous_scores,
    )


def run_full_pipeline(
    student_id: str,
    scores: list[dict],
    attendance: float,
    quiz_scores: float,
    assignment_completion: float,
    study_hours: float,
    previous_scores: list[dict] | None = None,
) -> dict:
    """
    Execute the full multi-agent pipeline via LangGraph.

    Returns combined results from all agents.
    """
    initial_state: LearningState = {
        "student_id": student_id,
        "scores": scores,
        "attendance": attendance,
        "quiz_scores": quiz_scores,
        "assignment_completion": assignment_completion,
        "study_hours": study_hours,
        "previous_scores": previous_scores,
    }

    result = graph.invoke(initial_state)

    return {
        "student_id": student_id,
        "performance": result.get("performance"),
        "risk": result.get("risk"),
        "interventions": result.get("interventions"),
        "reflection": result.get("reflection"),
    }
