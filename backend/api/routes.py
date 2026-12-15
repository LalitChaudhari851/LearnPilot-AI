"""API Routes — REST endpoints for all LearnPilot AI agent capabilities."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.models.schemas import (
    ScoreEntry, StudentRecord, PipelineRequest, ExamPlanRequest,
)
from backend.services import student_service
from backend.services import teacher_service
from backend.services.concept_graph_service import ConceptGraphService

# Phase 6 & Phase 7 Imports
from ml.simulation.student_simulator import LearningSimulator
from ml.evaluation.model_evaluator import ModelEvaluator

from ml.datasets.dataset_loader import DatasetLoader
from ml.models.risk_model_v2 import RiskModelV2
from ml.graph.gnn_mastery_model import GNNMasteryPredictor
from ml.experiments.policy_experiments import PolicyExperiments
from reports.experiment_report_generator import ExperimentReportGenerator

router = APIRouter(prefix="/api", tags=["agents"])
_concept_graph = ConceptGraphService()

# Global instances for efficiency
_dataset_loader = DatasetLoader()
_gnn_predictor = GNNMasteryPredictor()


# ── Request Models ──────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    scores: list[ScoreEntry]


class RiskRequest(BaseModel):
    attendance: float
    quiz_scores: float
    assignment_completion: float
    study_hours: float
    avg_score: float


class InterventionRequest(BaseModel):
    student_id: str
    weak_subjects: dict[str, float]
    risk_level: str
    risk_factors: list[str]


class ReflectRequest(BaseModel):
    current_scores: list[ScoreEntry]
    previous_scores: list[ScoreEntry]


class TeacherAnalyticsRequest(BaseModel):
    students: list[StudentRecord] | None = None


class ReadinessRequest(BaseModel):
    target_concept: str
    strong_concepts: list[str]


# ── Phase 2 Endpoints ──────────────────────────────────────────────

@router.post("/analyze")
def analyze_performance(req: AnalyzeRequest):
    """Run performance analysis — identify weak/strong subjects."""
    scores = [s.model_dump() for s in req.scores]
    result = student_service.analyze_student_performance(scores)
    return {"status": "success", "data": result}


@router.post("/risk")
def predict_risk(req: RiskRequest):
    """Predict student failure probability using ML model."""
    result = student_service.predict_student_risk(req.model_dump())
    return {"status": "success", "data": result}


@router.post("/intervene")
def generate_interventions(req: InterventionRequest):
    """Generate targeted intervention recommendations."""
    result = student_service.generate_student_interventions(
        student_id=req.student_id,
        weak_subjects=req.weak_subjects,
        risk_level=req.risk_level,
        risk_factors=req.risk_factors,
    )
    return {"status": "success", "data": result}


@router.post("/reflect")
def evaluate_reflection(req: ReflectRequest):
    """Evaluate improvement by comparing current vs previous scores."""
    current = [s.model_dump() for s in req.current_scores]
    previous = [s.model_dump() for s in req.previous_scores]
    result = student_service.evaluate_student_reflection(current, previous)
    return {"status": "success", "data": result}


@router.post("/pipeline")
def run_pipeline(req: PipelineRequest):
    """Execute the full multi-agent pipeline (Performance → Risk → Intervention → Reflection)."""
    student = req.student
    scores = [s.model_dump() for s in student.scores]
    previous = [s.model_dump() for s in req.previous_scores] if req.previous_scores else None

    result = student_service.run_full_pipeline(
        student_id=student.student_id,
        scores=scores,
        attendance=student.attendance,
        quiz_scores=student.quiz_scores,
        assignment_completion=student.assignment_completion,
        study_hours=student.study_hours,
        previous_scores=previous,
    )
    return {"status": "success", "data": result}


# ── Phase 3 Endpoints ──────────────────────────────────────────────

@router.post("/teacher-analytics")
def get_teacher_analytics(req: TeacherAnalyticsRequest):
    """Analyze class-level data — identify struggling students, difficult subjects, and generate teacher insights."""
    students = None
    if req.students:
        students = [s.model_dump() for s in req.students]
    result = teacher_service.get_teacher_analytics(students)
    return {"status": "success", "data": result}


@router.post("/exam-plan")
def create_exam_plan(req: ExamPlanRequest):
    """Generate an optimized exam revision schedule."""
    result = teacher_service.create_exam_plan(
        exam_days_remaining=req.exam_days_remaining,
        weak_subjects=req.weak_subjects,
        all_subject_scores=req.all_subject_scores,
        student_id=req.student_id,
    )
    return {"status": "success", "data": result}


@router.get("/student-dashboard/{student_id}")
def get_student_dashboard(student_id: str):
    """Get aggregated dashboard data for a student (performance, risk, interventions, concept gaps, exam plan)."""
    result = teacher_service.get_student_dashboard(student_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"status": "success", "data": result}


@router.get("/concept-prerequisites")
def get_concept_graph():
    """Get the full concept dependency graph for visualization."""
    result = _concept_graph.get_full_graph()
    return {"status": "success", "data": result}


@router.post("/concept-readiness")
def check_concept_readiness(req: ReadinessRequest):
    """Check if a student is ready to learn a target concept based on their strong concepts."""
    result = _concept_graph.check_readiness(
        target_concept=req.target_concept,
        strong_concepts=req.strong_concepts,
    )
    return {"status": "success", "data": result}



# ── Student List Endpoints (Realistic Dataset) ────────────────────

import json as _json
from pathlib import Path as _Path

_REALISTIC_DATA_PATH = _Path(__file__).resolve().parent.parent.parent / "data" / "realistic_students.json"
_SAMPLE_DATA_PATH = _Path(__file__).resolve().parent.parent.parent / "data" / "sample_students.json"


def _load_all_students() -> list[dict]:
    """Load full student list, preferring realistic dataset."""
    path = _REALISTIC_DATA_PATH if _REALISTIC_DATA_PATH.exists() else _SAMPLE_DATA_PATH
    with open(path, encoding="utf-8") as f:
        return _json.load(f)


@router.get("/students")
def list_students(search: str = "", risk: str = "", limit: int = 50, offset: int = 0):
    """List students with optional search and risk filter. Paginated."""
    all_students = _load_all_students()
    filtered = all_students
    if search:
        q = search.lower()
        filtered = [s for s in filtered if q in s.get("name", "").lower() or q in s.get("student_id", "").lower()]
    if risk:
        filtered = [s for s in filtered if s.get("risk_level", "") == risk]
    total = len(filtered)
    page = filtered[offset: offset + limit]
    results = [{
        "student_id": s["student_id"], "name": s["name"],
        "grade": s.get("grade", ""), "school": s.get("school", ""),
        "attendance": s.get("attendance", 0), "avg_score": s.get("avg_score", 0),
        "risk_level": s.get("risk_level", "low"), "study_hours": s.get("study_hours", 0),
    } for s in page]
    return {"status": "success", "data": {"students": results, "total": total}}


@router.get("/students/{student_id}/detail")
def get_student_detail(student_id: str):
    """Get full data for a single student from the realistic dataset."""
    all_students = _load_all_students()
    student = next((s for s in all_students if s["student_id"] == student_id), None)
    if student is None:
        raise HTTPException(status_code=404, detail=f"Student {student_id} not found")
    return {"status": "success", "data": student}


# ── Phase 5 Endpoints ──────────────────────────────────────────────

from backend.agents.tutor_agent import TutorAgent
from backend.agents.learning_optimizer_agent import LearningOptimizerAgent
from backend.services.behavior_analysis_service import BehaviorAnalysisService
from backend.services.recommendation_service import RecommendationService
from backend.services.concept_graph_service import MasteryTracker

_tutor = TutorAgent()
_optimizer = LearningOptimizerAgent()
_behavior = BehaviorAnalysisService()
_recommender = RecommendationService()
_mastery = MasteryTracker(_concept_graph)


# ── Request models ──

class TutorExplainRequest(BaseModel):
    concept: str
    detail_level: str = "normal"


class TutorQuestionsRequest(BaseModel):
    concept: str
    count: int = 3
    difficulty: str | None = None


class TutorHintRequest(BaseModel):
    concept: str
    question: str = ""
    hint_level: int = 1


class OptimizerRequest(BaseModel):
    avg_score: float
    risk_level: str
    study_hours: float


class OptimizerOutcomeRequest(BaseModel):
    avg_score: float
    risk_level: str
    study_hours: float
    action_taken: str
    score_improvement: float
    new_avg_score: float
    new_risk_level: str
    new_study_hours: float


class MasteryUpdateRequest(BaseModel):
    student_id: str
    concept: str
    score: float


# ── Tutor endpoints ──

@router.post("/tutor/explain")
def tutor_explain(req: TutorExplainRequest):
    """Get an AI-generated explanation for a concept."""
    result = _tutor.explain_concept(req.concept, req.detail_level)
    return {"status": "success", "data": result}


@router.post("/tutor/questions")
def tutor_questions(req: TutorQuestionsRequest):
    """Generate practice questions for a concept."""
    result = _tutor.generate_questions(req.concept, req.count, req.difficulty)
    return {"status": "success", "data": result}


@router.post("/tutor/hint")
def tutor_hint(req: TutorHintRequest):
    """Get a progressive hint for a problem."""
    result = _tutor.provide_hint(req.concept, req.question, req.hint_level)
    return {"status": "success", "data": result}


# ── Optimizer endpoints ──

@router.post("/optimizer/recommend")
def optimizer_recommend(req: OptimizerRequest):
    """Get the RL-optimized study strategy recommendation."""
    result = _optimizer.optimize_plan(req.avg_score, req.risk_level, req.study_hours)
    return {"status": "success", "data": result}


@router.post("/optimizer/record-outcome")
def optimizer_record(req: OptimizerOutcomeRequest):
    """Record a study outcome to train the RL agent."""
    result = _optimizer.record_outcome(**req.model_dump())
    return {"status": "success", "data": result}


@router.get("/optimizer/policy")
def optimizer_policy():
    """View the current learned policy."""
    result = _optimizer.get_policy()
    return {"status": "success", "data": result}


# ── Behavior & Recommendations ──

@router.post("/behavior-analysis")
def analyze_behavior(req: StudentRecord):
    """Analyze a student's behavioral patterns and engagement."""
    result = _behavior.analyze_behavior(req.model_dump())
    return {"status": "success", "data": result}


