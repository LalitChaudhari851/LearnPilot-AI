"""Real Educational Dataset Integration.

Simulates loading and preprocessing real-world educational datasets
(like OULAD - Open University Learning Analytics Dataset or ASSISTments)
and aligns them with the platform's StudentRecord schema.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from pathlib import Path

from ml.simulation.student_generator import generate_students


class DatasetLoader:
    """Handles integration, preprocessing, and feature engineering for real datasets."""

    def __init__(self, dataset_name: str = "oulad_simulated"):
        self.dataset_name = dataset_name
        self.data_dir = Path(__file__).resolve().parent.parent.parent / "data"

    def load_dataset(self, n_samples: int = 1000, force_generate: bool = False) -> pd.DataFrame:
        """Load or simulate a real-world educational dataset.

        In a production scenario, this would load from a CSV or database.
        Here we generate a richer simulated version that mirrors OULAD features.
        """
        csv_path = self.data_dir / f"{self.dataset_name}.csv"

        if csv_path.exists() and not force_generate:
            df = pd.read_csv(csv_path)
            # Sample if larger
            if len(df) > n_samples:
                df = df.sample(n = n_samples, random_state=42)
            return df

        # Simulate OULAD-style features
        students = generate_students(n_students=n_samples, scores_per_subject=1, seed=42)

        records = []
        for s in students:
            # Basic features from schema
            record = {
                "student_id": s["student_id"],
                "gender": np.random.choice(["M", "F"]),
                "highest_education": np.random.choice(["High School", "Bachelors", "Masters"]),
                "imd_band": np.random.choice(["0-10%", "10-20%", "20-30%", "40-50%", "80-100%"]),
                "age_band": np.random.choice(["0-35", "35-55", "55<="]),
                "num_previous_attempts": np.random.choice([0, 1, 2, 3], p=[0.8, 0.15, 0.04, 0.01]),
                "studied_credits": np.random.randint(30, 120),
                "attendance": s["attendance"],
                "study_hours": s["study_hours"],
                "assignment_completion": s["assignment_completion"],
                "total_clicks": int(s["study_hours"] * np.random.uniform(50, 150)),  # VLE proxy
            }
            # Average score
            avg_score = np.mean([sc["score"] for sc in s["scores"]])
            record["avg_score"] = avg_score
            # Target variable (Pass / Fail)
            record["final_result"] = "Pass" if avg_score >= 50 else "Fail"

            records.append(record)

        df = pd.DataFrame(records)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        df.to_csv(csv_path, index=False)
        return df

    @staticmethod
    def preprocess_features(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, list[str]]:
        """Preprocess dataset for ML models (encoding, scaling, target extraction)."""
        # Features to use for risk model
        numeric_cols = ["attendance", "study_hours", "assignment_completion", "total_clicks", "studied_credits", "num_previous_attempts"]
        categorical_cols = ["gender", "highest_education", "imd_band", "age_band"]

        # One-hot encode categorical
        df_encoded = pd.get_dummies(df[numeric_cols + categorical_cols], columns=categorical_cols, drop_first=True)

        X = df_encoded.values.astype(np.float32)
        # Target: 1 if Fail (At Risk), 0 if Pass
        y = (df["final_result"] == "Fail").astype(int).values

        feature_names = df_encoded.columns.tolist()

        return X, y, feature_names

    def get_dataset_stats(self, df: pd.DataFrame) -> dict:
        """Compute summary statistics of the loaded dataset."""
        return {
            "name": self.dataset_name,
            "total_records": len(df),
            "features": len(df.columns),
            "pass_rate": round(float((df["final_result"] == "Pass").mean()) * 100, 2),
            "fail_rate": round(float((df["final_result"] == "Fail").mean()) * 100, 2),
            "avg_clicks": int(df["total_clicks"].mean()),
            "avg_study_hours": round(float(df["study_hours"].mean()), 1),
        }
