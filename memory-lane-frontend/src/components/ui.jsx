export const SectionTitle = ({ icon, title, right }) => (
    <div className="flex items-center justify-between mb-3">
      <div className="flex items-center gap-2 text-slate-100">
        <span className="grid place-items-center h-8 w-8 rounded-lg bg-white/10">{icon}</span>
        <h2 className="text-lg font-semibold">{title}</h2>
      </div>
      {right}
    </div>
  );
  
  export const Card = ({ children, className = "" }) => (
    <div className={`glow ${className}`}>
      <div className="card">{children}</div>
    </div>
  );
  
  export const TimelineItem = ({ item }) => {
    const ts = new Date(item.created_at || item.createdAt || Date.now()).toLocaleString();
    const path = item.file_path || item.filePath || "";
    const isImage = /\.(png|jpe?g|gif|webp|bmp)$/i.test(path);
    return (
      <div className="rounded-xl border border-white/10 p-3 bg-white/5">
        <div className="text-[12px] text-slate-400 mb-1">{ts}</div>
        {item.type === "text" && <p className="leading-relaxed">{item.text}</p>}
        {item.type === "file" && (
          <div className="space-y-2">
            {isImage ? (
              <img
                src={`/${path}`}
                alt="attachment"
                className="rounded-lg ring-1 ring-white/10 object-cover w-full max-h-44"
                loading="lazy"
              />
            ) : null}
            <div className="path">{path}</div>
          </div>
        )}
      </div>
    );
  };
  
  export const ResultChip = ({ children, score }) => (
    <div className="rounded-xl border border-white/10 p-3 bg-white/5">
      <div className="text-sm">{children}</div>
      {typeof score === "number" && (
        <div className="mt-2 text-[11px] text-slate-400">score: {score.toFixed(3)}</div>
      )}
    </div>
  );
  