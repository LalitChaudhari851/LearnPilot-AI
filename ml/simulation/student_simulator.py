"""Learning Simulation Engine for LearnPilot AI.

Simulates learning episodes where students interact with the platform:
state → RL optimizer recommends strategy → intervention → scores updated → reward.
"""

from __future__ import annotations

import numpy as np
from datetime import datetime, timezone

from backend.agents.learning_optimizer_agent import LearningOptimizerAgent


# Strategy effectiveness multipliers — how much each strategy helps per episode
_STRATEGY_EFFECTS: dict[str, float] = {
    "focus_weak_subjects": 3.5,
    "balanced_review": 2.0,
    "practice_tests": 3.0,
    "spaced_repetition": 2.8,
    "intensive_tutoring": 4.0,
    "peer_study_groups": 2.2,
    "concept_mapping": 2.5,
}


class LearningSimulator:
    """Run multi-episode learning simulations tracking RL policy improvement."""

    def __init__(self, seed: int = 42):
        self.rng = np.random.RandomState(seed)
        self.optimizer = LearningOptimizerAgent()

    def run_simulation(
        self,
        n_students: int = 50,
        n_episodes: int = 20,
    ) -> dict:
        """Simulate learning for *n_students* over *n_episodes*.

        Returns episode-level and aggregate metrics.
        """
        episode_rewards: list[float] = []
        episode_avg_scores: list[float] = []
        episode_risk_counts: list[int] = []
        student_improvements: list[dict] = []

        # Initialize student pool
        students = self._init_students(n_students)

        for ep in range(n_episodes):
            ep_reward_total = 0.0
            for s in students:
                # 1. RL optimizer recommends strategy
                rec = self.optimizer.optimize_plan(
                    avg_score=s["avg_score"],
                    risk_level=s["risk_level"],
                    study_hours=s["study_hours"],
                )
                action = rec["recommended_action"]

                # 2. Simulate intervention effect
                effect = _STRATEGY_EFFECTS.get(action, 2.0)
                noise = self.rng.normal(0, 2)
                improvement = effect + noise
                # Weaker students benefit more (diminishing returns for top students)
                improvement *= max(0.3, (100 - s["avg_score"]) / 80)

                old_score = s["avg_score"]
                old_risk = s["risk_level"]
                s["avg_score"] = float(np.clip(s["avg_score"] + improvement, 0, 100))
                s["study_hours"] = float(np.clip(s["study_hours"] + self.rng.uniform(-0.5, 1), 2, 28))
                s["risk_level"] = self._compute_risk(s["avg_score"])

                # 3. Record outcome (trains the Q-table)
                self.optimizer.record_outcome(
                    avg_score=old_score,
                    risk_level=old_risk,
                    study_hours=s["study_hours"],
                    action_taken=action,
                    score_improvement=improvement,
                    new_avg_score=s["avg_score"],
                    new_risk_level=s["risk_level"],
                    new_study_hours=s["study_hours"],
                )
                ep_reward_total += improvement

            avg_score = float(np.mean([s["avg_score"] for s in students]))
            high_risk = sum(1 for s in students if s["risk_level"] in ("high", "critical"))
            episode_rewards.append(round(ep_reward_total / n_students, 4))
            episode_avg_scores.append(round(avg_score, 2))
            episode_risk_counts.append(high_risk)

        # Build per-student improvement summary
        for s in students:
            student_improvements.append({
                "student_id": s["id"],
                "initial_score": s["initial_score"],
                "final_score": round(s["avg_score"], 2),
                "improvement": round(s["avg_score"] - s["initial_score"], 2),
                "final_risk": s["risk_level"],
            })

        return {
            "n_students": n_students,
            "n_episodes": n_episodes,
            "episode_rewards": episode_rewards,
            "episode_avg_scores": episode_avg_scores,
            "episode_risk_counts": episode_risk_counts,
            "final_avg_score": round(float(np.mean([s["avg_score"] for s in students])), 2),
            "avg_improvement": round(
                float(np.mean([si["improvement"] for si in student_improvements])), 2
            ),
            "final_high_risk_count": episode_risk_counts[-1] if episode_risk_counts else 0,
            "student_improvements": student_improvements,
            "policy": self.optimizer.get_policy(),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }

    # ── Helpers ──────────────────────────────────────────────────────

    def _init_students(self, n: int) -> list[dict]:
        students = []
        for i in range(n):
            score = float(self.rng.uniform(25, 75))
            students.append({
                "id": f"SIM{i+1:04d}",
                "avg_score": score,
                "initial_score": round(score, 2),
                "study_hours": float(self.rng.uniform(4, 20)),
                "risk_level": self._compute_risk(score),
            })
        return students

    @staticmethod
    def _compute_risk(avg_score: float) -> str:
        if avg_score < 35:
            return "critical"
        if avg_score < 50:
            return "high"
        if avg_score < 65:
            return "medium"
        return "low"
