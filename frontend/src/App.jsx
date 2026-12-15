import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard, GraduationCap, Bot, BarChart3, FlaskConical,
  Settings, Bell, Moon, Sun, ChevronLeft, ChevronRight,
  Users, BookOpen, Sparkles, LogOut
} from 'lucide-react';

import StudentDashboard from './components/StudentDashboard';
import TeacherDashboard from './components/TeacherDashboard';
import AITutorDashboard from './components/AITutorDashboard';
import SimulationDashboard from './components/SimulationDashboard';
import ResearchDashboard from './components/ResearchDashboard';

const NAV_ITEMS = [
  { id: 'student', label: 'Student', icon: LayoutDashboard },
  { id: 'teacher', label: 'Teacher', icon: GraduationCap },
  { id: 'tutor', label: 'AI Tutor', icon: Bot },
  { id: 'simulation', label: 'Simulation', icon: BarChart3 },
  { id: 'research', label: 'Research', icon: FlaskConical },
];

const DEMO_PROFILES = [
  { id: 'STU001', name: 'Arjun Sharma', type: 'Top Performer', color: '#10b981' },
  { id: 'STU003', name: 'Rahul Verma', type: 'Average Student', color: '#f59e0b' },
  { id: 'STU005', name: 'Karan Singh', type: 'High-Risk', color: '#ef4444' },
];

function OnboardingModal({ onSelect }) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: 'rgba(0,0,0,0.7)', backdropFilter: 'blur(12px)' }}
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ delay: 0.1, type: 'spring', stiffness: 300, damping: 25 }}
        className="w-full max-w-lg mx-4 p-8 rounded-3xl"
        style={{ background: 'var(--color-bg-card)', border: '1px solid var(--color-border)' }}
      >
        <div className="text-center mb-8">
          <div className="text-4xl mb-3">🚀</div>
          <h1 className="text-2xl font-bold gradient-text mb-2">Welcome to LearnPilot AI</h1>
          <p className="text-sm" style={{ color: 'var(--color-text-secondary)' }}>
            AI-powered personalized learning platform
          </p>
        </div>

        <div className="space-y-3 mb-6">
          <button
            onClick={() => onSelect('student')}
            className="w-full flex items-center gap-4 p-4 rounded-2xl transition-all duration-200 hover:scale-[1.02] cursor-pointer"
            style={{ background: 'rgba(59, 130, 246, 0.08)', border: '1px solid rgba(59, 130, 246, 0.2)' }}
          >
            <BookOpen size={22} className="text-blue-400" />
            <div className="text-left">
              <div className="font-semibold text-sm">I'm a Student</div>
              <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>View your dashboard, risk scores, and AI recommendations</div>
            </div>
          </button>
          <button
            onClick={() => onSelect('teacher')}
            className="w-full flex items-center gap-4 p-4 rounded-2xl transition-all duration-200 hover:scale-[1.02] cursor-pointer"
            style={{ background: 'rgba(139, 92, 246, 0.08)', border: '1px solid rgba(139, 92, 246, 0.2)' }}
          >
            <Users size={22} className="text-purple-400" />
            <div className="text-left">
              <div className="font-semibold text-sm">I'm a Teacher</div>
              <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>Class analytics, student tables, and risk distributions</div>
            </div>
          </button>
        </div>

        <div className="pt-4" style={{ borderTop: '1px solid var(--color-border)' }}>
          <p className="text-xs text-center mb-3" style={{ color: 'var(--color-text-muted)' }}>
            Or try a demo profile:
          </p>
          <div className="flex gap-2">
            {DEMO_PROFILES.map(p => (
              <button
                key={p.id}
                onClick={() => onSelect('student', p.id)}
                className="flex-1 p-3 rounded-xl text-center transition-all duration-200 hover:scale-[1.02] cursor-pointer"
                style={{ background: `${p.color}12`, border: `1px solid ${p.color}30` }}
              >
                <div className="text-xs font-semibold" style={{ color: p.color }}>{p.type}</div>
                <div className="text-[10px] mt-1" style={{ color: 'var(--color-text-muted)' }}>{p.name}</div>
              </button>
            ))}
          </div>
        </div>
      </motion.div>
    </motion.div>
  );
}

