import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
  PieChart, Pie, Legend
} from 'recharts';
import { Users, AlertTriangle, TrendingUp, Search, Filter, Download, ChevronUp, ChevronDown } from 'lucide-react';
import { useTeacherAnalytics } from '../api/client';

function Skeleton({ className = '', h = 'h-6' }) {
  return <div className={`skeleton ${h} ${className}`} style={{ minHeight: 20 }}></div>;
}

const RISK_COLORS = { low: '#10b981', medium: '#f59e0b', high: '#ef4444', critical: '#dc2626' };
const RISK_BG = { low: 'rgba(16,185,129,0.1)', medium: 'rgba(245,158,11,0.1)', high: 'rgba(239,68,68,0.1)', critical: 'rgba(220,38,38,0.15)' };

export default function TeacherDashboard() {
  const { data, isLoading, error } = useTeacherAnalytics();
  const [search, setSearch] = useState('');
  const [riskFilter, setRiskFilter] = useState('all');
  const [sortKey, setSortKey] = useState('avg_score');
  const [sortDir, setSortDir] = useState('desc');

  const students = data?.students || [];

  const filteredStudents = useMemo(() => {
    let list = [...students];
    if (search) list = list.filter(s => s.student_id.toLowerCase().includes(search.toLowerCase()));
    if (riskFilter !== 'all') list = list.filter(s => s.risk_level === riskFilter);
    list.sort((a, b) => sortDir === 'asc' ? (a[sortKey] > b[sortKey] ? 1 : -1) : (a[sortKey] < b[sortKey] ? 1 : -1));
    return list;
  }, [students, search, riskFilter, sortKey, sortDir]);

  const handleSort = (key) => {
    if (sortKey === key) setSortDir(d => d === 'asc' ? 'desc' : 'asc');
    else { setSortKey(key); setSortDir('desc'); }
  };

  const SortIcon = ({ col }) => {
    if (sortKey !== col) return null;
    return sortDir === 'asc' ? <ChevronUp size={12} /> : <ChevronDown size={12} />;
  };

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <div className="grid grid-cols-3 gap-4">{[...Array(3)].map((_, i) => <Skeleton key={i} className="glass-card p-5" h="h-24" />)}</div>
        <Skeleton className="glass-card" h="h-96" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-md mx-auto mt-20 text-center glass-card p-8">
        <AlertTriangle size={32} className="mx-auto mb-3 text-red-400" />
        <div className="font-semibold mb-2">Failed to load analytics</div>
        <div className="text-sm" style={{ color: 'var(--color-text-muted)' }}>{error.message}</div>
      </div>
    );
  }

  const classAvg = data?.class_overview?.class_average ?? 0;
  const totalStudents = students.length;
  const highRiskCount = students.filter(s => s.risk_level === 'high' || s.risk_level === 'critical').length;

  // Risk distribution for pie chart
  const riskCounts = {};
  students.forEach(s => { riskCounts[s.risk_level] = (riskCounts[s.risk_level] || 0) + 1; });
  const pieData = Object.entries(riskCounts).map(([name, value]) => ({ name: name.charAt(0).toUpperCase() + name.slice(1), value, fill: RISK_COLORS[name] || '#64748b' }));

  // Subject difficulty
  const subjectDiff = data?.subject_insights || [];
  const heatData = subjectDiff.map(s => ({ name: s.subject?.slice(0, 12), avg: Math.round(s.average_score || 0), fill: (s.average_score || 0) >= 70 ? '#10b981' : (s.average_score || 0) >= 50 ? '#f59e0b' : '#ef4444' }));

  const exportCSV = () => {
    const headers = 'Student ID,Average Score,Risk Level,Attendance\n';
    const rows = filteredStudents.map(s => `${s.student_id},${s.avg_score},${s.risk_level},${s.attendance}`).join('\n');
    const blob = new Blob([headers + rows], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = 'students_report.csv'; a.click();
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-5 hover:glass-card-hover">
          <div className="flex items-start justify-between mb-3">
            <div className="p-2 rounded-xl" style={{ background: 'rgba(59,130,246,0.1)' }}><Users size={18} className="text-blue-400" /></div>
          </div>
          <div className="text-2xl font-extrabold">{totalStudents}</div>
          <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>Total Students</div>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }} className="glass-card p-5 hover:glass-card-hover">
          <div className="flex items-start justify-between mb-3">
            <div className="p-2 rounded-xl" style={{ background: 'rgba(16,185,129,0.1)' }}><TrendingUp size={18} className="text-green-400" /></div>
          </div>
          <div className="text-2xl font-extrabold">{classAvg}</div>
          <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>Class Average</div>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="glass-card p-5 hover:glass-card-hover">
          <div className="flex items-start justify-between mb-3">
            <div className="p-2 rounded-xl" style={{ background: 'rgba(239,68,68,0.1)' }}><AlertTriangle size={18} className="text-red-400" /></div>
          </div>
          <div className="text-2xl font-extrabold" style={{ color: '#ef4444' }}>{highRiskCount}</div>
          <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>High-Risk Students</div>
        </motion.div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Distribution */}
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }} className="glass-card p-6">
          <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>Risk Distribution</div>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" innerRadius={55} outerRadius={85} paddingAngle={3} dataKey="value" stroke="none">
                {pieData.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
              </Pie>
              <Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
            </PieChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Subject Difficulty */}
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6">
          <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>Subject Difficulty Heatmap</div>
          {heatData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={heatData} margin={{ left: 0, right: 10 }}>
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                <Bar dataKey="avg" radius={[6, 6, 0, 0]} barSize={28}>
                  {heatData.map((e, i) => <Cell key={i} fill={e.fill} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-52 text-sm" style={{ color: 'var(--color-text-muted)' }}>
              No subject data available
            </div>
          )}
        </motion.div>
      </div>

      {/* Student Table */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }} className="glass-card p-6">
        <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
          <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>Student Table</div>
          <div className="flex items-center gap-3">
            <div className="relative">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2" style={{ color: 'var(--color-text-muted)' }} />
              <input type="text" placeholder="Search..." value={search} onChange={e => setSearch(e.target.value)}
                className="pl-9 pr-3 py-2 rounded-lg text-xs bg-transparent outline-none"
                style={{ border: '1px solid var(--color-border)', color: 'var(--color-text-primary)', width: 180 }} />
            </div>
            <select value={riskFilter} onChange={e => setRiskFilter(e.target.value)}
              className="px-3 py-2 rounded-lg text-xs cursor-pointer outline-none"
              style={{ background: 'var(--color-bg-card)', border: '1px solid var(--color-border)', color: 'var(--color-text-secondary)' }}>
              <option value="all">All Risks</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
            <button onClick={exportCSV} className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-all hover:bg-white/5 cursor-pointer"
              style={{ border: '1px solid var(--color-border)', color: 'var(--color-text-secondary)' }}>
              <Download size={14} /> Export
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid var(--color-border)' }}>
                {[
                  { key: 'student_id', label: 'Student' },
                  { key: 'avg_score', label: 'Avg Score' },
                  { key: 'risk_level', label: 'Risk' },
                  { key: 'attendance', label: 'Attendance' },
                ].map(col => (
                  <th key={col.key} onClick={() => handleSort(col.key)}
                    className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wide cursor-pointer select-none hover:text-blue-400 transition-colors"
                    style={{ color: 'var(--color-text-muted)' }}>
                    <span className="flex items-center gap-1">{col.label} <SortIcon col={col.key} /></span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filteredStudents.length === 0 ? (
                <tr><td colSpan={4} className="text-center py-12 text-sm" style={{ color: 'var(--color-text-muted)' }}>No students match your criteria</td></tr>
              ) : (
                filteredStudents.map((s, i) => (
                  <motion.tr key={s.student_id}
                    initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}
                    className="transition-colors hover:bg-white/3"
                    style={{ borderBottom: '1px solid var(--color-border)' }}>
                    <td className="px-4 py-3 text-sm font-medium">{s.student_id}</td>
                    <td className="px-4 py-3 text-sm">{s.avg_score?.toFixed?.(1) ?? s.avg_score}</td>
                    <td className="px-4 py-3">
                      <span className="px-2.5 py-1 rounded-full text-[11px] font-semibold"
                        style={{ background: RISK_BG[s.risk_level], color: RISK_COLORS[s.risk_level] }}>
                        {s.risk_level}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm" style={{ color: 'var(--color-text-secondary)' }}>{s.attendance}%</td>
                  </motion.tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  );
}
