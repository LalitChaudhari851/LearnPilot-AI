"""Graph Neural Network for Concept Mastery Prediction.

Uses PyTorch Geometric to predict student concept mastery progression
by treating concepts as nodes and prerequisites as edges.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv
from torch_geometric.data import Data

from backend.services.concept_graph_service import ConceptGraphService


class MasteryGNN(nn.Module):
    """Graph Convolutional Network to predict concept difficulty/mastery."""

    def __init__(self, num_node_features: int, hidden_dim: int, num_classes: int):
        super().__init__()
        self.conv1 = GCNConv(num_node_features, hidden_dim)
        self.conv2 = GCNConv(hidden_dim, num_classes)
        self.dropout = nn.Dropout(p=0.2)

    def forward(self, data: Data):
        x, edge_index = data.x, data.edge_index

        # Layer 1
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.dropout(x)

        # Layer 2
        x = self.conv2(x, edge_index)
        return torch.sigmoid(x)  # Predict mastery probability (0 to 1)


class GNNMasteryPredictor:
    """Uses GNN to analyze the ConceptGraph for advanced learning paths."""

    def __init__(self):
        self.device = torch.device("cpu")
        self.cg_service = ConceptGraphService()
        prereqs = self.cg_service._prerequisites
        
        self.concepts = list(prereqs.keys())
        self.concept_to_idx = {c: i for i, c in enumerate(self.concepts)}

        # Build PyTorch Geometric graph
        edge_sources = []
        edge_targets = []

        for target, reqs in prereqs.items():
            if target in self.concept_to_idx:
                for req in reqs:
                    if req in self.concept_to_idx:
                        # Edge from prerequisite -> target
                        edge_sources.append(self.concept_to_idx[req])
                        edge_targets.append(self.concept_to_idx[target])

        self.edge_index = torch.tensor([edge_sources, edge_targets], dtype=torch.long)
        
        # Node features: we'll initialize with basic graph metrics
        # For a real implementation, this would be trained student state
        node_features = self._build_node_features()
        self.data = Data(x=node_features, edge_index=self.edge_index).to(self.device)

        # Initialize Untrained Model (for demonstration/research platform baseline)
        self.model = MasteryGNN(num_node_features=3, hidden_dim=16, num_classes=1).to(self.device)
        self.model.eval()

    def _build_node_features(self) -> torch.Tensor:
        """Create initial features (in_degree, out_degree, hierarchy_level)."""
        num_nodes = len(self.concepts)
        features = torch.zeros((num_nodes, 3), dtype=torch.float32)

        in_degree = torch.zeros(num_nodes)
        out_degree = torch.zeros(num_nodes)
        
        edges = self.edge_index.numpy()
        for i in range(edges.shape[1]):
            src, dst = edges[0, i], edges[1, i]
            out_degree[src] += 1
            in_degree[dst] += 1

        features[:, 0] = in_degree
        features[:, 1] = out_degree
        features[:, 2] = in_degree + out_degree  # Simple proxy for centrality

        # Normalize features
        if features.max() > 0:
            features = features / features.max(dim=0)[0]
            
        return features

    def predict_mastery_gaps(self, student_mastery_dict: dict[str, float]) -> dict:
        """Use the GNN to predict which concepts the student will struggle with most."""
        # Update node features with current student mastery
        x = self.data.x.clone()
        
        # Replace trait 0 with student's current mastery
        for concept, score in student_mastery_dict.items():
            if concept in self.concept_to_idx:
                idx = self.concept_to_idx[concept]
                x[idx, 0] = score / 100.0  # Normalize to 0-1

        with torch.no_grad():
            self.model.eval()
            # Predict
            predictions = self.model(Data(x=x, edge_index=self.edge_index)).squeeze()
        
        # Format results
        results = []
        for i, concept in enumerate(self.concepts):
            prob = float(predictions[i].item())
            # Lower probe means higher predicted difficulty / more likely to fail mastering
            results.append({
                "concept": concept,
                "predicted_mastery_prob": round(prob, 4),
                "difficulty_rating": "High" if prob < 0.4 else "Medium" if prob < 0.7 else "Low"
            })
            
        # Sort by most difficult
        results.sort(key=lambda x: x["predicted_mastery_prob"])
        
        return {
            "total_nodes": len(self.concepts),
            "total_edges": self.edge_index.shape[1],
            "predictions": results[:10]  # top 10 hardest
        }
