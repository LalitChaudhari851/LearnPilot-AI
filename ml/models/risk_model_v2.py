"""Advanced Risk Prediction Models for LearnPilot AI.

Compares XGBoost, LightGBM, and an MLP Neural Network using
scikit-learn and PyTorch on the educational dataset.
"""

from __future__ import annotations

import time

import numpy as np
import xgboost as xgb
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

import torch
import torch.nn as nn
import torch.optim as optim

from ml.datasets.dataset_loader import DatasetLoader


class RiskMLP(nn.Module):
    """PyTorch Multi-Layer Perceptron for Risk Prediction."""

    def __init__(self, input_dim: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        return self.net(x).squeeze()


class RiskModelV2:
    """Trains and compares advanced risk prediction models."""

    def __init__(self):
        self.loader = DatasetLoader()

    def run_comparison(self, n_samples: int = 5000) -> dict:
        """Train XGBoost, LightGBM, and PyTorch NN and compare metrics."""
        df = self.loader.load_dataset(n_samples=n_samples)
        X, y, feature_names = self.loader.preprocess_features(df)

        # Scale features
        scaler = StandardScaler()
        X = scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        results = {}

        # 1. XGBoost
        results["xgboost"] = self._train_xgboost(X_train, X_test, y_train, y_test)

        # 2. LightGBM
        results["lightgbm"] = self._train_lightgbm(X_train, X_test, y_train, y_test)

        # 3. PyTorch NN
        results["neural_network"] = self._train_pytorch_nn(X_train, X_test, y_train, y_test)

        return {
            "dataset_stats": self.loader.get_dataset_stats(df),
            "model_comparison": results,
            "best_model": max(results.keys(), key=lambda k: results[k]["roc_auc"]),
        }

    def _train_xgboost(self, X_train, X_test, y_train, y_test) -> dict:
        start_time = time.time()
        model = xgb.XGBClassifier(
            n_estimators=100, max_depth=4, learning_rate=0.1,
            use_label_encoder=False, eval_metric="logloss", random_state=42
        )
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        
        return self._compute_metrics(y_test, y_pred, y_prob, start_time)

    def _train_lightgbm(self, X_train, X_test, y_train, y_test) -> dict:
        start_time = time.time()
        model = lgb.LGBMClassifier(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
        )
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        
        return self._compute_metrics(y_test, y_pred, y_prob, start_time)

    def _train_pytorch_nn(self, X_train, X_test, y_train, y_test) -> dict:
        start_time = time.time()
        input_dim = X_train.shape[1]
        model = RiskMLP(input_dim)
        
        # Convert to tensors
        X_tr = torch.tensor(X_train, dtype=torch.float32)
        y_tr = torch.tensor(y_train, dtype=torch.float32)
        X_te = torch.tensor(X_test, dtype=torch.float32)

        criterion = nn.BCELoss()
        optimizer = optim.Adam(model.parameters(), lr=0.01)

        # Train loop
        model.train()
        for epoch in range(50):
            optimizer.zero_grad()
            outputs = model(X_tr)
            loss = criterion(outputs, y_tr)
            loss.backward()
            optimizer.step()

        # Evaluate
        model.eval()
        with torch.no_grad():
            y_prob_tensor = model(X_te)
            y_prob = y_prob_tensor.numpy()
            y_pred = (y_prob >= 0.5).astype(int)

        return self._compute_metrics(y_test, y_pred, y_prob, start_time)

    @staticmethod
    def _compute_metrics(y_true, y_pred, y_prob, start_time: float) -> dict:
        return {
            "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
            "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
            "training_time_ms": int((time.time() - start_time) * 1000)
        }
