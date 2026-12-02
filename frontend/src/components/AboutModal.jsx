import React from 'react';
import { X, Shield, GraduationCap, CheckCircle } from 'lucide-react';

export default function AboutModal({ isOpen, onClose }) {
  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-sm animate-in fade-in duration-200"
      onClick={onClose}
    >
      <div
        className="apple-card max-w-xl w-full p-6 sm:p-8 space-y-5 shadow-xl bg-white dark:bg-[#181d28] border border-[#e5e5ea] dark:border-white/10"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between pb-3 border-b border-[#e5e5ea] dark:border-white/10">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-[#f5f0ff] dark:bg-[#0A84FF]/15 text-[#7000ff] dark:text-[#0A84FF] border border-[#7000ff]/20 dark:border-[#0A84FF]/30">
              <Shield className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-semibold text-[#1d1d1f] dark:text-white">Informasi Proyek Akademik</h3>
              <p className="text-xs text-[#86868b] dark:text-gray-400">Final Project & PKM-AI — Keamanan Informasi</p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-full text-[#86868b] hover:text-[#1d1d1f] dark:hover:text-white hover:bg-[#f2f2f7] dark:hover:bg-[#2c3345] transition-colors cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Academic Details */}
        <div className="p-4 rounded-xl bg-[#fbfbfd] dark:bg-[#212634] border border-[#e5e5ea] dark:border-white/10 space-y-2 text-xs">
          <div className="flex items-center gap-2 text-[#7000ff] dark:text-[#0A84FF] font-semibold uppercase tracking-wider text-[11px]">
            <GraduationCap className="w-4 h-4" /> Data Akademik
          </div>
          <div className="grid grid-cols-2 gap-2.5 text-[#6e6e73] dark:text-gray-300">
            <div>
              <span className="text-[#86868b] dark:text-gray-400 block text-[11px]">Mata Kuliah:</span>
              <span className="font-medium text-[#1d1d1f] dark:text-white">Keamanan Informasi (KP70065004)</span>
            </div>
            <div>
              <span className="text-[#86868b] dark:text-gray-400 block text-[11px]">Dosen Pengampu:</span>
              <span className="font-medium text-[#1d1d1f] dark:text-white">Muhammad Sidik Asyaky, S.T., M.T.</span>
            </div>
            <div>
              <span className="text-[#86868b] dark:text-gray-400 block text-[11px]">Program Studi:</span>
              <span className="font-medium text-[#1d1d1f] dark:text-white">Informatika, Universitas Siliwangi</span>
            </div>
            <div>
              <span className="text-[#86868b] dark:text-gray-400 block text-[11px]">Semester:</span>
              <span className="font-medium text-[#1d1d1f] dark:text-white">Ganjil 2026/2027</span>
            </div>
          </div>
        </div>

        {/* Scope Checklist */}
        <div className="space-y-2 text-xs">
          <h4 className="font-semibold text-[#1d1d1f] dark:text-white">Pemenuhan Luaran Topik 1 (Defensive AI):</h4>
          <ul className="space-y-2 text-[#6e6e73] dark:text-gray-300">
            <li className="flex items-start gap-2">
              <CheckCircle className="w-4 h-4 text-[#7000ff] dark:text-[#0A84FF] shrink-0 mt-0.5" />
              <span>
                <strong className="text-[#1d1d1f] dark:text-white">Aplikasi Layanan Berjalan:</strong> Web terintegrasi penuh menggunakan backend FastAPI dan antarmuka React + Tailwind CSS.
              </span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle className="w-4 h-4 text-[#7000ff] dark:text-[#0A84FF] shrink-0 mt-0.5" />
              <span>
                <strong className="text-[#1d1d1f] dark:text-white">Detektor Phishing Host-Only:</strong> Model Random Forest 19 fitur host-only bebas bias path + Hardened Whitelist + Live DNS probe.
              </span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle className="w-4 h-4 text-[#7000ff] dark:text-[#0A84FF] shrink-0 mt-0.5" />
              <span>
                <strong className="text-[#1d1d1f] dark:text-white">Modul Pertahanan Berlapis (Rule-Based Demo):</strong> Firewall Prompt Guard 6 lapis, IDS Log Analyzer, dan Payload Inspector berbasis Shannon Entropy.
              </span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle className="w-4 h-4 text-[#7000ff] dark:text-[#0A84FF] shrink-0 mt-0.5" />
              <span>
                <strong className="text-[#1d1d1f] dark:text-white">Laboratorium Evaluasi Empiris:</strong> Precision, Recall, F1-Score, ROC-AUC, audit shortcut learning, dan studi kasus nyata FP/FN.
              </span>
            </li>
          </ul>
        </div>

        {/* Footer */}
        <div className="pt-2 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-[#7000ff] dark:bg-[#0A84FF] hover:bg-[#5e00d9] dark:hover:bg-[#0071e3] text-white text-xs font-medium transition-all shadow-xs cursor-pointer"
          >
            Tutup
          </button>
        </div>
      </div>
    </div>
  );
}
