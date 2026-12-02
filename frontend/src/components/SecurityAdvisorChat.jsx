import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Sparkles, AlertCircle } from 'lucide-react';

function formatInline(text) {
  if (!text) return null;
  const codeParts = text.split(/(`[^`]+`)/g);
  return codeParts.map((part, i) => {
    if (part.startsWith('`') && part.endsWith('`')) {
      return (
        <code key={i} className="px-1.5 py-0.5 rounded bg-black/5 dark:bg-white/10 font-mono text-[11px] text-[#7000ff] dark:text-[#0A84FF]">
          {part.slice(1, -1)}
        </code>
      );
    }
    const boldParts = part.split(/(\*\*[^*]+\*\*)/g);
    return boldParts.map((bPart, j) => {
      if (bPart.startsWith('**') && bPart.endsWith('**')) {
        return <strong key={`${i}-${j}`} className="font-semibold text-[#1d1d1f] dark:text-white">{bPart.slice(2, -2)}</strong>;
      }
      return bPart;
    });
  });
}

function MarkdownMessage({ content }) {
  if (!content) return null;

  const sections = [];
  const codeBlockRegex = /```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g;
  let lastIndex = 0;
  let match;

  while ((match = codeBlockRegex.exec(content)) !== null) {
    if (match.index > lastIndex) {
      sections.push({ type: 'text', content: content.slice(lastIndex, match.index) });
    }
    sections.push({ type: 'code', lang: match[1] || 'bash', code: match[2].trim() });
    lastIndex = match.index + match[0].length;
  }
  if (lastIndex < content.length) {
    sections.push({ type: 'text', content: content.slice(lastIndex) });
  }

  return (
    <div className="space-y-2 text-xs leading-relaxed">
      {sections.map((sec, sIdx) => {
        if (sec.type === 'code') {
          return (
            <div key={sIdx} className="my-2 rounded-xl overflow-hidden border border-black/10 dark:border-white/10 bg-[#1e1e24] text-gray-200">
              <div className="flex items-center justify-between px-3 py-1 bg-black/40 text-[10px] font-mono text-gray-400">
                <span>{sec.lang || 'code'}</span>
                <button
                  type="button"
                  onClick={() => navigator.clipboard.writeText(sec.code)}
                  className="hover:text-white transition-colors cursor-pointer"
                >
                  Salin
                </button>
              </div>
              <pre className="p-3 font-mono text-[11px] overflow-x-auto text-[#e2e8f0]">
                <code>{sec.code}</code>
              </pre>
            </div>
          );
        }

        const lines = sec.content.split('\n');
        const elements = [];
        let currentList = [];
        let listType = null;

        const flushList = () => {
          if (currentList.length > 0) {
            if (listType === 'ol') {
              elements.push(
                <ol key={`ol-${elements.length}`} className="space-y-1.5 my-1.5 pl-0.5">
                  {currentList.map((item, lIdx) => (
                    <li key={lIdx} className="flex items-start gap-2">
                      <span className="font-mono text-[11px] text-[#7000ff] dark:text-[#0A84FF] font-bold shrink-0">{item.num}.</span>
                      <div className="flex-1">{formatInline(item.text)}</div>
                    </li>
                  ))}
                </ol>
              );
            } else {
              elements.push(
                <ul key={`ul-${elements.length}`} className="space-y-1.5 my-1.5 pl-0.5">
                  {currentList.map((item, lIdx) => (
                    <li key={lIdx} className="flex items-start gap-2">
                      <span className="text-[#7000ff] dark:text-[#0A84FF] text-base leading-4 shrink-0">•</span>
                      <div className="flex-1">{formatInline(item.text)}</div>
                    </li>
                  ))}
                </ul>
              );
            }
            currentList = [];
            listType = null;
          }
        };

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i];
          const trimmed = line.trim();

          if (!trimmed) {
            flushList();
            continue;
          }

          if (trimmed.startsWith('### ')) {
            flushList();
            elements.push(
              <h4 key={`h4-${i}`} className="font-bold text-xs sm:text-sm text-[#1d1d1f] dark:text-white mt-2.5 mb-1">
                {formatInline(trimmed.slice(4))}
              </h4>
            );
            continue;
          }
          if (trimmed.startsWith('## ')) {
            flushList();
            elements.push(
              <h3 key={`h3-${i}`} className="font-bold text-sm sm:text-base text-[#1d1d1f] dark:text-white mt-3 mb-1.5">
                {formatInline(trimmed.slice(3))}
              </h3>
            );
            continue;
          }
          if (trimmed.startsWith('# ')) {
            flushList();
            elements.push(
              <h2 key={`h2-${i}`} className="font-bold text-base sm:text-lg text-[#1d1d1f] dark:text-white mt-3.5 mb-2">
                {formatInline(trimmed.slice(2))}
              </h2>
            );
            continue;
          }

          const numMatch = trimmed.match(/^(\d+)\.\s+(.*)$/);
          if (numMatch) {
            if (listType && listType !== 'ol') flushList();
            listType = 'ol';
            currentList.push({ num: numMatch[1], text: numMatch[2] });
            continue;
          }

          const bulletMatch = trimmed.match(/^[-*]\s+(.*)$/);
          if (bulletMatch) {
            if (listType && listType !== 'ul') flushList();
            listType = 'ul';
            currentList.push({ text: bulletMatch[1] });
            continue;
          }

          flushList();
          elements.push(
            <p key={`p-${i}`} className="my-1">
              {formatInline(trimmed)}
            </p>
          );
        }

        flushList();
        return <div key={sIdx}>{elements}</div>;
      })}
    </div>
  );
}

