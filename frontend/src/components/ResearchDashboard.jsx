import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
  LineChart, Line, CartesianGrid
} from 'recharts';
import { Database, Brain, Network, FlaskConical, Zap } from 'lucide-react';
import { useDatasetStats, useModelComparison, useGNNPredict, usePolicyExperiment } from '../api/client';

function Skeleton({ className = '', h = 'h-6' }) {
  return <div className={`skeleton ${h} ${className}`} style={{ minHeight: 20 }}></div>;
}

function ActionCard({ icon: Icon, iconColor, title, sub, onClick, loading, loadingText, children }) {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 rounded-xl" style={{ background: `${iconColor}15` }}>
          <Icon size={18} style={{ color: iconColor }} />
        </div>
        <div>
          <div className="text-sm font-semibold">{title}</div>
          <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>{sub}</div>
        </div>
      </div>
      <button onClick={onClick} disabled={loading}
        className="w-full px-4 py-2.5 rounded-xl text-sm font-semibold transition-all hover:scale-[1.01] cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed mb-4"
        style={{ background: `${iconColor}18`, border: `1px solid ${iconColor}30`, color: iconColor }}>
        {loading ? loadingText : `Run ${title}`}
      </button>
      {children}
    </motion.div>
  );
}

export default function ResearchDashboard() {
  const [datasetStats, setDatasetStats] = useState(null);
  const [modelData, setModelData] = useState(null);
  const [gnnData, setGnnData] = useState(null);
  const [policyData, setPolicyData] = useState(null);

  const datasetQuery = useDatasetStats();
  const modelQuery = useModelComparison();
  const gnnMutation = useGNNPredict();
  const policyMutation = usePolicyExperiment();

  const loadDataset = () => datasetQuery.refetch().then(r => setDatasetStats(r.data));
  const loadModels = () => modelQuery.refetch().then(r => setModelData(r.data));
  const loadGNN = () => gnnMutation.mutate({ 'Algebra': 80, 'Calculus': 40, 'Physics': 60 }, { onSuccess: setGnnData });
  const runPolicy = () => policyMutation.mutate({ n_students: 50, n_episodes: 20 }, { onSuccess: setPolicyData });

  // Model comparison chart data
  const modelChartData = modelData?.model_comparison
    ? Object.entries(modelData.model_comparison).map(([name, m]) => ({
        name: name.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase()),
        'ROC-AUC': m.roc_auc, 'F1 Score': m.f1_score, Accuracy: m.accuracy,
        fill: name === modelData.best_model ? '#10b981' : '#3b82f6'
      }))
    : [];

  // Policy learning curves
  const policyCurves = policyData?.summary?.score_curves
    ? (policyData.summary.score_curves.baseline || []).map((_, i) => ({
        ep: i + 1,
        Baseline: policyData.summary.score_curves.baseline[i],
        'Rule-Based': policyData.summary.score_curves.rule_based[i],
        DQN: policyData.summary.score_curves.dqn_rl[i],
      }))
    : [];

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Dataset */}
        <ActionCard icon={Database} iconColor="#06b6d4" title="Dataset Integration" sub="Load OULAD-style educational dataset"
          onClick={loadDataset} loading={datasetQuery.isFetching} loadingText="⏳ Extracting features...">
          {datasetStats && (
            <div className="grid grid-cols-2 gap-3">
              {[
                { label: 'Records', value: datasetStats.total_records },
                { label: 'Features', value: datasetStats.features },
                { label: 'Pass Rate', value: `${datasetStats.pass_rate}%`, color: '#10b981' },
                { label: 'Fail Rate', value: `${datasetStats.fail_rate}%`, color: '#ef4444' },
              ].map((s, i) => (
                <div key={i} className="p-3 rounded-xl text-center" style={{ background: 'rgba(148,163,184,0.04)', border: '1px solid var(--color-border)' }}>
                  <div className="text-[10px] uppercase tracking-wide font-semibold" style={{ color: 'var(--color-text-muted)' }}>{s.label}</div>
                  <div className="text-xl font-bold mt-1" style={{ color: s.color || 'var(--color-text-primary)' }}>{s.value}</div>
                </div>
              ))}
            </div>
          )}
        </ActionCard>

        {/* Model Comparison */}
        <ActionCard icon={Brain} iconColor="#8b5cf6" title="Model Comparison" sub="Train XGBoost, LightGBM, PyTorch NN"
          onClick={loadModels} loading={modelQuery.isFetching} loadingText="⏳ Training models...">
          {modelChartData.length > 0 && (
            <>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={modelChartData} margin={{ left: 0, right: 10 }}>
                  <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                  <YAxis domain={[0, 1]} tick={{ fill: '#64748b', fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                  <Bar dataKey="ROC-AUC" radius={[6, 6, 0, 0]} barSize={24}>
                    {modelChartData.map((e, i) => <Cell key={i} fill={e.fill} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
              <div className="text-center mt-2 px-3 py-2 rounded-lg" style={{ background: 'rgba(16,185,129,0.08)' }}>
                <span className="text-xs font-bold uppercase" style={{ color: '#10b981' }}>
                  Best: {modelData.best_model?.replace('_', ' ')}
                </span>
              </div>
            </>
          )}
        </ActionCard>

        {/* GNN */}
        <ActionCard icon={Network} iconColor="#f59e0b" title="GNN Mastery Predictor" sub="PyTorch Geometric graph convolution"
          onClick={loadGNN} loading={gnnMutation.isPending} loadingText="⏳ Running graph inference...">
          {gnnData && (
            <div className="space-y-2">
              <div className="flex gap-3 mb-3">
                <div className="flex-1 p-2 rounded-lg text-center" style={{ background: 'rgba(148,163,184,0.04)', border: '1px solid var(--color-border)' }}>
                  <div className="text-[10px] uppercase font-semibold" style={{ color: 'var(--color-text-muted)' }}>Nodes</div>
                  <div className="text-lg font-bold">{gnnData.total_nodes}</div>
                </div>
                <div className="flex-1 p-2 rounded-lg text-center" style={{ background: 'rgba(148,163,184,0.04)', border: '1px solid var(--color-border)' }}>
                  <div className="text-[10px] uppercase font-semibold" style={{ color: 'var(--color-text-muted)' }}>Edges</div>
                  <div className="text-lg font-bold">{gnnData.total_edges}</div>
                </div>
              </div>
              {gnnData.predictions?.slice(0, 5).map((p, i) => (
                <div key={i} className="flex items-center justify-between p-2 rounded-lg"
                  style={{ background: 'rgba(148,163,184,0.03)', border: '1px solid var(--color-border)' }}>
                  <span className="text-xs font-medium">{p.concept}</span>
                  <span className="text-xs font-semibold"
                    style={{ color: p.predicted_mastery_prob < 0.4 ? '#ef4444' : p.predicted_mastery_prob < 0.7 ? '#f59e0b' : '#10b981' }}>
                    {(p.predicted_mastery_prob * 100).toFixed(1)}% ({p.difficulty_rating})
                  </span>
                </div>
              ))}
            </div>
          )}
        </ActionCard>

        {/* Policy Experiments */}
        <ActionCard icon={FlaskConical} iconColor="#ec4899" title="Policy Experiment" sub="DQN vs Rule-Based vs Baseline"
          onClick={runPolicy} loading={policyMutation.isPending} loadingText="⏳ Running RL simulation...">
          {policyData?.summary && (
            <>
              <div className="grid grid-cols-3 gap-2 mb-4">
                {[
                  { label: 'Baseline', value: policyData.summary.improvements.baseline, color: '#ef4444' },
                  { label: 'Rule-Based', value: policyData.summary.improvements.rule_based, color: '#f59e0b' },
                  { label: 'DQN', value: policyData.summary.improvements.dqn_rl, color: '#10b981' },
                ].map((s, i) => (
                  <div key={i} className="p-2 rounded-lg text-center" style={{ background: 'rgba(148,163,184,0.04)', border: '1px solid var(--color-border)' }}>
                    <div className="text-[10px] uppercase font-semibold" style={{ color: 'var(--color-text-muted)' }}>{s.label}</div>
                    <div className="text-lg font-bold" style={{ color: s.color }}>+{Number(s.value).toFixed(1)}</div>
                  </div>
                ))}
              </div>
              {policyCurves.length > 0 && (
                <ResponsiveContainer width="100%" height={180}>
                  <LineChart data={policyCurves}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.06)" />
                    <XAxis dataKey="ep" tick={{ fill: '#64748b', fontSize: 11 }} />
                    <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                    <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid rgba(148,163,184,0.15)', borderRadius: 12 }} />
                    <Line type="monotone" dataKey="Baseline" stroke="#ef4444" strokeWidth={2} dot={false} strokeDasharray="5 5" />
                    <Line type="monotone" dataKey="Rule-Based" stroke="#f59e0b" strokeWidth={2} dot={false} />
                    <Line type="monotone" dataKey="DQN" stroke="#10b981" strokeWidth={2.5} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </>
          )}
        </ActionCard>
      </div>
    </div>
  );
}
