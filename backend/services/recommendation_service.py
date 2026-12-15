"""Personalized Recommendation Engine for LearnPilot AI.

Aggregates signals from multiple agents and services to produce
ranked, categorized learning recommendations for each student.

Categories
----------
- **study_focus** — which subjects/concepts to prioritize
- **strategy** — study method recommendations (from RL optimizer)
- **resources** — suggested materials and activities
- **schedule** — time-management adjustments
- **intervention** — teacher/parent actions when auto-improvement isn't enough
"""

from __future__ import annotations

from datetime import datetime, timezone

from backend.agents.learning_optimizer_agent import LearningOptimizerAgent
from backend.services.behavior_analysis_service import BehaviorAnalysisService
from backend.services.concept_graph_service import ConceptGraphService

# ── Shared instances ─────────────────────────────────────────────────

_optimizer = LearningOptimizerAgent()
_behavior = BehaviorAnalysisService()
_concept_graph = ConceptGraphService()


class RecommendationService:
    """Generate holistic, prioritized recommendations for a student."""

    def get_recommendations(self, student_data: dict) -> dict:
        """Produce a full set of personalized recommendations.

        Parameters
        ----------
        student_data : dict
            Must contain: student_id, scores (list[dict]), attendance,
            quiz_scores, assignment_completion, study_hours.
            Optional: risk_level (str).

        Returns
        -------
        dict
            Categorized recommendations sorted by priority.
        """
        student_id = student_data.get("student_id", "unknown")

        # ── Gather signals ───────────────────────────────────────────
        scores = student_data.get("scores", [])
        avg_score = self._avg_score(scores)
        risk_level = student_data.get("risk_level", self._infer_risk(avg_score))
        study_hours = student_data.get("study_hours", 0)

        behavior = _behavior.analyze_behavior(student_data)
        optimizer_result = _optimizer.optimize_plan(
            avg_score=avg_score,
            risk_level=risk_level,
            study_hours=study_hours,
            exploit_only=True,
        )
        weak_subjects = self._find_weak_subjects(scores)
        concept_gaps = _concept_graph.find_prerequisite_gaps(weak_subjects)

        # ── Build recommendations ────────────────────────────────────
        recommendations: list[dict] = []

        # Study focus
        recommendations.extend(self._study_focus_recs(weak_subjects, concept_gaps))

        # Strategy from RL optimizer
        recommendations.append({
            "category": "strategy",
            "priority": 2,
            "title": f"Recommended study strategy: {optimizer_result['recommended_action'].replace('_', ' ').title()}",
            "description": self._strategy_description(optimizer_result["recommended_action"]),
            "source": "rl_optimizer",
        })

        # Behavior-based recs
        recommendations.extend(self._behavior_recs(behavior))

        # Schedule adjustments
        recommendations.extend(self._schedule_recs(student_data, avg_score))

        # Intervention triggers
        recommendations.extend(self._intervention_recs(risk_level, avg_score, behavior))

        # Sort by priority (1 = highest)
        recommendations.sort(key=lambda r: r["priority"])

        return {
            "student_id": student_id,
            "avg_score": avg_score,
            "risk_level": risk_level,
            "engagement_level": behavior["engagement"]["level"],
            "total_recommendations": len(recommendations),
            "recommendations": recommendations,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    # ── Recommendation builders ──────────────────────────────────────

    @staticmethod
    def _study_focus_recs(weak_subjects: list[str], concept_gaps: dict) -> list[dict]:
        recs: list[dict] = []
        for i, subj in enumerate(weak_subjects[:3]):
            recs.append({
                "category": "study_focus",
                "priority": 1,
                "title": f"Focus on {subj}",
                "description": f"{subj} is one of your weakest subjects. "
                               f"Dedicate extra study sessions this week.",
                "source": "performance_analysis",
            })

        prereqs = concept_gaps.get("recommended_study_order", [])
        if prereqs:
            recs.append({
                "category": "study_focus",
                "priority": 1,
                "title": "Fill prerequisite gaps first",
                "description": (
                    f"Before tackling weak subjects, strengthen these prerequisites: "
                    f"{', '.join(prereqs[:5])}."
                ),
                "source": "concept_graph",
            })
        return recs

    @staticmethod
    def _strategy_description(action: str) -> str:
        descriptions = {
            "focus_weak_subjects": "Allocate 60%+ of study time to your weakest subjects with targeted practice.",
            "balanced_review": "Distribute study time evenly across all subjects, reviewing key concepts daily.",
            "practice_tests": "Take timed mock tests to build exam readiness and identify weak spots.",
            "spaced_repetition": "Use flashcards and spaced repetition tools (e.g. Anki) for long-term retention.",
            "intensive_tutoring": "Seek one-on-one tutoring for subjects where self-study hasn't improved scores.",
            "peer_study_groups": "Join or form a study group — teaching others reinforces your own understanding.",
            "concept_mapping": "Create visual concept maps linking related ideas across subjects.",
        }
        return descriptions.get(action, "Follow the recommended study strategy for optimal improvement.")

    @staticmethod
    def _behavior_recs(behavior: dict) -> list[dict]:
        recs: list[dict] = []
        for pattern in behavior.get("patterns", []):
            severity_priority = {"critical": 1, "warning": 2, "info": 4}
            recs.append({
                "category": "resources" if pattern["severity"] == "info" else "intervention",
                "priority": severity_priority.get(pattern["severity"], 3),
                "title": pattern["type"].replace("_", " ").title(),
                "description": pattern.get("recommendation", pattern["description"]),
                "source": "behavior_analysis",
            })
        return recs

    @staticmethod
    def _schedule_recs(data: dict, avg_score: float) -> list[dict]:
        recs: list[dict] = []
        hours = data.get("study_hours", 0)
        if hours < 10 and avg_score < 60:
            recs.append({
                "category": "schedule",
                "priority": 2,
                "title": "Increase weekly study hours",
                "description": (
                    f"Currently at {hours} hrs/week. Aim for at least 12–15 hrs "
                    f"to see meaningful score improvement."
                ),
                "source": "schedule_analysis",
            })
        if hours >= 20 and avg_score < 50:
            recs.append({
                "category": "schedule",
                "priority": 2,
                "title": "Optimize study quality over quantity",
                "description": (
                    "You're investing significant time but scores remain low. "
                    "Switch to active learning techniques instead of adding more hours."
                ),
                "source": "schedule_analysis",
            })
        return recs

    @staticmethod
    def _intervention_recs(risk_level: str, avg_score: float, behavior: dict) -> list[dict]:
        recs: list[dict] = []
        if risk_level in ("high", "critical"):
            recs.append({
                "category": "intervention",
                "priority": 1,
                "title": "Teacher / counselor check-in required",
                "description": (
                    f"Risk level is {risk_level} with avg score {avg_score:.0f}. "
                    f"Immediate teacher intervention recommended."
                ),
                "source": "risk_engine",
            })
        if behavior.get("engagement", {}).get("level") == "disengaged":
            recs.append({
                "category": "intervention",
                "priority": 1,
                "title": "Parent notification recommended",
                "description": "Student shows disengaged behavior patterns. Parental involvement may help.",
                "source": "behavior_analysis",
            })
        return recs

    # ── Helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _avg_score(scores: list[dict]) -> float:
        if not scores:
            return 0.0
        return round(sum(s.get("score", 0) for s in scores) / len(scores), 2)

    @staticmethod
    def _find_weak_subjects(scores: list[dict]) -> list[str]:
        from collections import defaultdict
        totals: dict[str, list[float]] = defaultdict(list)
        for s in scores:
            totals[s.get("subject", "Unknown")].append(s.get("score", 0))
        avgs = {subj: sum(vals) / len(vals) for subj, vals in totals.items()}
        return [subj for subj, avg in sorted(avgs.items(), key=lambda x: x[1]) if avg < 60]

    @staticmethod
    def _infer_risk(avg_score: float) -> str:
        if avg_score < 35:
            return "critical"
        if avg_score < 50:
            return "high"
        if avg_score < 65:
            return "medium"
        return "low"
