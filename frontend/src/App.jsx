import React, { useState, useEffect, Component } from 'react';
import Navbar from './components/Navbar';
import PhishingInspector from './components/PhishingInspector';
import PromptGuardFirewall from './components/PromptGuardFirewall';
import NetworkIDSAnalyzer from './components/NetworkIDSAnalyzer';
import PayloadInspector from './components/PayloadInspector';
import SecurityAdvisorChat from './components/SecurityAdvisorChat';
import EvaluationLab from './components/EvaluationLab';

// ErrorBoundary to prevent whole application crash
class AppErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('AegisAI UI Error Boundary caught an error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="max-w-xl mx-auto my-12 p-6 rounded-2xl bg-rose-50 dark:bg-rose-950/20 border border-rose-200 dark:border-rose-800/40 text-center space-y-3">
          <h3 className="text-sm font-bold text-rose-800 dark:text-rose-300">
            Terjadi Kesalahan Tampilan pada Modul Ini
          </h3>
          <p className="text-xs text-rose-700/80 dark:text-rose-400">
            {this.state.error?.message || 'Gagal memuat komponen antarmuka.'}
          </p>
          <button
            onClick={() => this.setState({ hasError: false, error: null })}
            className="px-4 py-1.5 rounded-xl bg-rose-600 text-white text-xs font-medium hover:bg-rose-700 transition-colors"
          >
            Coba Muat Ulang Modul
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export default function App() {
  const [activeTab, setActiveTab] = useState('phishing');
  const [isDark, setIsDark] = useState(() => {
    return localStorage.getItem('theme') === 'dark';
  });

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [activeTab]);

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDark]);

  const toggleDarkMode = () => {
    setIsDark((prev) => !prev);
  };

  return (
    <div className="min-h-screen bg-[#fbfbfd] dark:bg-[#0f1219] text-[#1d1d1f] dark:text-[#f3f4f6] flex flex-col font-sans antialiased selection:bg-[#7000ff]/15 dark:selection:bg-[#0A84FF]/25 selection:text-[#7000ff] dark:selection:text-[#0A84FF] transition-colors duration-200">
      {/* Navigation Bar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isDark={isDark}
        toggleDarkMode={toggleDarkMode}
      />

      {/* Main Service Workspace */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 md:py-8">
        <AppErrorBoundary>
          {activeTab === 'phishing' && <PhishingInspector />}
          {activeTab === 'promptguard' && <PromptGuardFirewall />}
          {activeTab === 'ids' && <NetworkIDSAnalyzer />}
          {activeTab === 'payload' && <PayloadInspector />}
          {activeTab === 'advisor' && <SecurityAdvisorChat />}
          {activeTab === 'evaluation' && <EvaluationLab />}
        </AppErrorBoundary>
      </main>

      {/* Clean Minimalist Footer */}
      <footer className="border-t border-[#e5e5ea] dark:border-white/[0.08] py-4 px-6 bg-white/70 dark:bg-[#141722]/70 text-center text-xs text-[#86868b] dark:text-[#9ca3af] transition-colors">
        <div className="max-w-5xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="font-bold text-[#1d1d1f] dark:text-white">AegisAI</span>
            <span>•</span>
            <span>Sistem Pertahanan Keamanan Informasi</span>
          </div>
          <div className="text-[11px] text-[#86868b] dark:text-[#9ca3af]">
            Universitas Siliwangi
          </div>
        </div>
      </footer>
    </div>
  );
}