@router.post("/recommendations")
def get_recommendations(req: StudentRecord):
    """Get personalized learning recommendations for a student."""
    result = _recommender.get_recommendations(req.model_dump())
    return {"status": "success", "data": result}


# ── Mastery tracking ──

@router.post("/mastery/update")
def update_mastery(req: MasteryUpdateRequest):
    """Update mastery level for a student on a concept."""
    result = _mastery.update_mastery(req.student_id, req.concept, req.score)
    return {"status": "success", "data": result}


@router.get("/mastery/{student_id}")
def get_mastery_report(student_id: str):
    """Get mastery report for a student across all tracked concepts."""
    result = _mastery.get_mastery_report(student_id)
    return {"status": "success", "data": result}


# ── Phase 6 Endpoints — Simulation & Evaluation ───────────────────

from ml.simulation.student_generator import generate_and_save
from ml.simulation.student_simulator import LearningSimulator
from ml.evaluation.model_evaluator import ModelEvaluator

_evaluator = ModelEvaluator()
_last_simulation: dict = {}  # cache last simulation result


class SimulationRequest(BaseModel):
    n_students: int = 50
    n_episodes: int = 20


@router.post("/simulation/run")
def run_simulation(req: SimulationRequest):
    """Run a learning simulation and return metrics."""
    global _last_simulation
    sim = LearningSimulator(seed=42)
    result = sim.run_simulation(n_students=req.n_students, n_episodes=req.n_episodes)
    _last_simulation = result

    # Also generate dataset CSV
    gen_stats = generate_and_save(n_students=req.n_students)

    return {"status": "success", "data": {
        "simulation": {
            "n_students": result["n_students"],
            "n_episodes": result["n_episodes"],
            "final_avg_score": result["final_avg_score"],
            "avg_improvement": result["avg_improvement"],
            "final_high_risk_count": result["final_high_risk_count"],
            "episode_rewards": result["episode_rewards"],
            "episode_avg_scores": result["episode_avg_scores"],
            "episode_risk_counts": result["episode_risk_counts"],
            "completed_at": result["completed_at"],
        },
        "dataset": gen_stats,
    }}


