"""Deep Reinforcement Learning Optimizer for LearnPilot AI.

Replaces basic Q-learning with a PyTorch-based Deep Q-Network (DQN).
Handles continuous states and generalized action values.
"""

from __future__ import annotations

import random
from collections import deque

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np


class DQN(nn.Module):
    """DQN Architecture for mapping state to action Q-values."""

    def __init__(self, input_dim: int, output_dim: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, output_dim)
        )

    def forward(self, x):
        return self.net(x)


class DQNOptimizer:
    """Deep Q-Network RL agent for study strategy optimization."""

    # Action Space
    ACTIONS = [
        "focus_weak_subjects",
        "balanced_review",
        "practice_tests",
        "spaced_repetition",
        "intensive_tutoring",
        "peer_study_groups",
        "concept_mapping",
    ]

    def __init__(self, state_dim: int = 4, lr: float = 1e-3, gamma: float = 0.99, epsilon_decay: float = 0.995):
        self.state_dim = state_dim
        self.n_actions = len(self.ACTIONS)
        
        self.device = torch.device("cpu")
        self.policy_net = DQN(self.state_dim, self.n_actions).to(self.device)
        self.target_net = DQN(self.state_dim, self.n_actions).to(self.device)
        self.target_net.load_state_dict(self.policy_net.state_dict())
        self.target_net.eval()

        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=lr)
        self.memory = deque(maxlen=10000)
        
        self.batch_size = 64
        self.gamma = gamma
        self.epsilon = 1.0
        self.epsilon_min = 0.05
        self.epsilon_decay = epsilon_decay

    def encode_state(self, avg_score: float, risk_level: str, study_hours: float, engagement: float) -> np.ndarray:
        """Encode environment variables into continuous state vector."""
        # Normalize features
        norm_score = avg_score / 100.0
        
        risk_map = {"critical": 1.0, "high": 0.75, "medium": 0.5, "low": 0.25}
        norm_risk = risk_map.get(risk_level.lower(), 0.0)
        
        norm_hours = min(study_hours / 40.0, 1.0)
        norm_engage = engagement / 100.0
        
        return np.array([norm_score, norm_risk, norm_hours, norm_engage], dtype=np.float32)

    def select_action(self, state: np.ndarray, evaluate: bool = False) -> str:
        """Epsilon-greedy action selection."""
        # Exploration
        if not evaluate and random.random() < self.epsilon:
            action_idx = random.randrange(self.n_actions)
        # Exploitation
        else:
            with torch.no_grad():
                state_t = torch.tensor(state, dtype=torch.float32).unsqueeze(0).to(self.device)
                q_values = self.policy_net(state_t)
                action_idx = q_values.argmax(dim=1).item()
                
        return self.ACTIONS[action_idx]

    def store_transition(self, state: np.ndarray, action: str, reward: float, next_state: np.ndarray, done: bool):
        """Store (s, a, r, s', done) in replay buffer."""
        action_idx = self.ACTIONS.index(action)
        self.memory.append((state, action_idx, reward, next_state, done))

    def optimize_model(self) -> float | None:
        """Sample batch from memory and update DQN policy."""
        if len(self.memory) < self.batch_size:
            return None

        batch = random.sample(self.memory, self.batch_size)
        state_batch, action_batch, reward_batch, next_state_batch, done_batch = zip(*batch)

        state_t = torch.tensor(np.array(state_batch), dtype=torch.float32).to(self.device)
        action_t = torch.tensor(action_batch, dtype=torch.int64).unsqueeze(1).to(self.device)
        reward_t = torch.tensor(reward_batch, dtype=torch.float32).to(self.device)
        next_state_t = torch.tensor(np.array(next_state_batch), dtype=torch.float32).to(self.device)
        done_t = torch.tensor(done_batch, dtype=torch.float32).to(self.device)

        # Compute current Q values
        q_values = self.policy_net(state_t).gather(1, action_t).squeeze(1)

        # Compute next max Q values
        with torch.no_grad():
            next_q_values = self.target_net(next_state_t).max(1)[0]
            expected_q_values = reward_t + (self.gamma * next_q_values * (1 - done_t))

        # Update policy
        loss = nn.MSELoss()(q_values, expected_q_values)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        return float(loss.item())

    def update_target_network(self):
        """Sync policy net weights to target net."""
        self.target_net.load_state_dict(self.policy_net.state_dict())

    def step_epsilon(self):
        """Decay exploration rate."""
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
