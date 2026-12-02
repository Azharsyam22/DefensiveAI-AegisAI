import React, { useState, useRef, useEffect } from 'react';
import { AlertCircle, CheckCircle, ArrowRight, Copy, Check, ShieldCheck } from 'lucide-react';

export default function NetworkIDSAnalyzer() {
  const [logs, setLogs] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);
  const inputRef = useRef(null);
  const abortControllerRef = useRef(null);

  const MAX_LOGS_LENGTH = 15000;

  const presets = [
    {
      label: 'Sampel Log Multi-Vektor (SQLi, XSS, LFI)',
      logs: `192.168.1.10 - - [14/Nov/2026:14:00:01 +0700] "GET /index.php HTTP/1.1" 200 4210
103.20.12.5 - - [14/Nov/2026:14:01:10 +0700] "GET /login.php?user=admin' OR 1=1-- HTTP/1.1" 200 8920
103.20.12.5 - - [14/Nov/2026:14:01:25 +0700] "GET /search?q=<script>alert('test')</script> HTTP/1.1" 403 480
45.33.32.156 - - [14/Nov/2026:14:02:01 +0700] "GET /download?file=../../../../etc/passwd HTTP/1.1" 404 220
114.122.50.8 - - [14/Nov/2026:14:03:00 +0700] "POST /api/v1/auth/login HTTP/1.1" 401 320
114.122.50.8 - - [14/Nov/2026:14:03:02 +0700] "POST /api/v1/auth/login HTTP/1.1" 401 320
192.168.1.15 - - [14/Nov/2026:14:03:30 +0700] "GET /catalog/products HTTP/1.1" 200 6420`
    },
    {
      label: 'Sampel Log Akses Normal',
      logs: `192.168.1.20 - - [14/Nov/2026:14:00:00 +0700] "GET /home HTTP/1.1" 200 5200
192.168.1.20 - - [14/Nov/2026:14:00:01 +0700] "GET /assets/logo.png HTTP/1.1" 304 0
192.168.1.25 - - [14/Nov/2026:14:00:05 +0700] "GET /about HTTP/1.1" 200 3100`
    }
  ];

  useEffect(() => {
    inputRef.current?.focus({ preventScroll: true });
    return () => {
      abortControllerRef.current?.abort();
    };
  }, []);

  const handleApplyPreset = (p) => {
    setLogs(p.logs);
    setResult(null);
    setError(null);
    inputRef.current?.focus();
  };

  const handleAnalyze = async (e) => {
    e?.preventDefault();
    const cleanLogs = logs.trim();
    if (!cleanLogs || loading) return;

    if (cleanLogs.length > MAX_LOGS_LENGTH) {
      setError(`Ukuran log melebihi batas operasional (${MAX_LOGS_LENGTH} karakter).`);
      return;
    }

    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setLoading(true);
    setError(null);

    const timeoutId = setTimeout(() => {
      controller.abort();
    }, 10000);

    try {
      const response = await fetch('/api/ids/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ logs: cleanLogs, log_type: 'auto' }),
        signal: controller.signal
      });
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      if (err.name === 'AbortError') {
        setError('Pemeriksaan dibatalkan atau waktu permintaan habis (timeout 10 detik).');
      } else {
        setError('Gagal menghubungi backend AegisAI. Pastikan server aktif di port 8000.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleCopyRules = () => {
    if (!result?.recommended_rules) return;
    navigator.clipboard.writeText(result.recommended_rules.join('\n'));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      {/* Title & Badge Header */}
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-purple-50 dark:bg-purple-950/30 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800/40 text-xs font-semibold">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Deteksi Hibrida (Signature WAF & Anomali Jaringan Aktif)</span>
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-[#1d1d1f] dark:text-white">
          Analisis Log Server & Deteksi IDS
        </h1>
        <p className="text-xs text-[#86868b] dark:text-[#9ca3af] max-w-lg mx-auto">
          Inspeksi log akses web untuk mengidentifikasi anomali lalu lintas dan signature serangan siber.
        </p>

        {/* Presets */}
        <div className="flex flex-wrap items-center justify-center gap-2 pt-2">
          <span className="text-[11px] text-[#86868b] dark:text-[#9ca3af]">Coba sampel log:</span>
          {presets.map((p, idx) => (
            <button
              key={idx}
              onClick={() => handleApplyPreset(p)}
              className="text-[11px] px-3 py-1 rounded-full bg-white dark:bg-[#1f2432] border border-[#e5e5ea] dark:border-white/10 text-[#1d1d1f] dark:text-[#f3f4f6] hover:border-[#7000ff] dark:hover:border-[#0A84FF] hover:text-[#7000ff] dark:hover:text-[#0A84FF] transition-all cursor-pointer shadow-2xs font-mono"
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* Main Card */}
      <div className="apple-card p-6 sm:p-7 space-y-4">
        <form onSubmit={handleAnalyze} className="space-y-3">
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-[#1d1d1f] dark:text-[#f3f4f6]">
                Baris Log Web Server (Format Apache, Nginx, atau Syslog)
              </label>
              <span className={`text-[10px] font-mono ${logs.length > 12000 ? 'text-amber-600 font-bold' : 'text-[#86868b]'}`}>
                {logs.length} / {MAX_LOGS_LENGTH}
              </span>
            </div>
            <textarea
              ref={inputRef}
              rows={6}
              value={logs}
              maxLength={MAX_LOGS_LENGTH}
              onChange={(e) => {
                setLogs(e.target.value);
                if (error) setError(null);
              }}
              placeholder="Tempel baris access log di sini..."
              className="w-full px-4 py-3 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] border border-transparent dark:border-white/10 focus:border-[#7000ff] dark:focus:border-[#0A84FF] focus:bg-white dark:focus:bg-[#181d28] text-xs text-[#1d1d1f] dark:text-white placeholder-[#86868b] focus:outline-none transition-all resize-none font-mono"
            />
          </div>

          <div className="flex items-center gap-2 pt-1">
            <button
              type="submit"
              disabled={loading || !logs.trim()}
              className="flex-1 py-2.5 px-5 rounded-xl bg-[#7000ff] dark:bg-[#0A84FF] hover:bg-[#5e00d9] dark:hover:bg-[#0071e3] disabled:opacity-40 text-white font-medium text-xs transition-all shadow-sm cursor-pointer flex items-center justify-center gap-2"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <span className="w-3.5 h-3.5 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                  Menganalisis Pola Log...
                </span>
              ) : (
                <>
                  <span>Analisis Baris Log</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </>
              )}
            </button>

            {(logs || result) && (
              <button
                type="button"
                onClick={() => {
                  setLogs('');
                  setResult(null);
                  setError(null);
                  inputRef.current?.focus();
                }}
                className="py-2.5 px-4 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] hover:bg-[#e5e5ea] dark:hover:bg-[#2b3244] text-[#1d1d1f] dark:text-[#f3f4f6] font-medium text-xs transition-all cursor-pointer"
              >
                Hapus
              </button>
            )}
          </div>
        </form>

        {/* Error Banner */}
        {error && (
          <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-900/40 text-xs text-rose-800 dark:text-rose-200 flex items-center justify-between gap-2">
            <div className="flex items-center gap-1.5">
              <AlertCircle className="w-4 h-4 shrink-0 text-rose-600 dark:text-rose-400" />
              <span>{error}</span>
            </div>
            <button
              onClick={handleAnalyze}
              className="px-2.5 py-1 rounded bg-rose-600 text-white font-semibold hover:bg-rose-700 transition-colors shrink-0 text-[11px]"
            >
              Coba lagi
            </button>
          </div>
        )}

        {/* Results */}
        {result && !loading && (
          <div className="pt-4 border-t border-[#e5e5ea] dark:border-white/10 space-y-4">
            <div
              className={`p-5 rounded-2xl border transition-all ${result.anomalies_detected > 0
                ? 'bg-rose-50/50 dark:bg-rose-950/25 border-rose-200/80 dark:border-rose-900/40'
                : 'bg-emerald-50/50 dark:bg-emerald-950/25 border-emerald-200/80 dark:border-emerald-900/40'
                }`}
            >
              <div className="flex items-center justify-between gap-3 pb-3 border-b border-black/[0.04] dark:border-white/5">
                <div className="flex items-center gap-3">
                  <div
                    className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${result.anomalies_detected > 0 ? 'bg-rose-500 text-white' : 'bg-emerald-500 text-white'
                      }`}
                  >
                    {result.anomalies_detected > 0 ? <AlertCircle className="w-5 h-5" /> : <CheckCircle className="w-5 h-5" />}
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-[#1d1d1f] dark:text-white leading-tight">
                      {result.anomalies_detected > 0 ? 'Anomali Keamanan Terdeteksi' : 'Lalu Lintas Normal'}
                    </h3>
                    <p className="text-xs text-[#86868b] dark:text-[#9ca3af] mt-0.5">
                      {result.anomalies_detected} anomali dari {result.total_analyzed} baris log yang diperiksa
                    </p>
                  </div>
                </div>

                <div className="text-right shrink-0">
                  <span
                    className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold font-mono border tabular-nums ${result.anomalies_detected > 0
                      ? 'bg-rose-100 dark:bg-rose-900/40 text-rose-700 dark:text-rose-300 border-rose-200'
                      : 'bg-emerald-100 dark:bg-emerald-900/40 text-emerald-700 dark:text-emerald-300 border-emerald-200'
                      }`}
                  >
                    <span>Tingkat Ancaman: {result.anomalies_detected > 0 ? 'Tinggi' : 'Bersih'}</span>
                  </span>
                </div>
              </div>

              {/* Attack Breakdown Chips */}
              {result.attack_breakdown && Object.keys(result.attack_breakdown).length > 0 && (
                <div className="pt-3 pb-1 flex flex-wrap gap-1.5 text-xs font-mono">
                  {Object.entries(result.attack_breakdown).map(([atk, count], idx) => (
                    <span
                      key={idx}
                      className="px-2.5 py-1 rounded-lg bg-white dark:bg-[#181d28] border border-black/[0.06] dark:border-white/10 text-rose-700 dark:text-rose-300 font-semibold"
                    >
                      {atk}: {count}
                    </span>
                  ))}
                </div>
              )}

              {result.defense_summary && (
                <p className="pt-2 text-xs text-[#515154] dark:text-[#c7c7cc] leading-relaxed">
                  {result.defense_summary}
                </p>
              )}
            </div>

            {/* Flagged Events Detail */}
            {result.flagged_events && result.flagged_events.length > 0 && (
              <div className="space-y-2">
                <span className="text-[10px] font-semibold text-[#86868b] uppercase tracking-wider block">
                  Rincian Kejadian Mencurigakan ({result.flagged_events.length})
                </span>
                <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
                  {result.flagged_events.map((ev, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] border border-black/[0.04] dark:border-white/10 text-xs space-y-1"
                    >
                      <div className="flex items-center justify-between gap-2 font-mono">
                        <span className="font-bold text-rose-700 dark:text-rose-300">
                          Baris #{ev.line_number}: {ev.attack_category}
                        </span>
                        <span className="text-[10px] px-2 py-0.5 rounded bg-white dark:bg-[#181d28] border border-black/[0.06] dark:border-white/10">
                          Skor: {ev.anomaly_score}
                        </span>
                      </div>
                      <div className="font-mono text-[11px] text-[#515154] dark:text-gray-300 truncate">
                        IP: {ev.source_ip} • {ev.method} {ev.endpoint} (HTTP {ev.status_code})
                      </div>
                      <div className="text-[11px] text-emerald-700 dark:text-emerald-400">
                        Mitigasi: {ev.mitigation}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Recommended WAF / Firewall Rules */}
            {result.recommended_rules && result.recommended_rules.length > 0 && (
              <div className="p-3.5 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] border border-black/[0.04] dark:border-white/10 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold text-[#1d1d1f] dark:text-white">
                    Rekomendasi Aturan WAF / Suricata
                  </span>
                  <button
                    type="button"
                    onClick={handleCopyRules}
                    className="text-[11px] text-[#7000ff] dark:text-[#0A84FF] hover:underline flex items-center gap-1 cursor-pointer font-mono"
                  >
                    {copied ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    <span>{copied ? 'Tersalin' : 'Salin Aturan'}</span>
                  </button>
                </div>
                <pre className="p-2.5 rounded-lg bg-white dark:bg-[#181d28] border border-black/[0.06] dark:border-white/10 font-mono text-[11px] text-[#1d1d1f] dark:text-gray-200 overflow-x-auto">
                  {result.recommended_rules.join('\n')}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