@router.get("/evaluation/risk-model")
def evaluate_risk_model():
    """Evaluate the risk prediction model and return metrics + ROC curve."""
    result = _evaluator.evaluate_risk_model(n_students=200)
    return {"status": "success", "data": result}


@router.get("/evaluation/rl-performance")
def evaluate_rl_performance():
    """Get RL optimizer performance from the last simulation."""
    global _last_simulation
    if not _last_simulation:
        # Run a quick simulation if none exists
        sim = LearningSimulator(seed=42)
        _last_simulation = sim.run_simulation(n_students=30, n_episodes=15)
    result = _evaluator.evaluate_rl_performance(_last_simulation)
    return {"status": "success", "data": result}


@router.get("/evaluation/student-improvement")
def get_student_improvement():
    """Get per-student improvement stats from the last simulation."""
    global _last_simulation
    if not _last_simulation:
        sim = LearningSimulator(seed=42)
        _last_simulation = sim.run_simulation(n_students=30, n_episodes=15)

    improvements = _last_simulation.get("student_improvements", [])
    scores = [s["improvement"] for s in improvements]

    return {"status": "success", "data": {
        "total_students": len(improvements),
        "avg_improvement": round(float(sum(scores) / max(len(scores), 1)), 2),
        "max_improvement": round(float(max(scores)), 2) if scores else 0,
        "min_improvement": round(float(min(scores)), 2) if scores else 0,
        "students_improved": sum(1 for s in scores if s > 0),
        "students_declined": sum(1 for s in scores if s < 0),
        "top_improvers": sorted(improvements, key=lambda x: x["improvement"], reverse=True)[:10],
    }}


