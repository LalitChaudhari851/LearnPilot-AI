"""
LangGraph Orchestrator — Multi-agent workflow pipeline.

Pipeline: Performance → Risk → Planning → Intervention → Reflection
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END

from backend.agents.performance_agent import PerformanceAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.intervention_agent import InterventionAgent
from backend.agents.reflection_agent import ReflectionAgent


# ── Workflow State ──────────────────────────────────────────────────

class LearningState(TypedDict, total=False):
    """State that flows through the agent pipeline."""
    # Input
    student_id: str
    scores: list[dict]
    attendance: float
    quiz_scores: float
    assignment_completion: float
    study_hours: float
    previous_scores: list[dict] | None

    # Agent outputs
    performance: dict
    risk: dict
    interventions: dict
    reflection: dict | None


# ── Agent Instances ─────────────────────────────────────────────────

_performance_agent = PerformanceAgent()
_risk_agent = RiskAgent()
_intervention_agent = InterventionAgent()
_reflection_agent = ReflectionAgent()


# ── Node Functions ──────────────────────────────────────────────────

def performance_node(state: LearningState) -> dict:
    """Analyze student performance — identify weak/strong subjects."""
    result = _performance_agent.analyze_performance(state["scores"])

    all_scores = [s["score"] for s in state["scores"]]
    overall_avg = round(sum(all_scores) / len(all_scores), 2) if all_scores else 0

    return {
        "performance": {
            "student_id": state["student_id"],
            "weak_subjects": result["weak_subjects"],
            "strong_subjects": result["strong_subjects"],
            "overall_avg": overall_avg,
        }
    }


def risk_node(state: LearningState) -> dict:
    """Predict student failure risk using XGBoost."""
    perf = state["performance"]

    result = _risk_agent.predict_risk({
        "attendance": state["attendance"],
        "quiz_scores": state["quiz_scores"],
        "assignment_completion": state["assignment_completion"],
        "study_hours": state["study_hours"],
        "avg_score": perf["overall_avg"],
    })

    return {
        "risk": {
            "student_id": state["student_id"],
            **result,
        }
    }


def intervention_node(state: LearningState) -> dict:
    """Generate interventions based on risk and weak subjects."""
    perf = state["performance"]
    risk = state["risk"]

    result = _intervention_agent.generate_interventions(
        student_id=state["student_id"],
        weak_subjects=perf["weak_subjects"],
        risk_level=risk["risk_level"],
        risk_factors=risk["risk_factors"],
    )

    return {"interventions": result}


def reflection_node(state: LearningState) -> dict:
    """Evaluate improvement if previous scores are available."""
    previous = state.get("previous_scores")
    if not previous:
        return {"reflection": None}

    result = _reflection_agent.evaluate_improvement(
        current_scores=state["scores"],
        previous_scores=previous,
    )
    result["student_id"] = state["student_id"]

    return {"reflection": result}


# ── Build Graph ─────────────────────────────────────────────────────

workflow = StateGraph(LearningState)

workflow.add_node("performance", performance_node)
workflow.add_node("risk", risk_node)
workflow.add_node("intervention", intervention_node)
workflow.add_node("reflection", reflection_node)

workflow.set_entry_point("performance")

workflow.add_edge("performance", "risk")
workflow.add_edge("risk", "intervention")
workflow.add_edge("intervention", "reflection")
workflow.add_edge("reflection", END)

graph = workflow.compile()
