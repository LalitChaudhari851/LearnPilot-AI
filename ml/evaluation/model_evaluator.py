"""ML Model Evaluation module for LearnPilot AI.

Evaluates:
- Risk prediction model (accuracy, precision, recall, F1, ROC-AUC)
- RL optimizer (average reward, reward trend)
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, roc_curve,
)

from ml.simulation.student_generator import generate_students


class ModelEvaluator:
    """Evaluate ML models used by LearnPilot AI."""

    def evaluate_risk_model(self, n_students: int = 500, seed: int = 42) -> dict:
        """Evaluate the risk prediction model on synthetic data.

        Generates students, computes ground-truth risk labels from scores,
        then evaluates the RiskAgent's predictions.
        """
        students = generate_students(n_students=n_students, seed=seed)

        y_true = []
        y_pred_prob = []
        y_pred_label = []

        from backend.agents.risk_agent import RiskAgent
        risk_agent = RiskAgent()

        for s in students:
            avg_score = np.mean([sc["score"] for sc in s["scores"]])
            # Ground truth: at-risk if avg < 50
            truth = 1 if avg_score < 50 else 0
            y_true.append(truth)

            prediction = risk_agent.predict_risk({
                "attendance": s["attendance"],
                "quiz_scores": s["quiz_scores"],
                "assignment_completion": s["assignment_completion"],
                "study_hours": s["study_hours"],
                "avg_score": float(avg_score),
            })

            prob = prediction.get("failure_probability", 0.5)
            y_pred_prob.append(prob)
            y_pred_label.append(1 if prob >= 0.5 else 0)

        y_true_arr = np.array(y_true)
        y_pred_arr = np.array(y_pred_label)
        y_prob_arr = np.array(y_pred_prob)

        # Compute ROC curve points
        fpr, tpr, thresholds = roc_curve(y_true_arr, y_prob_arr)

        return {
            "n_students": n_students,
            "accuracy": round(float(accuracy_score(y_true_arr, y_pred_arr)), 4),
            "precision": round(float(precision_score(y_true_arr, y_pred_arr, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true_arr, y_pred_arr, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true_arr, y_pred_arr, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true_arr, y_prob_arr)), 4),
            "roc_curve": {
                "fpr": [round(float(x), 4) for x in fpr],
                "tpr": [round(float(x), 4) for x in tpr],
            },
            "class_distribution": {
                "at_risk": int(sum(y_true)),
                "not_at_risk": int(len(y_true) - sum(y_true)),
            },
        }

    @staticmethod
    def evaluate_rl_performance(simulation_results: dict) -> dict:
        """Evaluate RL optimizer performance from simulation results."""
        rewards = simulation_results.get("episode_rewards", [])
        scores = simulation_results.get("episode_avg_scores", [])

        if not rewards:
            return {"error": "No simulation data. Run a simulation first."}

        # Reward trend: compare first half vs second half
        mid = len(rewards) // 2
        first_half_avg = float(np.mean(rewards[:mid])) if mid > 0 else 0
        second_half_avg = float(np.mean(rewards[mid:])) if mid > 0 else 0

        return {
            "total_episodes": len(rewards),
            "avg_reward": round(float(np.mean(rewards)), 4),
            "max_reward": round(float(np.max(rewards)), 4),
            "min_reward": round(float(np.min(rewards)), 4),
            "reward_trend": {
                "first_half_avg": round(first_half_avg, 4),
                "second_half_avg": round(second_half_avg, 4),
                "improvement": round(second_half_avg - first_half_avg, 4),
            },
            "score_progression": {
                "initial_avg": scores[0] if scores else 0,
                "final_avg": scores[-1] if scores else 0,
                "total_improvement": round(scores[-1] - scores[0], 2) if len(scores) >= 2 else 0,
            },
            "episode_rewards": rewards,
            "episode_avg_scores": scores,
        }