# ── Phase 7 Endpoints — Research & Product Upgrade ───────────────────

class GNNPredictRequest(BaseModel):
    mastery_dict: dict[str, float]


class PolicyExperimentRequest(BaseModel):
    n_students: int = 50
    n_episodes: int = 20


@router.get("/research/dataset-stats")
def get_dataset_stats():
    """Load the OULAD-style dataset and return feature extraction statistics."""
    df = _dataset_loader.load_dataset(n_samples=1000)
    stats = _dataset_loader.get_dataset_stats(df)
    return {"status": "success", "data": stats}


@router.get("/research/model-comparison")
def compare_risk_models():
    """Train PyTorch NN, XGBoost, LightGBM and return evaluation metrics."""
    model_v2 = RiskModelV2()
    results = model_v2.run_comparison(n_samples=1000)
    return {"status": "success", "data": results}


@router.post("/research/gnn-predict")
def predict_mastery_gnn(req: GNNPredictRequest):
    """Run PyTorch Geometric inference on the concept prerequisite graph."""
    result = _gnn_predictor.predict_mastery_gaps(req.mastery_dict)
    return {"status": "success", "data": result}


@router.post("/research/run-policy-experiment")
def run_policy_experiment(req: PolicyExperimentRequest):
    """Simulate a RL cohort vs Baseline and generate a markdown report."""
    experiments = PolicyExperiments()
    results = experiments.run_comparison(n_students=req.n_students, n_episodes=req.n_episodes)
    
    report_generator = ExperimentReportGenerator()
    report_path = report_generator.generate_policy_comparison_report(results)
    
    return {"status": "success", "data": {
        "summary": results["summary"],
        "report_generated_at": str(report_path)
    }}
