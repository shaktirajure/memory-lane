import { useEffect, useMemo, useState } from "react";
import { ping, saveText, uploadFile, getTimeline, searchMemories, generateSummary } from "./api";
import { Card, SectionTitle, TimelineItem, ResultChip } from "./components/ui";

export default function App() {
  const [apiHealth, setApiHealth] = useState("unknown");

  const [quickText, setQuickText] = useState("");
  const [file, setFile] = useState(null);

  const [timeline, setTimeline] = useState([]);
  const [loadingTimeline, setLoadingTimeline] = useState(false);

  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);

  const [summary, setSummary] = useState("");
  const [summarizing, setSummarizing] = useState(false);

  useEffect(() => { (async () => setApiHealth((await ping()) ? "healthy" : "down"))(); }, []);
  const loadTimeline = async () => {
    setLoadingTimeline(true);
    try { setTimeline(await getTimeline() || []); } finally { setLoadingTimeline(false); }
  };
  useEffect(() => { loadTimeline(); }, []);

  const onSave = async () => {
    if (quickText) await saveText(quickText);
    if (file) await uploadFile(file);
    setQuickText(""); setFile(null);
    await loadTimeline();
  };

  const onSearch = async () => {
    setSearching(true);
    try { setResults(await searchMemories(query) || []); } finally { setSearching(false); }
  };

  // last 24h summary
  const now = useMemo(() => new Date(), []);
  const startISO = useMemo(() => { const d = new Date(now); d.setDate(d.getDate() - 1); return d.toISOString(); }, [now]);
  const endISO = useMemo(() => now.toISOString(), [now]);
  const onGenerate = async () => {
    setSummarizing(true);
    try { setSummary(await generateSummary({ start: startISO, end: endISO, tone: "reflective" })); }
    finally { setSummarizing(false); }
  };

  return (
    <div className="min-h-dvh relative">
      {/* Header */}
      <header className="max-w-6xl mx-auto px-6 pt-10 pb-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <div className="h-11 w-11 grid place-items-center rounded-xl text-white shadow-lg bg-gradient-to-br from-indigo-500 to-fuchsia-500">🗂️</div>
          <div>
            <h1 className="text-2xl font-semibold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-300">
              Memory Lane — AI Time Capsule
            </h1>
            <p className="text-slate-400 text-sm">Capture moments, search them later, and replay summaries.</p>
          </div>
        </div>
        <span className={`badge ${apiHealth === "healthy" ? "badge-green" : "badge-red"}`}>
          API: {apiHealth === "healthy" ? "Healthy" : "Down"}
          <span className="text-[9px]">●</span>
        </span>
      </header>

      {/* Content */}
      <main className="max-w-6xl mx-auto px-6 pb-16 grid lg:grid-cols-2 gap-6">
        {/* Capture */}
        <Card>
          <div className="p-5">
            <SectionTitle icon="✍️" title="Capture"
              right={<button className="btn" onClick={onSave} disabled={!quickText && !file}>Save</button>} />
            <input
              className="input mb-3"
              placeholder="Quick memory (text)…"
              value={quickText}
              onChange={e => setQuickText(e.target.value)}
            />
            <div className="flex items-center gap-3">
              <label className="btn-ghost cursor-pointer">
                <input type="file" className="hidden" onChange={e => setFile(e.target.files?.[0] ?? null)} />
                Choose File
              </label>
              <span className="path">{file ? file.name : "No file chosen"}</span>
            </div>
          </div>
        </Card>

        {/* Timeline */}
        <Card>
          <div className="p-5">
            <SectionTitle icon="🕰️" title="Timeline"
              right={<button className="btn-ghost" onClick={loadTimeline} disabled={loadingTimeline}>
                {loadingTimeline ? "Reloading…" : "Reload"}
              </button>}
            />
            <div className="scroll space-y-3">
              {timeline.length === 0 && <p className="text-slate-400">No memories yet — add one above.</p>}
              {timeline.map((t, i) => <TimelineItem key={i} item={t} />)}
            </div>
          </div>
        </Card>

        {/* Search */}
        <Card>
          <div className="p-5">
            <SectionTitle icon="🔎" title="Search"
              right={<button className="btn" onClick={onSearch} disabled={searching}>{searching ? "Searching…" : "Go"}</button>}
            />
            <input
              className="input mb-4"
              placeholder="Search your memories…"
              value={query}
              onChange={e => setQuery(e.target.value)}
            />
            <div className="scroll space-y-3">
              {results?.length === 0 && <p className="text-slate-400">No results yet.</p>}
              {results?.map((r, i) => (
                <ResultChip key={i} score={r.score}>
                  {r.type === "text" ? r.text : <span className="path">{r.file_path || r.filePath}</span>}
                </ResultChip>
              ))}
            </div>
          </div>
        </Card>

        {/* Summary */}
        <Card className="lg:col-span-2">
          <div className="p-5">
            <SectionTitle icon="🎞️" title="Replay (Summary)"
              right={<button className="btn" onClick={onGenerate} disabled={summarizing}>
                {summarizing ? "Generating…" : "Generate Summary"}
              </button>}
            />
            {summary ? (
              <div className="rounded-xl border border-white/10 p-4 bg-white/5 leading-relaxed">{summary}</div>
            ) : (
              <p className="text-slate-400">Click “Generate Summary” to create a recap from the last 24 hours.</p>
            )}
          </div>
        </Card>
      </main>
    </div>
  );
}
