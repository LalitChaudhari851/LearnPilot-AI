"""Risk Agent — Predicts student failure probability using XGBoost."""

import numpy as np
from xgboost import XGBClassifier
from backend.models.schemas import RiskLevel


class RiskAgent:

    def __init__(self):
        """Initialize with a pre-trained XGBoost model on synthetic data."""
        self.model = self._train_demo_model()
        self.feature_names = [
            "attendance", "quiz_scores", "assignment_completion",
            "study_hours", "avg_score",
        ]

    def _train_demo_model(self) -> XGBClassifier:
        """Train a demo model on synthetic student data."""
        np.random.seed(42)
        n = 200

        # Generate synthetic features
        attendance = np.random.uniform(30, 100, n)
        quiz_scores = np.random.uniform(20, 100, n)
        assignment_completion = np.random.uniform(20, 100, n)
        study_hours = np.random.uniform(2, 30, n)
        avg_score = np.random.uniform(20, 100, n)

        X = np.column_stack([
            attendance, quiz_scores, assignment_completion,
            study_hours, avg_score,
        ])

        # Label: at-risk if multiple weak indicators
        risk_score = (
            (attendance < 60).astype(int)
            + (quiz_scores < 50).astype(int)
            + (assignment_completion < 50).astype(int)
            + (study_hours < 8).astype(int)
            + (avg_score < 50).astype(int)
        )
        y = (risk_score >= 3).astype(int)  # 1 = at-risk, 0 = safe

        model = XGBClassifier(
            n_estimators=50,
            max_depth=4,
            learning_rate=0.1,
            use_label_encoder=False,
            eval_metric="logloss",
            random_state=42,
        )
        model.fit(X, y)
        return model

    def predict_risk(self, student_data: dict) -> dict:
        """
        Predict failure probability for a student.

        Args:
            student_data: dict with keys: attendance, quiz_scores,
                          assignment_completion, study_hours, avg_score
        """
        features = np.array([[
            student_data["attendance"],
            student_data["quiz_scores"],
            student_data["assignment_completion"],
            student_data["study_hours"],
            student_data["avg_score"],
        ]])

        failure_prob = float(self.model.predict_proba(features)[0][1])

        # Determine risk level
        if failure_prob >= 0.75:
            risk_level = RiskLevel.CRITICAL
        elif failure_prob >= 0.50:
            risk_level = RiskLevel.HIGH
        elif failure_prob >= 0.25:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW

        # Identify risk factors
        risk_factors = []
        if student_data["attendance"] < 60:
            risk_factors.append(f"Low attendance ({student_data['attendance']}%)")
        if student_data["quiz_scores"] < 50:
            risk_factors.append(f"Poor quiz performance ({student_data['quiz_scores']}%)")
        if student_data["assignment_completion"] < 50:
            risk_factors.append(f"Low assignment completion ({student_data['assignment_completion']}%)")
        if student_data["study_hours"] < 8:
            risk_factors.append(f"Insufficient study hours ({student_data['study_hours']}h/week)")
        if student_data["avg_score"] < 50:
            risk_factors.append(f"Below-average scores ({student_data['avg_score']})")

        return {
            "failure_probability": round(failure_prob, 4),
            "risk_level": risk_level.value,
            "risk_factors": risk_factors,
        }
