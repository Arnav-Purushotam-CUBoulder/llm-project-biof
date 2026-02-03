"use client";

import { LoaderCircle, Send } from "lucide-react";
import React, { useState } from "react";

import { queryChat, streamChat } from "@/lib/api";
import type { AgentRoute, Citation } from "@/lib/types";

const modes: Array<{ label: string; value: AgentRoute }> = [
  { label: "Auto", value: "auto" },
  { label: "Retrieval", value: "retrieval" },
  { label: "Graph", value: "graph" },
  { label: "Analytics", value: "analytics" },
  { label: "Blended", value: "blended" }
];

type ResultState = {
  answer: string;
  route: AgentRoute;
  confidence: number;
  latencyMs: number;
  citations: Citation[];
};

export function QueryWorkbench({ token, onSessionCreated }: { token: string; onSessionCreated: () => void }) {
  const [question, setQuestion] = useState("Compare interferon pathway evidence in glioblastoma across uploaded sources.");
  const [mode, setMode] = useState<AgentRoute>("auto");
  const [loading, setLoading] = useState(false);
  const [streaming, setStreaming] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ResultState | null>(null);
  const [streamText, setStreamText] = useState("");

  const runQuery = async () => {
    setLoading(true);
    setError(null);
    setStreamText("");

    try {
      if (streaming) {
        await streamChat(
          token,
          question,
          mode,
          (tokenPart) => {
            setStreamText((prev) => `${prev}${prev ? " " : ""}${tokenPart}`);
          },
          (finalPayload) => {
            setResult({
              answer: finalPayload.answer,
              route: finalPayload.route,
              confidence: finalPayload.confidence,
              latencyMs: finalPayload.latency_ms,
              citations: finalPayload.citations
            });
            setStreamText(finalPayload.answer);
            onSessionCreated();
          }
        );
      } else {
        const response = await queryChat(token, question, mode);
        setResult({
          answer: response.answer,
          route: response.route,
          confidence: response.confidence,
          latencyMs: response.latency_ms,
          citations: response.citations
        });
        setStreamText(response.answer);
        onSessionCreated();
      }
    } catch (queryError) {
      setError(queryError instanceof Error ? queryError.message : "Request failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel rise-in rise-delay-1" style={{ padding: "1.1rem", display: "grid", gap: "0.9rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "1rem", flexWrap: "wrap" }}>
        <h2 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.2rem" }}>Query Workbench</h2>
        <label style={{ display: "inline-flex", alignItems: "center", gap: "0.45rem", fontSize: "0.85rem", color: "var(--text-muted)" }}>
          <input type="checkbox" checked={streaming} onChange={(event) => setStreaming(event.target.checked)} />
          Stream response
        </label>
      </div>

      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        rows={4}
        style={{
          width: "100%",
          resize: "vertical",
          borderRadius: 14,
          border: "1px solid rgba(31, 47, 31, 0.14)",
          padding: "0.8rem",
          fontSize: "0.98rem",
          fontFamily: "var(--font-body)"
        }}
      />

      <div style={{ display: "flex", gap: "0.6rem", flexWrap: "wrap" }}>
        {modes.map((item) => (
          <button
            key={item.value}
            type="button"
            onClick={() => setMode(item.value)}
            style={{
              borderRadius: 999,
              border: mode === item.value ? "1px solid transparent" : "1px solid rgba(31, 47, 31, 0.12)",
              background: mode === item.value ? "var(--accent-strong)" : "white",
              color: mode === item.value ? "white" : "var(--text-primary)",
              fontSize: "0.82rem",
              padding: "0.4rem 0.8rem",
              cursor: "pointer"
            }}
          >
            {item.label}
          </button>
        ))}
      </div>

      <button
        type="button"
        disabled={loading || question.trim().length < 10}
        onClick={runQuery}
        style={{
          borderRadius: 14,
          border: "none",
          background: "linear-gradient(120deg, var(--accent), var(--accent-strong))",
          color: "white",
          fontWeight: 600,
          padding: "0.8rem 1rem",
          display: "inline-flex",
          alignItems: "center",
          justifyContent: "center",
          gap: "0.4rem",
          cursor: "pointer",
          opacity: loading ? 0.8 : 1
        }}
      >
        {loading ? <LoaderCircle size={16} className="animate-spin" /> : <Send size={16} />} Analyze question
      </button>

      {error ? <p style={{ margin: 0, color: "#b9452f" }}>{error}</p> : null}

      {(streamText || result) && (
        <article style={{ borderRadius: 14, border: "1px solid rgba(31, 47, 31, 0.1)", padding: "0.9rem", background: "rgba(255,255,255,0.7)" }}>
          <p style={{ marginTop: 0, marginBottom: "0.5rem", fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.1em", color: "var(--text-muted)" }}>
            Assistant Answer
          </p>
          <p style={{ marginTop: 0, marginBottom: "0.8rem", lineHeight: 1.62 }}>{result?.answer || streamText}</p>
          {result ? (
            <div style={{ display: "flex", gap: "0.8rem", flexWrap: "wrap", fontSize: "0.82rem", color: "var(--text-muted)" }}>
              <span>Route: {result.route}</span>
              <span>Confidence: {(result.confidence * 100).toFixed(0)}%</span>
              <span>Latency: {result.latencyMs}ms</span>
            </div>
          ) : null}
        </article>
      )}

      {result?.citations?.length ? (
        <div style={{ display: "grid", gap: "0.55rem" }}>
          <p style={{ margin: 0, fontWeight: 600 }}>Citations</p>
          {result.citations.slice(0, 4).map((citation) => (
            <article
              key={`${citation.title}-${citation.source_uri}`}
              style={{ border: "1px solid rgba(31,47,31,0.12)", borderRadius: 12, padding: "0.7rem", background: "rgba(255,255,255,0.64)" }}
            >
              <p style={{ margin: 0, fontWeight: 600, fontSize: "0.88rem" }}>{citation.title}</p>
              <p style={{ margin: "0.35rem 0 0", color: "var(--text-muted)", fontSize: "0.84rem", lineHeight: 1.45 }}>{citation.snippet}</p>
              <code style={{ display: "inline-block", marginTop: "0.35rem", fontSize: "0.72rem", color: "var(--accent-strong)" }}>
                {citation.source_uri}
              </code>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}
