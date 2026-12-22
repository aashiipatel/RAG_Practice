
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Send, Trash2, Copy, Check, ChevronDown, Loader2 } from "lucide-react";
import { api } from "../lib/api";

const SUGGESTIONS = [
  "Summarise the main points across my documents.",
  "What are the key numbers mentioned?",
  "Are there any open questions or risks raised?",
];

function Sources({ sources }) {
  const [open, setOpen] = useState(false);
  if (!sources?.length) return null;

  return (
    <div className="mt-2">
      <button
        onClick={() => setOpen(o => !o)}
        className="flex items-center gap-1 text-xs text-muted hover:text-ink"
      >
        <ChevronDown size={12} className={open ? "rotate-180" : ""} />
        {sources.length} source{sources.length > 1 ? "s" : ""}
      </button>

      {open && (
        <div className="mt-2 space-y-2">
          {sources.map((s, i) => (
            <div key={i} className="bg-surface2 rounded p-3 text-xs">
              <p className="text-accent mb-1">
                {s.document}
                {s.page != null ? ` · page ${s.page}` : ""}
              </p>
              <p className="text-muted leading-relaxed">{s.excerpt}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false);

  return (
    <button
      onClick={async () => {
        await navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 1500);
      }}
      aria-label="Copy answer"
      className="text-muted hover:text-ink"
    >
      {copied ? <Check size={13} /> : <Copy size={13} />}
    </button>
  );
}

export default function Chat() {
  const [turns, setTurns] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    api.getHistory()
      .then(r => setTurns(r.turns || []))
      .catch(e => setError(e.message));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns, sending]);

  async function send(question) {
    const q = (question ?? input).trim();
    if (!q || sending) return;

    setInput("");
    setSending(true);
    setError(null);

    try {
      const res = await api.sendMessage(q);
      setTurns(t => [
        ...t,
        {
          id: res.turn_id,
          question: q,
          answer: res.answer,
          sources: res.sources
        }
      ]);
    } catch (e) {
      setError(e.message);
    } finally {
      setSending(false);
    }
  }

  async function clear() {
    try {
      await api.clearHistory();
      setTurns([]);
      setError(null);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="flex flex-col w-full h-full min-w-0 overflow-hidden">

      <header className="flex items-center justify-between px-6 py-4 border-b border-border shrink-0">
        <h1 className="font-voice text-xl">Knowledge assistant</h1>

        <button
          onClick={clear}
          className="flex items-center gap-2 text-xs text-muted hover:text-danger"
        >
          <Trash2 size={14} />
          Clear history
        </button>
      </header>

      <div className="flex-1 min-h-0 overflow-y-auto px-4 sm:px-8 lg:px-12 py-6">
        <div className="w-full max-w-5xl mx-auto space-y-6">

          {turns.length === 0 && (
            <div className="space-y-3 pt-10">
              <p className="text-sm text-muted mb-4">
                What would you like to know about your documents?
              </p>

              {SUGGESTIONS.map(s => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  className="block w-full text-left text-sm bg-surface2 hover:bg-surface rounded-lg p-4 border border-border"
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          {turns.map(t => (
            <div key={t.id} className="space-y-3">

              <div className="ml-auto max-w-[85%] sm:max-w-[70%] bg-surface2 rounded-xl px-4 py-3 text-sm w-fit">
                {t.question}
              </div>

              <div className="w-full sm:max-w-[90%] bg-surface border border-border rounded-xl px-5 py-4 text-sm leading-relaxed">
                <div className="prose-sm max-w-none [&_pre]:bg-surface2 [&_pre]:p-3 [&_pre]:rounded [&_pre]:overflow-x-auto [&_code]:text-xs">
                  <ReactMarkdown>{t.answer}</ReactMarkdown>
                </div>

                <div className="flex items-center justify-between mt-3">
                  <Sources sources={t.sources} />
                  <CopyButton text={t.answer} />
                </div>
              </div>
            </div>
          ))}

          {sending && (
            <div className="flex items-center gap-2 text-sm text-muted">
              <Loader2 size={15} className="animate-spin" />
              Thinking…
            </div>
          )}

          {error && (
            <p className="text-sm text-danger">{error}</p>
          )}

          <div ref={bottomRef} />
        </div>
      </div>

      <footer className="shrink-0 border-t border-border px-4 sm:px-8 py-4">
        <div className="max-w-5xl mx-auto flex items-center gap-3 bg-surface2 rounded-xl px-4 py-3">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === "Enter" && send()}
            placeholder="Ask anything about your documents..."
            className="flex-1 min-w-0 bg-transparent text-sm outline-none placeholder:text-muted"
          />

          <button
            onClick={() => send()}
            disabled={sending || !input.trim()}
            aria-label="Send"
            className="text-accent disabled:text-muted"
          >
            <Send size={19} />
          </button>
        </div>
      </footer>

    </div>
  );
}
