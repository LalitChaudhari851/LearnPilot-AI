import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  LineChart, Line, AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid
} from 'recharts';
import { Play, TrendingUp, TrendingDown, Activity, Zap } from 'lucide-react';
import { useRunSimulation, useRiskModelEval } from '../api/client';

function Skeleton({ className = '', h = 'h-6' }) {
  return <div className={`skeleton ${h} ${className}`} style={{ minHeight: 20 }}></div>;
}

function EmptyState({ message, action, onAction }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <Activity size={40} className="mb-4" style={{ color: 'var(--color-text-muted)', opacity: 0.4 }} />
      <div className="text-sm font-medium mb-2" style={{ color: 'var(--color-text-secondary)' }}>{message}</div>
      {action && (
        <button onClick={onAction}
          className="mt-3 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all hover:scale-[1.02] cursor-pointer"
          style={{ background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)', color: 'white' }}>
          {action}
        </button>
      )}
    </div>
  );
}

export default function SimulationDashboard() {
  const [simData, setSimData] = useState(null);
  const simMutation = useRunSimulation();
  const riskEval = useRiskModelEval();

  const runSim = () => {
    simMutation.mutate({ n_students: 50, n_episodes: 20 }, {
      onSuccess: (data) => setSimData(data),
    });
  };

  const simulation = simData?.simulation;

  // Build chart data
  const rewardData = simulation?.episode_rewards?.map((r, i) => ({ ep: i + 1, reward: r })) || [];
  const scoreData = simulation?.episode_avg_scores?.map((s, i) => ({ ep: i + 1, score: s })) || [];
  const riskData = simulation?.episode_risk_counts?.map((c, i) => ({ ep: i + 1, risk: c })) || [];

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Control Bar */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
        className="glass-card p-5 flex items-center justify-between flex-wrap gap-4">
        <div>
          <div className="font-semibold text-sm mb-1">Learning Simulation Engine</div>
          <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>
            Simulate student cohort progression with RL-optimized interventions
          </div>
        </div>
        <button onClick={runSim} disabled={simMutation.isPending}
          className="flex items-center gap-2 px-6 py-2.5 rounded-xl text-sm font-semibold transition-all hover:scale-[1.02] cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
          style={{ background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)', color: 'white' }}>
          {simMutation.isPending ? (
            <><div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }}></div> Running...</>
          ) : (
            <><Play size={16} /> Run Simulation</>
          )}
        </button>
      </motion.div>

      {!simulation && !simMutation.isPending ? (
        <EmptyState message="No simulation data yet" action="Run your first simulation" onAction={runSim} />
      ) : simMutation.isPending ? (
        <div className="grid grid-cols-2 gap-6">
          <Skeleton className="glass-card" h="h-72" />
          <Skeleton className="glass-card" h="h-72" />
        </div>
      ) : (
        <>
          {/* Stat Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { icon: TrendingUp, color: '#10b981', label: 'Final Avg Score', value: simulation.final_avg_score?.toFixed?.(1) },
              { icon: Zap, color: '#3b82f6', label: 'Avg Improvement', value: `+${simulation.avg_improvement?.toFixed?.(1)}` },
              { icon: TrendingDown, color: '#ef4444', label: 'High-Risk Remaining', value: simulation.final_high_risk_count },
              { icon: Activity, color: '#8b5cf6', label: 'Episodes Run', value: simulation.n_episodes },
            ].map((s, i) => (
              <motion.div key={i} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
                className="glass-card p-5 hover:glass-card-hover">
                <div className="p-2 rounded-xl w-fit mb-3" style={{ background: `${s.color}15` }}>
                  <s.icon size={18} style={{ color: s.color }} />
                </div>
                <div className="text-2xl font-extrabold">{s.value}</div>
                <div className="text-xs font-medium uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>{s.label}</div>
              </motion.div>
            ))}
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* RL Reward Curve */}
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6">
              <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>RL Reward Curve</div>
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={rewardData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.06)" />
                  <XAxis dataKey="ep" tick={{ fill: '#64748b', fontSize: 11 }} />
                  <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                  <Line type="monotone" dataKey="reward" stroke="#8b5cf6" strokeWidth={2.5} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Score Improvement */}
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }} className="glass-card p-6">
              <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>Score Improvement</div>
              <ResponsiveContainer width="100%" height={240}>
                <AreaChart data={scoreData}>
                  <defs>
                    <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.06)" />
                  <XAxis dataKey="ep" tick={{ fill: '#64748b', fontSize: 11 }} />
                  <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                  <Area type="monotone" dataKey="score" stroke="#10b981" strokeWidth={2.5} fill="url(#scoreGrad)" />
                </AreaChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Risk Reduction */}
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="glass-card p-6 lg:col-span-2">
              <div className="text-xs font-semibold uppercase tracking-wide mb-4" style={{ color: 'var(--color-text-muted)' }}>Risk Reduction Over Episodes</div>
              <ResponsiveContainer width="100%" height={200}>
                <AreaChart data={riskData}>
                  <defs>
                    <linearGradient id="riskGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.06)" />
                  <XAxis dataKey="ep" tick={{ fill: '#64748b', fontSize: 11 }} />
                  <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                  <Area type="monotone" dataKey="risk" stroke="#ef4444" strokeWidth={2.5} fill="url(#riskGrad)" />
                </AreaChart>
              </ResponsiveContainer>
            </motion.div>
          </div>
        </>
      )}
    </div>
  );
}
