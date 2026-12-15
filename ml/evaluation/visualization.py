"""Metrics visualization for LearnPilot AI.

Generates matplotlib plots and saves them as PNG files to ``reports/plots/``.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import numpy as np

PLOTS_DIR = Path(__file__).resolve().parent.parent.parent / "reports" / "plots"


def _ensure_dir():
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)


def plot_roc_curve(fpr: list[float], tpr: list[float], auc: float) -> str:
    """Plot and save the ROC curve for the risk prediction model."""
    _ensure_dir()
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot(fpr, tpr, color="#6C63FF", lw=2, label=f"Risk Model (AUC = {auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.5, label="Random")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("Risk Prediction — ROC Curve")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    path = PLOTS_DIR / "roc_curve.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def plot_rl_rewards(episode_rewards: list[float]) -> str:
    """Plot RL reward over training episodes."""
    _ensure_dir()
    fig, ax = plt.subplots(figsize=(8, 5))
    episodes = list(range(1, len(episode_rewards) + 1))
    ax.plot(episodes, episode_rewards, color="#00C9A7", lw=2, marker="o", markersize=4)
    # Moving average
    if len(episode_rewards) >= 3:
        window = min(5, len(episode_rewards))
        ma = np.convolve(episode_rewards, np.ones(window) / window, mode="valid")
        ax.plot(range(window, len(episode_rewards) + 1), ma, color="#FF6B6B", lw=2, linestyle="--", label=f"{window}-ep MA")
        ax.legend()
    ax.set_xlabel("Episode")
    ax.set_ylabel("Avg Reward (Score Improvement)")
    ax.set_title("RL Optimizer — Reward Over Episodes")
    ax.grid(alpha=0.3)
    path = PLOTS_DIR / "rl_rewards.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def plot_score_progression(episode_avg_scores: list[float]) -> str:
    """Plot average student score progression over episodes."""
    _ensure_dir()
    fig, ax = plt.subplots(figsize=(8, 5))
    episodes = list(range(1, len(episode_avg_scores) + 1))
    ax.fill_between(episodes, episode_avg_scores, alpha=0.2, color="#6C63FF")
    ax.plot(episodes, episode_avg_scores, color="#6C63FF", lw=2, marker="s", markersize=4)
    ax.set_xlabel("Episode")
    ax.set_ylabel("Average Score")
    ax.set_title("Student Score Progression")
    ax.grid(alpha=0.3)
    path = PLOTS_DIR / "score_progression.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def plot_improvement_distribution(improvements: list[float]) -> str:
    """Plot histogram of per-student score improvements."""
    _ensure_dir()
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.hist(improvements, bins=20, color="#6C63FF", edgecolor="white", alpha=0.8)
    ax.axvline(np.mean(improvements), color="#FF6B6B", lw=2, linestyle="--",
               label=f"Mean = {np.mean(improvements):.1f}")
    ax.set_xlabel("Score Improvement")
    ax.set_ylabel("Number of Students")
    ax.set_title("Student Improvement Distribution")
    ax.legend()
    ax.grid(alpha=0.3)
    path = PLOTS_DIR / "improvement_distribution.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return str(path)
