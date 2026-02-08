"use client";

import React, { useState } from "react";
import { Download, FileText, LoaderCircle, Sparkles } from "lucide-react";

import { generateBrief } from "@/lib/api";
import type { ResearchBrief } from "@/lib/types";

export function BriefStudio({ token }: { token: string }) {
  const [question, setQuestion] = useState(
    "Generate an executive brief on interferon signaling and treatment resistance in glioblastoma."
  );
  const [brief, setBrief] = useState<ResearchBrief | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const createBrief = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await generateBrief(token, question);
      setBrief(response);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Brief generation failed.");
    } finally {
      setLoading(false);
    }
  };

  const downloadMarkdown = () => {
    if (!brief) return;
    const blob = new Blob([brief.markdown], { type: "text/markdown;charset=utf-8" });
    const objectUrl = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = objectUrl;
    anchor.download = "biof-research-brief.md";
    anchor.click();
    URL.revokeObjectURL(objectUrl);
  };

  return (
    <section className="panel" style={{ padding: "1.1rem", display: "grid", gap: "0.8rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.8rem", flexWrap: "wrap" }}>
        <h2 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.15rem" }}>
          Research Brief Studio
        </h2>
        <div style={{ fontSize: "0.76rem", color: "var(--text-muted)", display: "inline-flex", gap: "0.35rem", alignItems: "center" }}>
          <Sparkles size={14} /> Instant executive synthesis
        </div>
      </div>

      <textarea
        rows={3}
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        style={{
          width: "100%",
          borderRadius: 14,
          border: "1px solid rgba(31,47,31,0.14)",
          padding: "0.72rem",
          fontFamily: "var(--font-body)",
          resize: "vertical",
        }}
      />

      <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        <button
          type="button"
          disabled={loading || question.trim().length < 12}
          onClick={createBrief}
          style={{
            borderRadius: 12,
            border: "none",
            padding: "0.6rem 0.82rem",
            background: "linear-gradient(130deg, #135842, #1f845a)",
            color: "white",
            fontWeight: 600,
            display: "inline-flex",
            alignItems: "center",
            gap: "0.4rem",
            cursor: "pointer",
          }}
        >
          {loading ? <LoaderCircle size={16} className="animate-spin" /> : <FileText size={16} />}
          Generate brief
        </button>

        <button
          type="button"
          disabled={!brief}
          onClick={downloadMarkdown}
          style={{
            borderRadius: 12,
            border: "1px solid rgba(31,47,31,0.15)",
            padding: "0.6rem 0.82rem",
            background: "white",
            display: "inline-flex",
            alignItems: "center",
            gap: "0.4rem",
            cursor: "pointer",
          }}
        >
          <Download size={16} /> Export markdown
        </button>
      </div>

      {error ? <p style={{ margin: 0, color: "#b9452f" }}>{error}</p> : null}

      {brief ? (
        <div style={{ display: "grid", gap: "0.65rem" }}>
          <article
            style={{
              borderRadius: 14,
              border: "1px solid rgba(31,47,31,0.1)",
              padding: "0.85rem",
              background:
                "linear-gradient(160deg, rgba(31,132,90,0.12), rgba(241,139,71,0.1) 70%, rgba(255,255,255,0.75))",
            }}
          >
            <p style={{ margin: 0, fontWeight: 600, fontSize: "0.94rem" }}>Executive Summary</p>
            <p style={{ margin: "0.35rem 0 0", color: "var(--text-muted)", lineHeight: 1.55 }}>
              {brief.executive_summary}
            </p>
            <div style={{ marginTop: "0.55rem", display: "flex", gap: "0.6rem", flexWrap: "wrap", fontSize: "0.78rem" }}>
              <span>Confidence {(brief.confidence * 100).toFixed(0)}%</span>
              <span>Time saved ~{brief.estimated_minutes_saved} min</span>
              <span>{brief.evidence_rows.length} evidence rows</span>
            </div>
          </article>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.65rem" }}>
            <article style={{ borderRadius: 12, border: "1px solid rgba(31,47,31,0.11)", padding: "0.7rem", background: "rgba(255,255,255,0.65)" }}>
              <p style={{ margin: 0, fontWeight: 600, fontSize: "0.84rem" }}>Key Findings</p>
              <ul style={{ margin: "0.35rem 0 0", paddingLeft: "1rem", color: "var(--text-muted)", fontSize: "0.82rem", lineHeight: 1.45 }}>
                {brief.key_findings.slice(0, 4).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article style={{ borderRadius: 12, border: "1px solid rgba(31,47,31,0.11)", padding: "0.7rem", background: "rgba(255,255,255,0.65)" }}>
              <p style={{ margin: 0, fontWeight: 600, fontSize: "0.84rem" }}>Graph Signals</p>
              <ul style={{ margin: "0.35rem 0 0", paddingLeft: "1rem", color: "var(--text-muted)", fontSize: "0.82rem", lineHeight: 1.45 }}>
                {(brief.graph_insights.length ? brief.graph_insights : ["No graph signals for this query yet."]).slice(0, 4).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>
          </div>
        </div>
      ) : null}
    </section>
  );
}
