"""Policy Experiments module for Research & Product Upgrade Layer.

Compares learning outcomes for:
1. Baseline (No AI - Random Interventions)
2. Rule-Based AI (Simple thresholds)
3. DQN Optimizer (Deep RL)
"""

from __future__ import annotations

import numpy as np

from ml.rl.deep_learning_optimizer import DQNOptimizer
from ml.simulation.student_simulator import LearningSimulator


class PolicyExperiments:
    """Run simulated experiments comparing different learning policies."""

    def __init__(self, seed: int = 42):
        self.rng = np.random.RandomState(seed)

    def run_comparison(self, n_students: int = 50, n_episodes: int = 15) -> dict:
        """Run all three policies on identical student pools and compare."""
        results = {}

        # 1. Baseline Policy (Random Actions)
        results["baseline"] = self._simulate_policy("baseline", n_students, n_episodes)
        
        # 2. Rule-Based Policy
        results["rule_based"] = self._simulate_policy("rule_based", n_students, n_episodes)
        
        # 3. DQN Optimizer
        results["dqn_rl"] = self._simulate_policy("dqn_rl", n_students, n_episodes)

        # Aggregate Summary
        summary = {
            "n_students": n_students,
            "n_episodes": n_episodes,
            "improvements": {
                "baseline": results["baseline"]["avg_improvement"],
                "rule_based": results["rule_based"]["avg_improvement"],
                "dqn_rl": results["dqn_rl"]["avg_improvement"],
            },
            "final_high_risk": {
                "baseline": results["baseline"]["final_high_risk"],
                "rule_based": results["rule_based"]["final_high_risk"],
                "dqn_rl": results["dqn_rl"]["final_high_risk"],
            },
            "score_curves": {
                "baseline": results["baseline"]["episode_scores"],
                "rule_based": results["rule_based"]["episode_scores"],
                "dqn_rl": results["dqn_rl"]["episode_scores"],
            }
        }

        return {"summary": summary, "detailed": results}

    def _simulate_policy(self, policy_type: str, n_students: int, n_episodes: int) -> dict:
        sim = LearningSimulator(seed=42)
        students = sim._init_students(n_students)
        
        dqn = DQNOptimizer() if policy_type == "dqn_rl" else None
        
        episode_scores = []
        episode_risk_counts = []

        for ep in range(n_episodes):
            for s in students:
                # Select action based on policy
                if policy_type == "baseline":
                    action = self.rng.choice(DQNOptimizer.ACTIONS)
                    
                elif policy_type == "rule_based":
                    if s["risk_level"] == "critical":
                        action = "intensive_tutoring"
                    elif s["avg_score"] < 60:
                        action = "focus_weak_subjects"
                    else:
                        action = "practice_tests"
                        
                elif policy_type == "dqn_rl":
                    state = dqn.encode_state(s["avg_score"], s["risk_level"], s["study_hours"], 50.0)
                    action = dqn.select_action(state, evaluate=(ep > n_episodes/2))

                # Apply intervention effect (simulated)
                effect = self._get_action_effect(action)
                improvement = effect * max(0.2, (100 - s["avg_score"]) / 100) + self.rng.normal(0, 1.5)
                
                old_state = (s["avg_score"], s["risk_level"], s["study_hours"]) if dqn else None
                s["avg_score"] = float(np.clip(s["avg_score"] + improvement, 0, 100))
                s["risk_level"] = sim._compute_risk(s["avg_score"])

                # Train DQN
                if policy_type == "dqn_rl":
                    new_state = dqn.encode_state(s["avg_score"], s["risk_level"], s["study_hours"], 50.0)
                    dqn.store_transition(
                        state=dqn.encode_state(*old_state, 50.0),
                        action=action,
                        reward=improvement,
                        next_state=new_state,
                        done=(ep == n_episodes - 1)
                    )
            
            if dqn and len(dqn.memory) > dqn.batch_size:
                dqn.optimize_model()

            avg_score = np.mean([s["avg_score"] for s in students])
            high_risk = sum(1 for s in students if s["risk_level"] in ("high", "critical"))
            episode_scores.append(round(float(avg_score), 2))
            episode_risk_counts.append(high_risk)
            
            if dqn and ep % 5 == 0:
                dqn.update_target_network()
                dqn.step_epsilon()

        avg_improvement = episode_scores[-1] - episode_scores[0] if episode_scores else 0.0

        return {
            "avg_improvement": round(avg_improvement, 2),
            "final_high_risk": episode_risk_counts[-1] if episode_risk_counts else 0,
            "episode_scores": episode_scores,
            "risk_trends": episode_risk_counts,
        }

    @staticmethod
    def _get_action_effect(action: str) -> float:
        effects = {
            "focus_weak_subjects": 3.0,
            "balanced_review": 1.5,
            "practice_tests": 2.5,
            "spaced_repetition": 2.2,
            "intensive_tutoring": 3.5,
            "peer_study_groups": 1.8,
            "concept_mapping": 2.0,
        }
        return effects.get(action, 1.0)
