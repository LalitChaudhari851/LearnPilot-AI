import { useState, useEffect, useMemo } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
  RadialBarChart, RadialBar
} from 'recharts';
import { AlertTriangle, TrendingUp, Clock, BookOpen, Search, ChevronDown, Info, Lightbulb, Users } from 'lucide-react';
import { useStudentDashboard, useStudentList, useStudentDetail } from '../api/client';

const RISK_COLORS = { low: '#10b981', medium: '#f59e0b', high: '#ef4444', critical: '#ef4444' };

function Skeleton({ className = '', h = 'h-6' }) {
  return <div className={`skeleton ${h} ${className}`} style={{ minHeight: 20 }}></div>;
}

function StatCard({ icon: Icon, iconColor, label, value, sub, delay = 0 }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.4, ease: 'easeOut' }}
      className="glass-card p-5 hover:glass-card-hover"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="p-2 rounded-xl" style={{ background: `${iconColor}15` }}>
          <Icon size={18} style={{ color: iconColor }} />
        </div>
      </div>
      <div className="text-2xl font-extrabold tracking-tight mb-1">{value}</div>
      <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>{label}</div>
      {sub && <div className="text-xs mt-1" style={{ color: 'var(--color-text-secondary)' }}>{sub}</div>}
    </motion.div>
  );
}

function ExplainCard({ title, items, color }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="glass-card p-4 mb-3">
      <button onClick={() => setOpen(!open)} className="w-full flex items-center justify-between cursor-pointer">
        <div className="flex items-center gap-2">
          <Info size={14} style={{ color }} />
          <span className="text-sm font-semibold">{title}</span>
        </div>
        <ChevronDown size={16} className={`transition-transform duration-200 ${open ? 'rotate-180' : ''}`}
          style={{ color: 'var(--color-text-muted)' }} />
      </button>
      {open && (
        <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}
          className="mt-3 space-y-2 pt-3" style={{ borderTop: '1px solid var(--color-border)' }}>
          {items.map((item, i) => (
            <div key={i} className="flex items-start gap-2 text-xs" style={{ color: 'var(--color-text-secondary)' }}>
              <span style={{ color }} className="mt-0.5">•</span>
              <span>{item}</span>
            </div>
          ))}
        </motion.div>
      )}
    </div>
  );
}