export default function SecurityAdvisorChat() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Halo! Saya adalah AegisAI. Anda dapat berkonsultasi seputar strategi pertahanan siber, panduan penggunaan modul AegisAI, arsitektur guardrail AI, penanganan insiden phishing, atau kepatuhan standar NIST & OWASP.',
      references: ['NIST Cybersecurity Framework 2.0', 'OWASP Top 10 for LLM Applications'],
      engine: 'Memuat...',
      sources_grounding: ['NIST CSF 2.0', 'Dokumentasi AegisAI']
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [status, setStatus] = useState({
    has_gemini_key: false,
    active_engine: 'Memuat...',
    model_name: ''
  });
  const abortControllerRef = useRef(null);
  const feedContainerRef = useRef(null);
  const inputRef = useRef(null);

  const MAX_INPUT_LENGTH = 1000;

  const suggestions = [
    'Bagaimana cara melindungi chatbot dari serangan prompt injection?',
    'Apa temuan shortcut learning pada benchmark PhiUSIIL?',
    'Bagaimana strategi pertahanan menghadapi ransomware?',
    'Berapa peningkatan keamanan setelah whitelist AegisAI diperbaiki?'
  ];

  useEffect(() => {
    let ignore = false;
    async function loadStatus() {
      try {
        const resp = await fetch('/api/advisor/status');
        if (resp.ok && !ignore) {
          const data = await resp.json();
          setStatus(data);
          setMessages((prev) =>
            prev.map((m, idx) => (idx === 0 ? { ...m, engine: data.active_engine } : m))
          );
        }
      } catch (e) {
        console.error('Failed to fetch advisor status:', e);
      }
    }
    loadStatus();
    inputRef.current?.focus({ preventScroll: true });
    return () => {
      ignore = true;
      abortControllerRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    if (messages.length > 1 || loading) {
      const el = feedContainerRef.current;
      if (el) {
        el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
      }
    }
  }, [messages, loading]);

  const handleSend = async (messageText, options = {}) => {
    const { isRetry = false } = options;
    const textToSend = (messageText || input).trim();
    if (!textToSend || loading) return;

    if (textToSend.length > MAX_INPUT_LENGTH) {
      setError(`Panjang pesan melebihi batas operasional (${MAX_INPUT_LENGTH} karakter).`);
      return;
    }

    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    const lastMsg = messages[messages.length - 1];
    const shouldAppendUser = !(isRetry && lastMsg?.role === 'user' && lastMsg?.content === textToSend);
    const newMessages = shouldAppendUser
      ? [...messages, { role: 'user', content: textToSend }]
      : messages;
    if (shouldAppendUser) {
      setMessages(newMessages);
      setInput('');
    }
    setLoading(true);
    setError(null);

    const timeoutId = setTimeout(() => {
      controller.abort();
    }, 15000);

    try {
      const historyPayload = newMessages.slice(-6).map((m) => ({
        role: m.role,
        content: m.content
      }));

      const response = await fetch('/api/advisor/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: textToSend,
          history: historyPayload,
          use_gemini: true
        }),
        signal: controller.signal
      });
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP status ${response.status}`);
      }

      const data = await response.json();
      setMessages([
        ...newMessages,
        {
          role: 'assistant',
          content: data.reply,
          references: data.references || [],
          suggested_actions: data.suggested_actions || [],
          engine: data.engine,
          sources_grounding: data.sources_grounding || [],
          prompt_guard_warning: data.prompt_guard_warning
        }
      ]);
    } catch (err) {
      if (err.name === 'AbortError') {
        setError('Permintaan ke asisten keamanan melebihi batas waktu (timeout 15 detik).');
      } else {
        setError('Gagal menghubungi backend asisten. Pastikan server aktif di port 8000.');
      }
    } finally {
      setLoading(false);
      setTimeout(() => inputRef.current?.focus({ preventScroll: true }), 100);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      {/* Header with Title and Experimental Badge */}
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 dark:bg-blue-950/30 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800/40 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Eksperimental • {status.active_engine}</span>
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-[#1d1d1f] dark:text-white">
          Asisten Keamanan Siber
        </h1>
        <p className="text-xs text-[#86868b] dark:text-[#9ca3af] max-w-lg mx-auto">
          Konsultasi interaktif strategi pertahanan siber, panduan modul AegisAI, dan tata kelola NIST/OWASP.
        </p>
        <p className="text-[11px] text-[#86868b] dark:text-gray-400 italic">
          *Catatan: Jawaban AI bisa keliru. Jangan masukkan informasi kredensial atau rahasia sensitif.
        </p>
      </div>

      {/* Chat Container */}
      <div className="apple-card p-4 sm:p-6 space-y-4 flex flex-col h-[560px]">
        {/* Messages Feed */}
        <div ref={feedContainerRef} className="flex-1 overflow-y-auto space-y-3 pr-1 scroll-smooth">
          {messages.map((m, idx) => {
            const isUser = m.role === 'user';
            return (
              <div key={idx} className={`flex gap-2.5 ${isUser ? 'justify-end' : 'justify-start'}`}>
                {!isUser && (
                  <div className="w-7 h-7 rounded-lg bg-[#7000ff] dark:bg-[#0A84FF] text-white flex items-center justify-center shrink-0 mt-0.5 shadow-2xs">
                    <Sparkles className="w-4 h-4" />
                  </div>
                )}

                <div
                  className={`max-w-[85%] rounded-2xl p-3.5 text-xs leading-relaxed space-y-2 ${isUser
                    ? 'bg-[#7000ff] dark:bg-[#0A84FF] text-white rounded-tr-sm'
                    : 'bg-[#f5f5f7] dark:bg-[#212634] text-[#1d1d1f] dark:text-gray-200 rounded-tl-sm border border-black/[0.04] dark:border-white/5'
                    }`}
                >
                  {/* Warning if prompt guard flagged */}
                  {m.prompt_guard_warning && (
                    <div className="p-2 rounded-lg bg-amber-500/15 border border-amber-500/30 text-amber-900 dark:text-amber-200 text-[11px]">
                      {m.prompt_guard_warning}
                    </div>
                  )}

                  {/* Message Content */}
                  {isUser ? (
                    <div className="whitespace-pre-wrap">{m.content}</div>
                  ) : (
                    <MarkdownMessage content={m.content} />
                  )}

                  {/* Grounding Source Chips under assistant response */}
                  {!isUser && m.sources_grounding && m.sources_grounding.length > 0 && (
                    <div className="pt-2 border-t border-black/[0.05] dark:border-white/5 flex flex-wrap items-center gap-1 text-[10px]">
                      <span className="text-[#86868b] font-semibold">Sumber Acuan:</span>
                      {m.sources_grounding.map((src, sIdx) => (
                        <span
                          key={sIdx}
                          className="px-2 py-0.5 rounded-md bg-white dark:bg-[#181d28] border border-black/[0.06] dark:border-white/10 text-[#7000ff] dark:text-[#0A84FF] font-mono"
                        >
                          {src}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Engine Tag */}
                  {!isUser && m.engine && (
                    <div className="text-[10px] text-[#86868b] font-mono opacity-80 pt-0.5">
                      Engine: {m.engine}
                    </div>
                  )}
                </div>

                {isUser && (
                  <div className="w-7 h-7 rounded-lg bg-black/10 dark:bg-white/10 text-[#1d1d1f] dark:text-white flex items-center justify-center shrink-0 mt-0.5">
                    <User className="w-4 h-4" />
                  </div>
                )}
              </div>
            );
          })}

          {/* Loading Skeleton Indicator */}
          {loading && (
            <div className="flex gap-2.5 justify-start">
              <div className="w-7 h-7 rounded-lg bg-[#7000ff] dark:bg-[#0A84FF] text-white flex items-center justify-center shrink-0 shadow-2xs">
                <Sparkles className="w-4 h-4" />
              </div>
              <div className="p-3.5 rounded-2xl bg-[#f5f5f7] dark:bg-[#212634] border border-black/[0.04] dark:border-white/5 text-xs text-[#86868b] flex items-center gap-2">
                <span className="w-3.5 h-3.5 border-2 border-[#7000ff] dark:border-[#0A84FF] border-t-transparent rounded-full animate-spin" />
                <span>Asisten sedang merumuskan rekomendasi pertahanan...</span>
              </div>
            </div>
          )}

          {/* Error Banner */}
          {error && (
            <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-900/40 text-xs text-rose-800 dark:text-rose-200 flex items-center justify-between gap-2">
              <div className="flex items-center gap-1.5">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-600 dark:text-rose-400" />
                <span>{error}</span>
              </div>
              <button
                type="button"
                onClick={() => handleSend(messages[messages.length - 1]?.content || '', { isRetry: true })}
                className="px-2.5 py-1 rounded bg-rose-600 text-white font-semibold hover:bg-rose-700 transition-colors shrink-0 text-[11px] cursor-pointer"
              >
                Coba lagi
              </button>
            </div>
          )}
        </div>

        {/* Optional Suggestion Chips below input box */}
        <div className="pt-2 border-t border-black/[0.04] dark:border-white/5 space-y-2">
          <div className="flex items-center gap-1.5 overflow-x-auto scrollbar-none text-[11px]">
            <span className="text-[#86868b] shrink-0 text-[10px] uppercase font-semibold">Saran:</span>
            {suggestions.map((s, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handleSend(s)}
                disabled={loading}
                className="px-2.5 py-1 rounded-full bg-black/[0.03] dark:bg-white/[0.04] hover:bg-[#7000ff]/10 dark:hover:bg-[#0A84FF]/15 hover:text-[#7000ff] dark:hover:text-[#0A84FF] text-[#515154] dark:text-gray-300 transition-colors whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
              >
                {s}
              </button>
            ))}
          </div>

          {/* Input Box with Character Counter & Enter to Send */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            className="flex items-center gap-2"
          >
            <div className="relative flex-1">
              <input
                ref={inputRef}
                type="text"
                value={input}
                maxLength={MAX_INPUT_LENGTH}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSend();
                  }
                }}
                placeholder="Tanyakan mitigasi ancaman, arsitektur guardrail, atau evaluasi AegisAI..."
                className="w-full px-4 py-2.5 rounded-xl bg-[#f5f5f7] dark:bg-[#212634] border border-transparent dark:border-white/10 focus:border-[#7000ff] dark:focus:border-[#0A84FF] focus:bg-white dark:focus:bg-[#181d28] text-xs text-[#1d1d1f] dark:text-white placeholder-[#86868b] focus:outline-none transition-all"
              />
              <span className="absolute right-3 top-2.5 text-[9px] font-mono text-[#86868b]">
                {input.length}/{MAX_INPUT_LENGTH}
              </span>
            </div>

            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="p-2.5 rounded-xl bg-[#7000ff] dark:bg-[#0A84FF] text-white hover:opacity-90 disabled:opacity-40 transition-opacity cursor-pointer shrink-0"
              title="Kirim Pesan (Enter)"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
