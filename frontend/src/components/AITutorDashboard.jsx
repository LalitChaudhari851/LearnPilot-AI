import { useState } from 'react';
import { motion } from 'framer-motion';
import { MessageSquare, Send, BookOpen, Sparkles, HelpCircle } from 'lucide-react';
import { useTutorExplain, useTutorQuestions } from '../api/client';

const CONCEPTS = ['Algebra', 'Calculus', 'Physics', 'Trigonometry', 'Statistics', 'Chemistry', 'Biology', 'English'];

export default function AITutorDashboard() {
  const [selectedConcept, setSelectedConcept] = useState('Algebra');
  const [messages, setMessages] = useState([]);
  const explainMutation = useTutorExplain();
  const questionsMutation = useTutorQuestions();

  const addMessage = (role, content) => {
    setMessages(prev => [...prev, { role, content, id: Date.now() + Math.random() }]);
  };

  const handleExplain = () => {
    addMessage('user', `Explain ${selectedConcept} to me`);
    explainMutation.mutate({ concept: selectedConcept, detail_level: 'normal' }, {
      onSuccess: (data) => addMessage('ai', data.explanation || data.fallback_explanation || JSON.stringify(data)),
      onError: () => addMessage('ai', 'Sorry, I could not generate an explanation right now.'),
    });
  };

  const handleQuestions = () => {
    addMessage('user', `Generate practice questions for ${selectedConcept}`);
    questionsMutation.mutate({ concept: selectedConcept, count: 3 }, {
      onSuccess: (data) => {
        const qs = data.questions || data.fallback_questions || [];
        const formatted = qs.map((q, i) => `${i + 1}. ${q.question || q}`).join('\n\n');
        addMessage('ai', formatted || 'No questions generated.');
      },
      onError: () => addMessage('ai', 'Sorry, I could not generate questions right now.'),
    });
  };

  const isLoading = explainMutation.isPending || questionsMutation.isPending;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Concept Selector */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-5">
        <div className="text-xs font-semibold uppercase tracking-wide mb-3" style={{ color: 'var(--color-text-muted)' }}>
          Select Concept
        </div>
        <div className="flex gap-2 flex-wrap">
          {CONCEPTS.map(c => (
            <button key={c} onClick={() => setSelectedConcept(c)}
              className={`px-4 py-2 rounded-xl text-xs font-medium transition-all duration-200 cursor-pointer
                ${selectedConcept === c ? 'text-white' : 'hover:bg-white/5'}`}
              style={selectedConcept === c
                ? { background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)' }
                : { border: '1px solid var(--color-border)', color: 'var(--color-text-secondary)' }
              }
            >{c}</button>
          ))}
        </div>
      </motion.div>

      {/* Action Buttons */}
      <div className="grid grid-cols-2 gap-4">
        <motion.button initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}
          onClick={handleExplain} disabled={isLoading}
          className="glass-card p-5 flex items-center gap-3 transition-all hover:glass-card-hover cursor-pointer disabled:opacity-50"
        >
          <div className="p-2.5 rounded-xl" style={{ background: 'rgba(59,130,246,0.1)' }}>
            <BookOpen size={20} className="text-blue-400" />
          </div>
          <div className="text-left">
            <div className="text-sm font-semibold">Explain Concept</div>
            <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>AI-generated explanation</div>
          </div>
        </motion.button>
        <motion.button initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
          onClick={handleQuestions} disabled={isLoading}
          className="glass-card p-5 flex items-center gap-3 transition-all hover:glass-card-hover cursor-pointer disabled:opacity-50"
        >
          <div className="p-2.5 rounded-xl" style={{ background: 'rgba(139,92,246,0.1)' }}>
            <HelpCircle size={20} className="text-purple-400" />
          </div>
          <div className="text-left">
            <div className="text-sm font-semibold">Practice Questions</div>
            <div className="text-xs" style={{ color: 'var(--color-text-muted)' }}>Generate quiz questions</div>
          </div>
        </motion.button>
      </div>

      {/* Chat Messages */}
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}
        className="glass-card p-6">
        <div className="flex items-center gap-2 mb-4">
          <MessageSquare size={16} className="text-blue-400" />
          <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: 'var(--color-text-muted)' }}>Conversation</div>
        </div>

        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <Sparkles size={36} className="mb-3" style={{ color: 'var(--color-text-muted)', opacity: 0.3 }} />
            <div className="text-sm" style={{ color: 'var(--color-text-muted)' }}>Select a concept and ask the AI tutor</div>
          </div>
        ) : (
          <div className="space-y-3 max-h-[500px] overflow-y-auto pr-2">
            {messages.map(msg => (
              <motion.div key={msg.id}
                initial={{ opacity: 0, x: msg.role === 'user' ? 20 : -20 }}
                animate={{ opacity: 1, x: 0 }}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`max-w-[80%] px-4 py-3 rounded-2xl text-sm whitespace-pre-wrap`}
                  style={msg.role === 'user'
                    ? { background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)', color: 'white' }
                    : { background: 'rgba(148,163,184,0.06)', border: '1px solid var(--color-border)', color: 'var(--color-text-secondary)' }
                  }>
                  {msg.content}
                </div>
              </motion.div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="px-4 py-3 rounded-2xl" style={{ background: 'rgba(148,163,184,0.06)', border: '1px solid var(--color-border)' }}>
                  <div className="flex gap-1.5">
                    <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 rounded-full bg-blue-400 animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </motion.div>
    </div>
  );
}
