import React, { useState, useRef, useEffect } from 'react';
import {
  AlertCircle,
  CheckCircle,
  ArrowRight,
  Copy,
  Check,
  Globe,
  ShieldCheck,
  ChevronDown,
  ChevronUp,
  Sparkles,
  Info
} from 'lucide-react';

export default function PhishingInspector() {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [copiedJson, setCopiedJson] = useState(false);
  const [copiedIndicators, setCopiedIndicators] = useState(false);
  const [accordionOpen, setAccordionOpen] = useState(false);
  const abortControllerRef = useRef(null);
  const inputRef = useRef(null);

  const MAX_URL_LENGTH = 2048;

  const presets = [
    { label: 'Portal Kampus Unsil', url: 'https://unsil.ac.id/profil/sejarah' },
    { label: 'Portal KlikBCA (login.jsp)', url: 'https://klikbca.com/login.jsp' },
    { label: 'Umpan Login Bank (.top)', url: 'http://bca-klik-verifikasi-keamanan.top/login.php' },
    { label: 'Umpan Update PIN (.xyz)', url: 'http://mandiri-livin-auth-login.xyz/update-pin' },
    { label: 'Host IP Mentah', url: 'http://45.33.32.156/bank-login.php' }
  ];

  useEffect(() => {
    inputRef.current?.focus({ preventScroll: true });
    return () => {
      abortControllerRef.current?.abort();
    };
  }, []);

  const handleApplyPreset = (p) => {
    setUrl(p.url);
    setResult(null);
    setError(null);
    inputRef.current?.focus();
  };

  const handleAnalyze = async (e) => {
    e?.preventDefault();
    const cleanUrl = url.trim();
    if (!cleanUrl || loading) return;

    if (cleanUrl.length > MAX_URL_LENGTH) {
      setError(`Panjang URL melebihi batas operasional (${MAX_URL_LENGTH} karakter).`);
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
      const response = await fetch('/api/phishing/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: cleanUrl }),
        signal: controller.signal
      });
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`Server merespons dengan status HTTP ${response.status}`);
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

  const handleCopyJson = () => {
    if (!result) return;
    navigator.clipboard.writeText(JSON.stringify(result, null, 2));
    setCopiedJson(true);
    setTimeout(() => setCopiedJson(false), 2000);
  };

  const handleCopyIndicators = () => {
    if (!result?.indicators) return;
    navigator.clipboard.writeText(result.indicators.join('\n'));
    setCopiedIndicators(true);
    setTimeout(() => setCopiedIndicators(false), 2000);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      {/* Title & Badge Header */}
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-purple-50 dark:bg-purple-950/30 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800/40 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          <span>ML Terevaluasi (Model Host-Only Bebas Bias Path)</span>
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-[#1d1d1f] dark:text-white">
          Pemeriksa Keamanan Tautan
        </h1>
        <p className="text-xs text-[#86868b] dark:text-[#9ca3af] max-w-lg mx-auto">
          Layanan deteksi dini berbasis machine learning dan DNS real-time untuk memeriksa keabsahan tautan web.
        </p>

        {/* Neutral Sample Chips */}
        <div className="flex flex-wrap items-center justify-center gap-2 pt-2">
          <span className="text-[11px] text-[#86868b] dark:text-[#9ca3af]">Coba sampel target:</span>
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

      {/* Main Inspection Card */}
      <div className="apple-card p-6 sm:p-7 space-y-5">
        <form onSubmit={handleAnalyze} className="space-y-3">
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-[#1d1d1f] dark:text-[#f3f4f6]">
                Alamat Website atau URL Target
              </label>
              <span className={`text-[10px] font-mono ${url.length > 1800 ? 'text-amber-600 font-bold' : 'text-[#86868b]'}`}>
                {url.length} / {MAX_URL_LENGTH}
              </span>
            </div>
            <div className="relative">
              <input
                ref={inputRef}
                type="text"
                value={url}
                maxLength={MAX_URL_LENGTH}
                onChange={(e) => {
                  setUrl(e.target.value);
                  if (error) setError(null);
                }}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    handleAnalyze(e);
                  }
                }}
                placeholder="https://example.com/login"
                className="w-full px-4 py-3 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] border border-transparent dark:border-white/10 focus:border-[#7000ff] dark:focus:border-[#0A84FF] focus:bg-white dark:focus:bg-[#181d28] text-sm text-[#1d1d1f] dark:text-white placeholder-[#86868b] dark:placeholder-[#6b7280] focus:outline-none transition-all font-mono"
              />
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center gap-2 pt-1">
            <button
              type="submit"
              disabled={loading || !url.trim()}
              className="flex-1 py-2.5 px-5 rounded-xl bg-[#7000ff] dark:bg-[#0A84FF] hover:bg-[#5e00d9] dark:hover:bg-[#0071e3] disabled:opacity-40 text-white font-medium text-xs transition-all shadow-sm cursor-pointer flex items-center justify-center gap-2"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <span className="w-3.5 h-3.5 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                  Menganalisis Tautan...
                </span>
              ) : (
                <>
                  <span>Periksa Keamanan Tautan</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </>
              )}
            </button>

            {(url || result) && (
              <button
                type="button"
                onClick={() => {
                  setUrl('');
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

        {/* Loading Skeleton */}
        {loading && (
          <div className="pt-4 border-t border-[#e5e5ea] dark:border-white/10 space-y-3 animate-pulse">
            <div className="h-20 bg-black/5 dark:bg-white/5 rounded-2xl" />
            <div className="h-10 bg-black/5 dark:bg-white/5 rounded-xl" />
          </div>
        )}

        {/* Friendly Error Banner */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-900/40 text-xs text-rose-800 dark:text-rose-200 flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 text-rose-600 dark:text-rose-400" />
              <span>{error}</span>
            </div>
            <button
              onClick={handleAnalyze}
              className="px-3 py-1 rounded-lg bg-rose-600 text-white font-semibold hover:bg-rose-700 transition-colors shrink-0 cursor-pointer"
            >
              Coba lagi
            </button>
          </div>
        )}

        {/* Analysis Results */}
        {result && !loading && (
          <div className="pt-4 border-t border-[#e5e5ea] dark:border-white/10 space-y-4">
            {/* Verdict Hero Box */}
            <div
              className={`p-5 rounded-2xl border transition-all ${result.verdict === 'PHISHING'
                ? 'bg-rose-50/50 dark:bg-rose-950/25 border-rose-200/80 dark:border-rose-900/40'
                : result.verdict === 'SUSPICIOUS'
                  ? 'bg-amber-50/50 dark:bg-amber-950/25 border-amber-200/80 dark:border-amber-900/40'
                  : 'bg-emerald-50/50 dark:bg-emerald-950/25 border-emerald-200/80 dark:border-emerald-900/40'
                }`}
            >
              <div className="flex items-center justify-between gap-3 pb-3 border-b border-black/[0.04] dark:border-white/5">
                <div className="flex items-center gap-3">
                  <div
                    className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${result.verdict === 'PHISHING'
                      ? 'bg-rose-500 text-white'
                      : result.verdict === 'SUSPICIOUS'
                        ? 'bg-amber-500 text-white'
                        : 'bg-emerald-500 text-white'
                      }`}
                  >
                    {result.verdict === 'PHISHING' || result.verdict === 'SUSPICIOUS' ? (
                      <AlertCircle className="w-5 h-5" />
                    ) : (
                      <CheckCircle className="w-5 h-5" />
                    )}
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-[#1d1d1f] dark:text-white leading-tight">
                      {result.verdict === 'PHISHING'
                        ? 'Terindikasi Phishing'
                        : result.verdict === 'SUSPICIOUS'
                          ? 'Tautan Mencurigakan'
                          : 'Tautan Dinyatakan Aman'}
                    </h3>
                    <p className="text-xs text-[#86868b] dark:text-[#9ca3af] mt-0.5">
                      Kategori: {result.threat_category}
                    </p>
                  </div>
                </div>

                <div className="text-right shrink-0">
                  <div className="text-[10px] uppercase font-semibold text-[#86868b] dark:text-[#9ca3af] mb-0.5">
                    Skor Risiko Akhir
                  </div>
                  <span
                    className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold font-mono border tabular-nums ${result.verdict === 'PHISHING'
                      ? 'bg-rose-100 dark:bg-rose-900/40 text-rose-700 dark:text-rose-300 border-rose-200 dark:border-rose-800/40'
                      : result.verdict === 'SUSPICIOUS'
                        ? 'bg-amber-100 dark:bg-amber-900/40 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800/40'
                        : 'bg-emerald-100 dark:bg-emerald-900/40 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800/40'
                      }`}
                  >
                    <span>{Math.round(result.confidence_score * 100)}%</span>
                    <span className="text-[10px] uppercase font-sans font-normal opacity-80">
                      Tingkat {result.risk_level}
                    </span>
                  </span>
                </div>
              </div>

              {/* Live Web & DNS Telemetry */}
              {result.live_probe && (
                <div className="pt-3 pb-1 flex flex-wrap items-center gap-1.5 text-[11px] font-mono">
                  <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border bg-white dark:bg-[#181d28] border-black/[0.06] dark:border-white/10 text-[#1d1d1f] dark:text-gray-200">
                    <Globe className="w-3 h-3 text-[#7000ff] dark:text-[#0A84FF]" />
                    {result.live_probe.domain_resolved ? `IP: ${result.live_probe.ip_address}` : 'DNS Tidak Terdaftar'}
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border bg-white dark:bg-[#181d28] border-black/[0.06] dark:border-white/10 ${result.live_probe.is_https ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400'
                      }`}
                  >
                    <ShieldCheck className="w-3 h-3" />
                    {result.live_probe.is_https ? 'HTTPS Terenkripsi' : 'HTTP Polos'}
                  </span>
                  {result.live_probe.http_status && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white dark:bg-[#181d28] text-[#1d1d1f] dark:text-gray-200 border border-black/[0.06] dark:border-white/10">
                      HTTP {result.live_probe.http_status}
                    </span>
                  )}
                </div>
              )}

              {/* Explanation Text */}
              <p className="pt-2 text-xs text-[#515154] dark:text-[#c7c7cc] leading-relaxed">
                {result.explanation}
              </p>

              {/* Remediation Suggestions */}
              {result.remediation && result.remediation.length > 0 && (
                <div className="mt-3 p-3 rounded-xl bg-white/80 dark:bg-[#181d28]/80 border border-black/[0.06] dark:border-white/10 text-xs space-y-1">
                  <span className="font-semibold block text-[#1d1d1f] dark:text-white">Rekomendasi Tindakan:</span>
                  <ul className="list-disc list-inside space-y-0.5 text-[11px] text-[#515154] dark:text-gray-300">
                    {result.remediation.map((r, idx) => (
                      <li key={idx}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            {/* Accordion: "Kenapa hasilnya begini?" (FASE 4 Item 2) */}
            <div className="apple-card overflow-hidden">
              <button
                type="button"
                onClick={() => setAccordionOpen(!accordionOpen)}
                className="w-full p-4 flex items-center justify-between text-left hover:bg-black/[0.02] dark:hover:bg-white/[0.02] transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-2">
                  <Info className="w-4 h-4 text-[#7000ff] dark:text-[#0A84FF]" />
                  <span className="text-xs font-semibold text-[#1d1d1f] dark:text-white">
                    Kenapa hasilnya begini? (Dekomposisi ML, Heuristik & Whitelist)
                  </span>
                </div>
                {accordionOpen ? <ChevronUp className="w-4 h-4 text-[#86868b]" /> : <ChevronDown className="w-4 h-4 text-[#86868b]" />}
              </button>

              {accordionOpen && (
                <div className="p-4 pt-1 border-t border-black/[0.04] dark:border-white/5 space-y-3 bg-[#fbfbfd] dark:bg-[#161a24] text-xs">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                    {/* Layer 1: ML Model Score */}
                    <div className="p-3 rounded-xl bg-white dark:bg-[#1c2230] border border-black/[0.06] dark:border-white/10 space-y-1">
                      <div className="text-[10px] font-semibold uppercase text-purple-700 dark:text-purple-300">
                        1. Probabilitas Model ML (Host-Only)
                      </div>
                      <div className="text-xl font-bold font-mono text-[#1d1d1f] dark:text-white tabular-nums">
                        {result.ml_model_score !== undefined ? `${(result.ml_model_score * 100).toFixed(1)}%` : '-'}
                      </div>
                      <p className="text-[10px] text-[#86868b] leading-tight">
                        Probabilitas inferensi murni model Random Forest host-only (ambang operasional FPR&le;1%: 79.4%).
                      </p>
                    </div>

                    {/* Layer 2: Heuristic Score */}
                    <div className="p-3 rounded-xl bg-white dark:bg-[#1c2230] border border-black/[0.06] dark:border-white/10 space-y-1">
                      <div className="text-[10px] font-semibold uppercase text-blue-700 dark:text-blue-300">
                        2. Heuristik Leksikal / IOC
                      </div>
                      <div className="text-xl font-bold font-mono text-[#1d1d1f] dark:text-white tabular-nums">
                        {result.heuristic_score !== undefined ? `${(result.heuristic_score * 100).toFixed(1)}%` : '-'}
                      </div>
                      <p className="text-[10px] text-[#86868b] leading-tight">
                        Deteksi signature leksikal (IP mentah, punycode, TLD murah, combosquatting).
                      </p>
                    </div>

                    {/* Layer 3: Whitelist Decision */}
                    <div className="p-3 rounded-xl bg-white dark:bg-[#1c2230] border border-black/[0.06] dark:border-white/10 space-y-1">
                      <div className="text-[10px] font-semibold uppercase text-emerald-700 dark:text-emerald-300">
                        3. Status Whitelist
                      </div>
                      <div className="text-xs font-bold font-mono text-[#1d1d1f] dark:text-white">
                        {result.whitelist_decision || 'NOT_WHITELISTED'}
                      </div>
                      <p className="text-[10px] text-[#86868b] leading-tight">
                        {result.whitelist_reason || 'Bukan domain whitelist resmi.'}
                      </p>
                    </div>
                  </div>

                  {/* Copy JSON Button */}
                  <div className="pt-1 flex items-center justify-end">
                    <button
                      type="button"
                      onClick={handleCopyJson}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white dark:bg-[#212634] border border-[#e5e5ea] dark:border-white/10 text-xs font-mono hover:text-[#7000ff] dark:hover:text-[#0A84FF] transition-colors cursor-pointer"
                    >
                      {copiedJson ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                      <span>{copiedJson ? 'Hasil JSON Tersalin!' : 'Salin Hasil Lengkap (JSON)'}</span>
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* Technical Indicators */}
            {result.indicators && result.indicators.length > 0 && (
              <div className="space-y-1.5 pt-1">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-semibold text-[#86868b] uppercase tracking-wider">
                    Indikator Teknis
                  </span>
                  <button
                    onClick={handleCopyIndicators}
                    className="text-[11px] text-[#7000ff] dark:text-[#0A84FF] hover:underline flex items-center gap-1 cursor-pointer font-mono"
                  >
                    {copiedIndicators ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedIndicators ? 'Tersalin' : 'Salin Indikator'}</span>
                  </button>
                </div>
                <div className="flex flex-wrap gap-1.5 font-mono text-[11px]">
                  {result.indicators.map((ind, idx) => (
                    <span
                      key={idx}
                      className="px-2.5 py-1 rounded-lg bg-[#f5f5f7] dark:bg-[#212634] text-[#1d1d1f] dark:text-gray-200 border border-black/[0.03] dark:border-white/5"
                    >
                      {ind}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
