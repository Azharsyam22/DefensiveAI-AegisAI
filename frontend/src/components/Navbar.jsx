import React from 'react';
import { ShieldAlert, Cpu, Activity, FileCode, MessageSquare, BarChart3, Sun, Moon } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, isDark, toggleDarkMode }) {
  const tabs = [
    { id: 'phishing', label: 'Pemeriksa Tautan', icon: ShieldAlert },
    { id: 'promptguard', label: 'Pelindung Chatbot', icon: Cpu },
    { id: 'ids', label: 'Analisis Log Jaringan', icon: Activity },
    { id: 'payload', label: 'Analisis Skrip', icon: FileCode },
    { id: 'advisor', label: 'Asisten Keamanan', icon: MessageSquare },
    { id: 'evaluation', label: 'Evaluasi Model', icon: BarChart3 },
  ];

  return (
    <header className="sticky top-0 z-50 w-full bg-white/80 dark:bg-[#141722]/80 backdrop-blur-xl border-b border-[#e5e5ea] dark:border-white/[0.08] transition-colors">
      <div className="w-full px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between gap-3 lg:grid lg:grid-cols-[1fr_auto_1fr] lg:items-center">
        {/* Left: "AegisAI" Brand */}
        <div className="flex items-center shrink-0 lg:justify-self-start">
          <span className="font-bold text-base sm:text-lg tracking-tight text-[#1d1d1f] dark:text-white">
            Aegis<span className="text-[#7000ff] dark:text-[#0A84FF]">AI</span>
          </span>
        </div>

        {/* Center: Single-row true horizontal center from lg (1024px+) without overlapping */}
        <div className="hidden lg:flex justify-center lg:justify-self-center">
          <nav className="flex items-center gap-0.5 xl:gap-1 p-1 rounded-full bg-[#f2f2f7] dark:bg-[#1f2432] border border-black/[0.04] dark:border-white/[0.06] transition-colors shadow-2xs">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-1.5 px-2.5 xl:px-3.5 py-1.5 rounded-full text-[11px] xl:text-xs transition-all whitespace-nowrap cursor-pointer ${
                    isActive
                      ? 'bg-white dark:bg-[#2c3345] text-[#1d1d1f] dark:text-white font-bold shadow-xs'
                      : 'text-[#86868b] dark:text-[#9ca3af] hover:text-[#1d1d1f] dark:hover:text-white font-medium'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? 'text-[#7000ff] dark:text-[#0A84FF]' : 'text-[#86868b]'}`} />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Right: Theme Toggle Button */}
        <div className="flex items-center shrink-0 lg:justify-self-end">
          <button
            type="button"
            onClick={toggleDarkMode}
            title={isDark ? 'Beralih ke Mode Terang' : 'Beralih ke Mode Gelap'}
            className="flex items-center justify-center w-8 h-8 rounded-full bg-[#f2f2f7] dark:bg-[#1f2432] hover:bg-[#e5e5ea] dark:hover:bg-[#2c3345] border border-black/[0.06] dark:border-white/[0.08] transition-all cursor-pointer shadow-xs"
          >
            {isDark ? (
              <Sun className="w-4 h-4 text-[#0A84FF] transition-transform duration-200" />
            ) : (
              <Moon className="w-4 h-4 text-[#7000ff] transition-transform duration-200" />
            )}
          </button>
        </div>
      </div>

      {/* Mobile/Tablet view navigation bar (< 1024px) with horizontal smooth scrolling */}
      <div className="lg:hidden flex pb-2.5 px-4 overflow-x-auto scrollbar-none">
        <nav className="flex items-center gap-1 p-1 rounded-full bg-[#f2f2f7] dark:bg-[#1f2432] border border-black/[0.04] dark:border-white/[0.06] min-w-max shadow-2xs mx-auto">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-xs whitespace-nowrap cursor-pointer transition-all ${
                  isActive
                    ? 'bg-white dark:bg-[#2c3345] text-[#1d1d1f] dark:text-white font-bold shadow-xs'
                    : 'text-[#86868b] dark:text-[#9ca3af]'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? 'text-[#7000ff] dark:text-[#0A84FF]' : 'text-[#86868b]'}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
