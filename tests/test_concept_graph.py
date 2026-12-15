"""Tests for Concept Knowledge Graph Service."""

from backend.services.concept_graph_service import ConceptGraphService

graph = ConceptGraphService()

# Test 1: Prerequisites for Calculus
print("=" * 60)
print("TEST 1: Prerequisites for Calculus")
print("=" * 60)

prereqs = graph.get_prerequisites("Calculus")
print(f"  Direct prerequisites: {prereqs}")
assert "Algebra" in prereqs
assert "Trigonometry" in prereqs

# Test 2: Full prerequisite chain
print(f"\n{'=' * 60}")
print("TEST 2: Full chain for Electromagnetism")
print("=" * 60)

chain = graph.get_full_prerequisite_chain("Electromagnetism")
print(f"  Full chain: {chain}")
assert "Calculus" in chain
assert "Algebra" in chain

# Test 3: Learning path
print(f"\n{'=' * 60}")
print("TEST 3: Learning path for Modern Physics")
print("=" * 60)

path = graph.get_learning_path("Modern Physics")
print(f"  Path: {' → '.join(path)}")
assert path[-1] == "Modern Physics"
assert path.index("Arithmetic") < path.index("Algebra")

# Test 4: Prerequisite gaps
print(f"\n{'=' * 60}")
print("TEST 4: Prerequisite gaps for weak subjects")
print("=" * 60)

gaps = graph.find_prerequisite_gaps(["Physics", "Math"])
print(f"  Weak prerequisites: {gaps['weak_prerequisites']}")
print(f"  Recommended order: {gaps['recommended_study_order']}")

# Test 5: Readiness check
print(f"\n{'=' * 60}")
print("TEST 5: Readiness check for Calculus")
print("=" * 60)

ready = graph.check_readiness("Calculus", ["Arithmetic", "Algebra", "Geometry", "Trigonometry"])
print(f"  Target: {ready['target']}")
print(f"  Ready: {ready['is_ready']}")
print(f"  Readiness: {ready['readiness_pct']}%")
print(f"  Missing: {ready['missing_prerequisites']}")
assert ready["is_ready"] is True

not_ready = graph.check_readiness("Calculus", ["Arithmetic"])
print(f"\n  Not ready test - Missing: {not_ready['missing_prerequisites']}")
assert not_ready["is_ready"] is False

# Test 6: Full graph export
print(f"\n{'=' * 60}")
print("TEST 6: Full graph export")
print("=" * 60)

full = graph.get_full_graph()
print(f"  Nodes: {len(full['nodes'])}")
print(f"  Edges: {len(full['edges'])}")
print(f"  Groups: {list(full['subject_groups'].keys())}")
assert len(full["nodes"]) > 20
assert len(full["edges"]) > 20

print(f"\n✅ All Concept Graph tests passed!")
