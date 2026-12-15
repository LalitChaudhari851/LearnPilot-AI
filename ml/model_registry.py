"""Simple ML model registry for LearnPilot AI.

Provides persistent model storage with versioning and metadata tracking.

Usage
-----
::

    from ml.model_registry import ModelRegistry

    registry = ModelRegistry()

    # Save a trained model
    registry.save_model("risk_model", model_obj, metrics={"accuracy": 0.91})

    # Load the latest version
    model = registry.load_model("risk_model")

    # List all saved models
    registry.list_models()

    # Retrain convenience
    from ml.model_registry import retrain_risk_model
    retrain_risk_model(training_data)
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import joblib

# Default registry directory — sits alongside the ml/ package
REGISTRY_DIR = Path(__file__).resolve().parent / "registry"


class ModelRegistry:
    """Manage versioned ML model artifacts with JSON metadata."""

    def __init__(self, registry_dir: str | Path | None = None):
        self.registry_dir = Path(registry_dir) if registry_dir else REGISTRY_DIR
        self.registry_dir.mkdir(parents=True, exist_ok=True)

    # ── Public API ───────────────────────────────────────────────────

    def save_model(
        self,
        model_name: str,
        model_object,
        metrics: dict | None = None,
        tags: dict | None = None,
    ) -> dict:
        """Persist a model and its metadata, auto-incrementing the version.

        Returns
        -------
        dict
            Metadata record for the saved version.
        """
        model_dir = self.registry_dir / model_name
        model_dir.mkdir(parents=True, exist_ok=True)

        version = self._next_version(model_dir)
        version_dir = model_dir / f"v{version}"
        version_dir.mkdir()

        # Save model artifact
        model_path = version_dir / "model.joblib"
        joblib.dump(model_object, model_path)

        # Save metadata
        metadata = {
            "model_name": model_name,
            "version": version,
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "metrics": metrics or {},
            "tags": tags or {},
            "model_path": str(model_path),
        }
        meta_path = version_dir / "metadata.json"
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=2)

        return metadata

    def load_model(self, model_name: str, version: int | None = None):
        """Load a model artifact by name (and optionally by version).

        Loads the latest version if *version* is ``None``.

        Raises
        ------
        FileNotFoundError
            If the model or version does not exist.
        """
        model_dir = self.registry_dir / model_name
        if not model_dir.exists():
            raise FileNotFoundError(f"Model '{model_name}' not found in registry")

        if version is None:
            version = self._latest_version(model_dir)
        version_dir = model_dir / f"v{version}"
        if not version_dir.exists():
            raise FileNotFoundError(f"Version v{version} of '{model_name}' not found")

        return joblib.load(version_dir / "model.joblib")

    def get_metadata(self, model_name: str, version: int | None = None) -> dict:
        """Return metadata for a specific model version."""
        model_dir = self.registry_dir / model_name
        if version is None:
            version = self._latest_version(model_dir)
        meta_path = model_dir / f"v{version}" / "metadata.json"
        with open(meta_path) as f:
            return json.load(f)

    def list_models(self) -> list[dict]:
        """List all registered models with their latest version metadata."""
        models = []
        if not self.registry_dir.exists():
            return models
        for model_dir in sorted(self.registry_dir.iterdir()):
            if model_dir.is_dir():
                try:
                    latest_v = self._latest_version(model_dir)
                    meta = self.get_metadata(model_dir.name, latest_v)
                    meta["total_versions"] = latest_v
                    models.append(meta)
                except (FileNotFoundError, ValueError):
                    continue
        return models

    # ── Internal helpers ─────────────────────────────────────────────

    @staticmethod
    def _next_version(model_dir: Path) -> int:
        existing = [
            int(d.name[1:])
            for d in model_dir.iterdir()
            if d.is_dir() and d.name.startswith("v") and d.name[1:].isdigit()
        ]
        return max(existing, default=0) + 1

    @staticmethod
    def _latest_version(model_dir: Path) -> int:
        existing = [
            int(d.name[1:])
            for d in model_dir.iterdir()
            if d.is_dir() and d.name.startswith("v") and d.name[1:].isdigit()
        ]
        if not existing:
            raise FileNotFoundError("No versions found")
        return max(existing)


# ── Convenience function — retrain risk model ────────────────────────

def retrain_risk_model(training_data, registry_dir: str | Path | None = None) -> dict:
    """Train a new risk-prediction model and save it to the registry.

    Parameters
    ----------
    training_data : pandas.DataFrame
        Must contain columns: attendance, quiz_scores, assignment_completion,
        study_hours, avg_score, and a binary ``at_risk`` target.
    registry_dir : str or Path, optional
        Override the default registry directory.

    Returns
    -------
    dict
        Metadata of the saved model version.
    """
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.model_selection import cross_val_score
    import numpy as np

    features = ["attendance", "quiz_scores", "assignment_completion", "study_hours", "avg_score"]
    X = training_data[features]
    y = training_data["at_risk"]

    model = GradientBoostingClassifier(n_estimators=100, max_depth=4, random_state=42)
    scores = cross_val_score(model, X, y, cv=min(5, len(X)), scoring="accuracy")
    model.fit(X, y)

    registry = ModelRegistry(registry_dir)
    return registry.save_model(
        model_name="risk_model",
        model_object=model,
        metrics={
            "accuracy_mean": round(float(np.mean(scores)), 4),
            "accuracy_std": round(float(np.std(scores)), 4),
        },
        tags={"algorithm": "GradientBoostingClassifier", "features": features},
    )