export default function App() {
  const [activeTab, setActiveTab] = useState('student');
  const [collapsed, setCollapsed] = useState(false);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [demoStudent, setDemoStudent] = useState(null);

  useEffect(() => {
    const visited = localStorage.getItem('lp_visited');
    if (!visited) setShowOnboarding(true);
  }, []);

  const handleOnboardingSelect = (tab, studentId) => {
    setActiveTab(tab);
    if (studentId) setDemoStudent(studentId);
    setShowOnboarding(false);
    localStorage.setItem('lp_visited', 'true');
  };

  const pageVariants = {
    initial: { opacity: 0, y: 12 },
    animate: { opacity: 1, y: 0, transition: { duration: 0.3, ease: 'easeOut' } },
    exit: { opacity: 0, y: -12, transition: { duration: 0.15 } },
  };

  return (
    <div className="flex h-screen overflow-hidden" style={{ background: 'var(--color-bg-primary)' }}>
      {/* ── Sidebar ── */}
      <motion.aside
        animate={{ width: collapsed ? 72 : 240 }}
        transition={{ duration: 0.25, ease: 'easeInOut' }}
        className="h-screen flex flex-col shrink-0 border-r"
        style={{ background: 'var(--color-bg-sidebar)', borderColor: 'var(--color-border)' }}
      >
        {/* Logo */}
        <div className="h-16 flex items-center gap-3 px-5 shrink-0" style={{ borderBottom: '1px solid var(--color-border)' }}>
          <Sparkles size={24} className="text-blue-400 shrink-0" />
          <AnimatePresence>
            {!collapsed && (
              <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="font-bold text-base gradient-text whitespace-nowrap">
                LearnPilot AI
              </motion.span>
            )}
          </AnimatePresence>
        </div>

        {/* Nav Items */}
        <nav className="flex-1 py-4 px-3 space-y-1">
          {NAV_ITEMS.map(item => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 cursor-pointer
                  ${isActive ? 'text-white' : 'hover:bg-white/5'}`}
                style={isActive ? {
                  background: 'linear-gradient(135deg, rgba(59,130,246,0.2), rgba(139,92,246,0.2))',
                  boxShadow: '0 0 20px rgba(59,130,246,0.1)',
                } : { color: 'var(--color-text-secondary)' }}
              >
                <Icon size={20} className={`shrink-0 ${isActive ? 'text-blue-400' : ''}`} />
                <AnimatePresence>
                  {!collapsed && (
                    <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                      className="text-sm font-medium whitespace-nowrap">
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </button>
            );
          })}
        </nav>

        {/* Collapse Toggle */}
        <div className="p-3" style={{ borderTop: '1px solid var(--color-border)' }}>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="w-full flex items-center justify-center gap-2 py-2 rounded-lg transition-all hover:bg-white/5 cursor-pointer"
            style={{ color: 'var(--color-text-muted)' }}
          >
            {collapsed ? <ChevronRight size={18} /> : <><ChevronLeft size={18} /><span className="text-xs">Collapse</span></>}
          </button>
        </div>
      </motion.aside>

      {/* ── Main Content ── */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Nav */}
        <header
          className="h-16 flex items-center justify-between px-6 shrink-0 border-b"
          style={{ background: 'var(--color-bg-glass)', backdropFilter: 'blur(16px)', borderColor: 'var(--color-border)' }}
        >
          <div>
            <h2 className="text-lg font-bold tracking-tight">
              {NAV_ITEMS.find(i => i.id === activeTab)?.label} Dashboard
            </h2>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowOnboarding(true)}
              className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all hover:bg-white/5 cursor-pointer"
              style={{ color: 'var(--color-text-muted)', border: '1px solid var(--color-border)' }}
            >
              Demo Mode
            </button>
            <button className="p-2 rounded-lg transition-all hover:bg-white/5 cursor-pointer relative"
              style={{ color: 'var(--color-text-muted)' }}>
              <Bell size={18} />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-blue-500"></span>
            </button>
            <div
              className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold"
              style={{ background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)' }}
            >
              LP
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto p-6">
          <AnimatePresence mode="wait">
            <motion.div key={activeTab} variants={pageVariants} initial="initial" animate="animate" exit="exit">
              {activeTab === 'student' && <StudentDashboard demoStudent={demoStudent} />}
              {activeTab === 'teacher' && <TeacherDashboard />}
              {activeTab === 'tutor' && <AITutorDashboard />}
              {activeTab === 'simulation' && <SimulationDashboard />}
              {activeTab === 'research' && <ResearchDashboard />}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      {/* Onboarding */}
      <AnimatePresence>
        {showOnboarding && <OnboardingModal onSelect={handleOnboardingSelect} />}
      </AnimatePresence>
    </div>
  );
}