export default function StudentDashboard({ demoStudent }) {
  const [studentId, setStudentId] = useState(demoStudent || null);
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [showDropdown, setShowDropdown] = useState(false);

  // Debounce search input
  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300);
    return () => clearTimeout(t);
  }, [search]);

  useEffect(() => { if (demoStudent) setStudentId(demoStudent); }, [demoStudent]);

  // Fetch student list from API (2000 students, searchable)
  const { data: studentListData, isLoading: listLoading } = useStudentList(debouncedSearch, '', 20);
  const students = studentListData?.students || [];
  const totalStudents = studentListData?.total || 0;

  // Fetch selected student detail from realistic dataset
  const { data: studentDetail } = useStudentDetail(studentId);

  // Fetch dashboard data (runs through ML pipeline)
  const { data: dashData, isLoading: dashLoading, error } = useStudentDashboard(studentId);

  // Auto-select first student if none selected
  useEffect(() => {
    if (!studentId && students.length > 0) {
      setStudentId(students[0].student_id);
    }
  }, [students, studentId]);

  const selectedName = useMemo(() => {
    const found = students.find(s => s.student_id === studentId);
    return found?.name || studentDetail?.name || studentId || '...';
  }, [students, studentId, studentDetail]);

  if (!studentId || dashLoading) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <div className="grid grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => <Skeleton key={i} className="glass-card p-5" h="h-24" />)}
        </div>
        <div className="grid grid-cols-2 gap-6">
          <Skeleton className="glass-card p-6" h="h-72" />
          <Skeleton className="glass-card p-6" h="h-72" />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-md mx-auto mt-20 text-center glass-card p-8">
        <AlertTriangle size={32} className="mx-auto mb-3 text-red-400" />
        <div className="font-semibold mb-2">Failed to load data</div>
        <div className="text-sm" style={{ color: 'var(--color-text-muted)' }}>{error.message}</div>
      </div>
    );
  }

  const data = dashData;
  const { performance, risk, interventions, exam_plan, concept_gaps } = data;
  const subjectScores = { ...performance.weak_subjects, ...performance.strong_subjects };
  const sortedSubjects = Object.entries(subjectScores).sort((a, b) => b[1] - a[1]);

  const barData = sortedSubjects.map(([name, score]) => ({
    name: name.length > 10 ? name.slice(0, 10) + '…' : name,
    score: Math.round(score),
    fill: score >= 75 ? '#10b981' : score >= 60 ? '#3b82f6' : score >= 45 ? '#f59e0b' : '#ef4444'
  }));

  const riskProb = Math.round(risk.failure_probability * 100);
  const riskColor = RISK_COLORS[risk.risk_level] || '#64748b';
  const gaugeData = [{ name: 'Risk', value: riskProb, fill: riskColor }];

  const riskExplanations = risk.risk_factors.length > 0
    ? risk.risk_factors
    : ['No significant risk factors detected. Student is performing well.'];

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Student Search (API-backed, 2000 students) */}
      <div className="flex items-center gap-4 flex-wrap">
        <div className="relative flex-1 max-w-md">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2" style={{ color: 'var(--color-text-muted)' }} />
          <input
            type="text" placeholder="Search 2,000+ students by name or ID..."
            value={search}
            onChange={e => { setSearch(e.target.value); setShowDropdown(true); }}
            onFocus={() => setShowDropdown(true)}
            className="w-full pl-10 pr-4 py-2.5 rounded-xl text-sm bg-transparent outline-none"
            style={{ border: '1px solid var(--color-border)', color: 'var(--color-text-primary)' }}
          />

          {/* Dropdown Results */}
          {showDropdown && students.length > 0 && (
            <div
              className="absolute top-full left-0 right-0 mt-1 rounded-xl overflow-hidden z-50 max-h-64 overflow-y-auto"
              style={{ background: 'var(--color-bg-card)', border: '1px solid var(--color-border)', boxShadow: '0 8px 32px rgba(0,0,0,0.4)' }}
            >
              {students.map(s => (
                <button key={s.student_id}
                  onClick={() => { setStudentId(s.student_id); setShowDropdown(false); setSearch(''); }}
                  className="w-full flex items-center justify-between px-4 py-3 text-left transition-all hover:bg-white/5 cursor-pointer"
                  style={{ borderBottom: '1px solid var(--color-border)' }}
                >
                  <div>
                    <div className="text-sm font-medium">{s.name}</div>
                    <div className="text-[10px]" style={{ color: 'var(--color-text-muted)' }}>
                      {s.student_id} · {s.grade} · {s.school}
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold"
                    style={{ background: `${RISK_COLORS[s.risk_level]}15`, color: RISK_COLORS[s.risk_level] }}>
                    {s.risk_level}
                  </span>
                </button>
              ))}
              {totalStudents > 20 && (
                <div className="px-4 py-2 text-xs text-center" style={{ color: 'var(--color-text-muted)' }}>
                  Showing 20 of {totalStudents} results — type to narrow down
                </div>
              )}
            </div>
          )}
        </div>

        <div className="flex items-center gap-2 px-4 py-2 rounded-xl"
          style={{ background: 'rgba(59,130,246,0.08)', border: '1px solid rgba(59,130,246,0.2)' }}>
          <Users size={14} className="text-blue-400" />
          <span className="text-xs font-medium">{selectedName}</span>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={TrendingUp} iconColor="#3b82f6" label="Overall Average" value={performance.overall_avg} sub="Across all subjects" delay={0} />
        <StatCard icon={BookOpen} iconColor="#10b981" label="Attendance" value={`${data.attendance}%`} sub="Class attendance rate" delay={0.05} />
        <StatCard icon={Clock} iconColor="#8b5cf6" label="Study Hours" value={`${data.study_hours}h`} sub="Per week" delay={0.1} />
        <StatCard icon={AlertTriangle} iconColor={riskColor} label="Risk Level" value={risk.risk_level.toUpperCase()} sub={`${riskProb}% failure probability`} delay={0.15} />
      </div>

      {/* Risk Gauge + Subject Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="glass-card p-6">
          <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>
            ⚠️ Failure Risk Assessment
          </div>
          <div className="flex justify-center">
            <ResponsiveContainer width={220} height={200}>
              <RadialBarChart cx="50%" cy="50%" innerRadius="60%" outerRadius="90%"
                barSize={14} data={gaugeData} startAngle={180} endAngle={0}>
                <RadialBar background={{ fill: 'rgba(148,163,184,0.08)' }} dataKey="value" cornerRadius={10} />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="text-center -mt-12 mb-4">
            <div className="text-4xl font-extrabold" style={{ color: riskColor }}>{riskProb}%</div>
            <div className="text-xs uppercase tracking-widest font-semibold mt-1" style={{ color: riskColor }}>{risk.risk_level}</div>
          </div>
          <ExplainCard title="Why is this student at this risk level?" items={riskExplanations} color={riskColor} />
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }}
          className="glass-card p-6">
          <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>
            📈 Subject Performance
          </div>
          <ResponsiveContainer width="100%" height={barData.length * 44 + 20}>
            <BarChart data={barData} layout="vertical" margin={{ left: 0, right: 20 }}>
              <XAxis type="number" domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
              <YAxis type="category" dataKey="name" width={90} tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} itemStyle={{ color: '#f1f5f9' }} />
              <Bar dataKey="score" radius={[0, 6, 6, 0]} barSize={20}>
                {barData.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Exam Plan + Interventions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
          className="glass-card p-6">
          <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>
            📅 14-Day Exam Revision Plan
          </div>
          <div className="space-y-2 max-h-[400px] overflow-y-auto pr-2">
            {exam_plan?.schedule && Object.entries(exam_plan.schedule).map(([day, plan]) => {
              const colors = { 'Deep Focus': '#ef4444', 'Mixed': '#f59e0b', 'Revision': '#10b981' };
              const borderColor = Object.entries(colors).find(([k]) => plan.phase?.includes(k))?.[1] || '#3b82f6';
              return (
                <div key={day} className="flex gap-3 p-3 rounded-xl transition-all hover:bg-white/3"
                  style={{ borderLeft: `3px solid ${borderColor}`, background: 'rgba(148,163,184,0.03)' }}>
                  <div className="text-xs font-bold shrink-0 w-12" style={{ color: '#06b6d4' }}>{day}</div>
                  <div>
                    <div className="text-sm font-semibold">{plan.primary_subject}</div>
                    <div className="text-xs mt-0.5" style={{ color: 'var(--color-text-muted)' }}>{plan.tasks?.join(' • ')}</div>
                  </div>
                </div>
              );
            })}
          </div>
        </motion.div>

        <div className="space-y-6">
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}
            className="glass-card p-6">
            <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>
              🛠️ AI Recommendations ({interventions?.actions?.length || 0})
            </div>
            <div className="space-y-2">
              {interventions?.actions?.slice(0, 6).map((action, i) => (
                <div key={i} className="p-3 rounded-xl" style={{ background: 'rgba(148,163,184,0.03)', border: '1px solid var(--color-border)' }}>
                  <div className="flex items-center gap-2 mb-1">
                    <Lightbulb size={12} className="text-purple-400" />
                    <span className="text-[10px] font-semibold uppercase tracking-wide text-purple-400">{action.action_type?.replace(/_/g, ' ')}</span>
                  </div>
                  <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>{action.description}</div>
                </div>
              ))}
            </div>
            {interventions?.actions?.length > 0 && (
              <ExplainCard title="Why these recommendations?" items={[
                'Based on weak subject analysis and risk factors.',
                'Prioritized by impact on overall score improvement.',
                'Aligned with concept prerequisite gaps.',
              ]} color="#8b5cf6" />
            )}
          </motion.div>

          {concept_gaps?.weak_prerequisites?.length > 0 && (
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}
              className="glass-card p-6">
              <div className="text-xs font-semibold uppercase tracking-wide mb-3" style={{ color: 'var(--color-text-muted)' }}>
                🧠 Concept Mastery Gaps
              </div>
              <div className="flex flex-wrap gap-2">
                {concept_gaps.recommended_study_order?.map(concept => (
                  <span key={concept} className="px-3 py-1.5 rounded-full text-xs font-medium"
                    style={{ background: 'rgba(139,92,246,0.1)', color: '#a78bfa', border: '1px solid rgba(139,92,246,0.2)' }}>
                    {concept}
                  </span>
                ))}
              </div>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
