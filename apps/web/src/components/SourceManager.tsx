"use client";

import { RefreshCcw, Upload } from "lucide-react";
import { useMemo, useState } from "react";

import { ingestFileSource, listSources } from "@/lib/api";
import type { SourceItem } from "@/lib/types";

export function SourceManager({ token }: { token: string }) {
  const [path, setPath] = useState("data/mock/mock_study.md");
  const [title, setTitle] = useState("Mock Biomedical Study");
  const [items, setItems] = useState<SourceItem[]>([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const totalChunks = useMemo(() => items.reduce((sum, item) => sum + item.chunk_count, 0), [items]);

  const refresh = async () => {
    setLoading(true);
    setMessage("");
    try {
      const rows = await listSources(token);
      setItems(rows);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to load sources");
    } finally {
      setLoading(false);
    }
  };

  const ingest = async () => {
    setLoading(true);
    setMessage("");
    try {
      await ingestFileSource(token, path, title, { uploaded_from: "frontend" });
      setMessage("Source indexed successfully.");
      await refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Ingestion failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel rise-in rise-delay-2" style={{ padding: "1.1rem", display: "grid", gap: "0.75rem" }}>
      <h2 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.15rem" }}>Source Manager</h2>
      <p style={{ margin: 0, color: "var(--text-muted)", fontSize: "0.88rem" }}>
        Ingest local file paths from your backend host and manage indexed sources.
      </p>

      <label style={{ display: "grid", gap: "0.25rem", fontSize: "0.8rem" }}>
        File path
        <input
          value={path}
          onChange={(event) => setPath(event.target.value)}
          style={{ borderRadius: 12, border: "1px solid rgba(31,47,31,0.14)", padding: "0.55rem" }}
        />
      </label>

      <label style={{ display: "grid", gap: "0.25rem", fontSize: "0.8rem" }}>
        Title
        <input
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          style={{ borderRadius: 12, border: "1px solid rgba(31,47,31,0.14)", padding: "0.55rem" }}
        />
      </label>

      <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        <button
          type="button"
          disabled={loading}
          onClick={ingest}
          style={{
            borderRadius: 12,
            border: "none",
            padding: "0.58rem 0.8rem",
            background: "var(--accent)",
            color: "white",
            display: "inline-flex",
            alignItems: "center",
            gap: "0.35rem",
            cursor: "pointer"
          }}
        >
          <Upload size={15} /> Ingest file
        </button>

        <button
          type="button"
          disabled={loading}
          onClick={refresh}
          style={{
            borderRadius: 12,
            border: "1px solid rgba(31,47,31,0.15)",
            padding: "0.58rem 0.8rem",
            background: "white",
            display: "inline-flex",
            alignItems: "center",
            gap: "0.35rem",
            cursor: "pointer"
          }}
        >
          <RefreshCcw size={15} /> Refresh
        </button>
      </div>

      {message ? <p style={{ margin: 0, fontSize: "0.82rem", color: "var(--text-muted)" }}>{message}</p> : null}

      <div style={{ borderRadius: 14, border: "1px solid rgba(31,47,31,0.1)", padding: "0.8rem", background: "rgba(255,255,255,0.62)" }}>
        <p style={{ margin: "0 0 0.5rem", fontWeight: 600 }}>Indexed Snapshot</p>
        <p style={{ margin: 0, fontSize: "0.82rem", color: "var(--text-muted)" }}>
          {items.length} source(s), {totalChunks} chunks
        </p>

        <div style={{ marginTop: "0.55rem", display: "grid", gap: "0.45rem", maxHeight: 220, overflowY: "auto" }}>
          {items.map((item) => (
            <article key={item.id} style={{ borderRadius: 10, background: "white", border: "1px solid rgba(31,47,31,0.08)", padding: "0.55rem" }}>
              <p style={{ margin: 0, fontWeight: 600, fontSize: "0.85rem" }}>{item.title}</p>
              <p style={{ margin: "0.24rem 0 0", fontSize: "0.75rem", color: "var(--text-muted)" }}>
                {item.source_type.toUpperCase()} • {item.chunk_count} chunks
              </p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
