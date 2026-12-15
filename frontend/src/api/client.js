import axios from 'axios';
import { useQuery, useMutation } from '@tanstack/react-query';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ── React Query Hooks ───────────────────────────────────────

export function useStudentDashboard(studentId) {
  return useQuery({
    queryKey: ['student-dashboard', studentId],
    queryFn: () => api.get(`/student-dashboard/${studentId}`).then(r => r.data.data),
    staleTime: 30_000,
    retry: 1,
  });
}

export function useStudentList(search = '', risk = '', limit = 50) {
  return useQuery({
    queryKey: ['student-list', search, risk, limit],
    queryFn: () => api.get('/students', { params: { search, risk, limit } }).then(r => r.data.data),
    staleTime: 30_000,
    keepPreviousData: true,
  });
}

export function useStudentDetail(studentId) {
  return useQuery({
    queryKey: ['student-detail', studentId],
    queryFn: () => api.get(`/students/${studentId}/detail`).then(r => r.data.data),
    staleTime: 30_000,
    enabled: !!studentId,
  });
}

export function useTeacherAnalytics() {
  return useQuery({
    queryKey: ['teacher-analytics'],
    queryFn: () => api.post('/teacher-analytics', {}).then(r => r.data.data),
    staleTime: 60_000,
  });
}

export function useConceptGraph() {
  return useQuery({
    queryKey: ['concept-graph'],
    queryFn: () => api.get('/concept-prerequisites').then(r => r.data.data),
    staleTime: 120_000,
  });
}

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => axios.get('http://127.0.0.1:8000/health').then(r => r.data),
    staleTime: 60_000,
  });
}

// ── Simulation & Evaluation ─────────────────────────────────

export function useRunSimulation() {
  return useMutation({
    mutationFn: (params) => api.post('/simulation/run', params).then(r => r.data.data),
  });
}

export function useRiskModelEval() {
  return useQuery({
    queryKey: ['eval-risk-model'],
    queryFn: () => api.get('/evaluation/risk-model').then(r => r.data.data),
    staleTime: 120_000,
    enabled: false,
  });
}

export function useRLPerformance() {
  return useQuery({
    queryKey: ['eval-rl-perf'],
    queryFn: () => api.get('/evaluation/rl-performance').then(r => r.data.data),
    staleTime: 120_000,
    enabled: false,
  });
}

// ── Phase 7 Research ────────────────────────────────────────

export function useDatasetStats() {
  return useQuery({
    queryKey: ['research-dataset'],
    queryFn: () => api.get('/research/dataset-stats').then(r => r.data.data),
    enabled: false,
  });
}

export function useModelComparison() {
  return useQuery({
    queryKey: ['research-models'],
    queryFn: () => api.get('/research/model-comparison').then(r => r.data.data),
    enabled: false,
  });
}

export function useGNNPredict() {
  return useMutation({
    mutationFn: (mastery_dict) => api.post('/research/gnn-predict', { mastery_dict }).then(r => r.data.data),
  });
}

export function usePolicyExperiment() {
  return useMutation({
    mutationFn: (params) => api.post('/research/run-policy-experiment', params).then(r => r.data.data),
  });
}

// ── Tutor ────────────────────────────────────────────────────

export function useTutorExplain() {
  return useMutation({
    mutationFn: ({ concept, detail_level }) =>
      api.post('/tutor/explain', { concept, detail_level }).then(r => r.data.data),
  });
}

export function useTutorQuestions() {
  return useMutation({
    mutationFn: ({ concept, count, difficulty }) =>
      api.post('/tutor/questions', { concept, count, difficulty }).then(r => r.data.data),
  });
}

// ── Optimizer ────────────────────────────────────────────────

export function useOptimizerRecommend() {
  return useMutation({
    mutationFn: (params) => api.post('/optimizer/recommend', params).then(r => r.data.data),
  });
}

// ── Exam Plan ────────────────────────────────────────────────

export function useExamPlan() {
  return useMutation({
    mutationFn: (params) => api.post('/exam-plan', params).then(r => r.data.data),
  });
}

export default api;
