"""Reinforcement Learning Optimization Agent for LearnPilot AI.

Uses tabular Q-learning to discover which study strategies produce the
best academic improvements for students in different states.

State space : (performance_bucket, risk_level, study_hours_bucket)
Action space: study strategies — e.g. "focus_weak", "balanced_review",
              "practice_tests", "spaced_repetition", "intensive_tutoring"

The reward signal is the score improvement after applying a strategy.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ── Configuration ────────────────────────────────────────────────────

ALPHA = 0.1          # learning rate
GAMMA = 0.9          # discount factor
EPSILON = 0.15       # exploration rate (ε-greedy)

ACTIONS: list[str] = [
    "focus_weak_subjects",
    "balanced_review",
    "practice_tests",
    "spaced_repetition",
    "intensive_tutoring",
    "peer_study_groups",
    "concept_mapping",
]

PERFORMANCE_BUCKETS = ["failing", "below_avg", "average", "above_avg", "excellent"]
RISK_LEVELS = ["low", "medium", "high", "critical"]
STUDY_HOURS_BUCKETS = ["very_low", "low", "moderate", "high", "very_high"]

Q_TABLE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "q_table.json"


# ── Helper — discretize continuous values ────────────────────────────

def _performance_bucket(avg_score: float) -> str:
    if avg_score < 35:
        return "failing"
    if avg_score < 50:
        return "below_avg"
    if avg_score < 70:
        return "average"
    if avg_score < 85:
        return "above_avg"
    return "excellent"


def _study_hours_bucket(hours: float) -> str:
    if hours < 5:
        return "very_low"
    if hours < 10:
        return "low"
    if hours < 16:
        return "moderate"
    if hours < 22:
        return "high"
    return "very_high"


# ── Agent class ──────────────────────────────────────────────────────

class LearningOptimizerAgent:
    """Q-learning agent that optimizes study-plan recommendations.

    Maintains a Q-table mapping ``(state, action) → expected reward``.
    The table is persisted to disk so learning carries across restarts.
    """

    def __init__(self, q_table_path: str | Path | None = None):
        self.q_table_path = Path(q_table_path) if q_table_path else Q_TABLE_PATH
        self.q_table: dict[str, dict[str, float]] = defaultdict(
            lambda: {a: 0.0 for a in ACTIONS}
        )
        self._load_q_table()

    # ── Public API ───────────────────────────────────────────────────

    def optimize_plan(
        self,
        avg_score: float,
        risk_level: str,
        study_hours: float,
        *,
        exploit_only: bool = False,
    ) -> dict:
        """Choose the best study strategy for the student's current state.

        Parameters
        ----------
        avg_score : float
            Current average score (0-100).
        risk_level : str
            One of low / medium / high / critical.
        study_hours : float
            Weekly study hours.
        exploit_only : bool
            If ``True``, always pick the best-known action (no exploration).

        Returns
        -------
        dict
            ``{"state": ..., "recommended_action": ..., "q_values": ..., "exploration": bool}``
        """
        state = self._make_state(avg_score, risk_level, study_hours)
        state_key = self._state_key(state)

        if not exploit_only and random.random() < EPSILON:
            action = random.choice(ACTIONS)
            explored = True
        else:
            q_vals = self.q_table[state_key]
            action = max(q_vals, key=q_vals.get)  # type: ignore[arg-type]
            explored = False

        return {
            "state": state,
            "recommended_action": action,
            "q_values": dict(self.q_table[state_key]),
            "exploration": explored,
        }

    def record_outcome(
        self,
        avg_score: float,
        risk_level: str,
        study_hours: float,
        action_taken: str,
        score_improvement: float,
        new_avg_score: float,
        new_risk_level: str,
        new_study_hours: float,
    ) -> dict:
        """Record the outcome of an action and update the Q-table.

        Parameters
        ----------
        score_improvement : float
            Change in average score after applying the strategy (reward signal).
        new_* : float / str
            State after the action was taken (next state).

        Returns
        -------
        dict
            Updated Q-value and metadata.
        """
        state_key = self._state_key(
            self._make_state(avg_score, risk_level, study_hours)
        )
        next_state_key = self._state_key(
            self._make_state(new_avg_score, new_risk_level, new_study_hours)
        )

        reward = score_improvement

        # Q-learning update: Q(s,a) ← Q(s,a) + α [r + γ max Q(s',a') − Q(s,a)]
        old_q = self.q_table[state_key].get(action_taken, 0.0)
        best_next_q = max(self.q_table[next_state_key].values())
        new_q = old_q + ALPHA * (reward + GAMMA * best_next_q - old_q)
        self.q_table[state_key][action_taken] = round(new_q, 6)

        self._save_q_table()

        return {
            "state": state_key,
            "action": action_taken,
            "reward": reward,
            "old_q": round(old_q, 6),
            "new_q": round(new_q, 6),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_policy(self) -> dict:
        """Return the current learned policy — best action per state."""
        policy: dict[str, dict] = {}
        for state_key, q_vals in self.q_table.items():
            best_action = max(q_vals, key=q_vals.get)  # type: ignore[arg-type]
            policy[state_key] = {
                "best_action": best_action,
                "q_value": round(q_vals[best_action], 4),
            }
        return {
            "total_states_explored": len(policy),
            "policy": policy,
        }

    # ── Internal helpers ─────────────────────────────────────────────

    @staticmethod
    def _make_state(avg_score: float, risk_level: str, study_hours: float) -> dict:
        return {
            "performance": _performance_bucket(avg_score),
            "risk": risk_level.lower(),
            "study_hours": _study_hours_bucket(study_hours),
        }

    @staticmethod
    def _state_key(state: dict) -> str:
        return f"{state['performance']}|{state['risk']}|{state['study_hours']}"

    def _load_q_table(self):
        if self.q_table_path.exists():
            with open(self.q_table_path) as f:
                raw = json.load(f)
            for k, v in raw.items():
                self.q_table[k] = v

    def _save_q_table(self):
        self.q_table_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.q_table_path, "w") as f:
            json.dump(dict(self.q_table), f, indent=2)
