const API_BASE = 'http://127.0.0.1:8000/api';

export async function fetchStudentDashboard(studentId) {
  const res = await fetch(`${API_BASE}/student-dashboard/${studentId}`);
  if (!res.ok) throw new Error(`Failed to fetch student ${studentId}`);
  const json = await res.json();
  return json.data;
}

export async function fetchTeacherAnalytics() {
  const res = await fetch(`${API_BASE}/teacher-analytics`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({}),
  });
  if (!res.ok) throw new Error('Failed to fetch teacher analytics');
  const json = await res.json();
  return json.data;
}

export async function fetchExamPlan(examDaysRemaining, weakSubjects, allSubjectScores, studentId) {
  const res = await fetch(`${API_BASE}/exam-plan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      exam_days_remaining: examDaysRemaining,
      weak_subjects: weakSubjects,
      all_subject_scores: allSubjectScores,
      student_id: studentId,
    }),
  });
  if (!res.ok) throw new Error('Failed to fetch exam plan');
  const json = await res.json();
  return json.data;
}

export async function fetchConceptGraph() {
  const res = await fetch(`${API_BASE}/concept-prerequisites`);
  if (!res.ok) throw new Error('Failed to fetch concept graph');
  const json = await res.json();
  return json.data;
}

export async function fetchHealth() {
  const res = await fetch('http://127.0.0.1:8000/health');
  const json = await res.json();
  return json;
}
