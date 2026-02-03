"use client";

import { useCallback, useEffect, useState } from "react";

import { listSessions, queryGraph } from "@/lib/api";
import type { GraphHit, SessionItem } from "@/lib/types";

export function InsightsPanel({ token, refreshKey }: { token: string; refreshKey: number }) {
  const [graphQuery, setGraphQuery] = useState("glioblastoma");
  const [graphHits, setGraphHits] = useState<GraphHit[]>([]);
  const [sessions, setSessions] = useState<SessionItem[]>([]);
  const [error, setError] = useState("");

  const refreshSessions = useCallback(async () => {
    try {
      const items = await listSessions(token);
      setSessions(items);
    } catch {
      setError("Could not load sessions.");
    }
  }, [token]);

  useEffect(() => {
    void refreshSessions();
  }, [refreshKey, refreshSessions]);

  const runGraph = async () => {
    setError("");
    try {
      const rows = await queryGraph(token, graphQuery);
      setGraphHits(rows);
    } catch {
      setError("Graph query failed.");
    }
  };

  return (
    <section className="panel" style={{ padding: "1.1rem", display: "grid", gap: "0.9rem" }}>
      <h2 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.15rem" }}>
        Graph + Session Insights
      </h2>

      <div style={{ display: "grid", gap: "0.45rem" }}>
        <label style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>Graph entity query</label>
        <div style={{ display: "flex", gap: "0.45rem" }}>
          <input
            value={graphQuery}
            onChange={(event) => setGraphQuery(event.target.value)}
            style={{
              flex: 1,
              borderRadius: 10,
              border: "1px solid rgba(31,47,31,0.14)",
              padding: "0.55rem",
            }}
          />
          <button
            type="button"
            onClick={runGraph}
            style={{
              borderRadius: 10,
              border: "none",
              padding: "0.55rem 0.75rem",
              background: "var(--warm)",
              color: "#212121",
              fontWeight: 600,
              cursor: "pointer",
            }}
          >
            Query
          </button>
        </div>
      </div>

      <div style={{ display: "grid", gap: "0.45rem", maxHeight: 180, overflowY: "auto" }}>
        {graphHits.map((hit) => (
          <article
            key={`${hit.document_id}-${hit.target}`}
            style={{
              border: "1px solid rgba(31,47,31,0.1)",
              borderRadius: 10,
              padding: "0.55rem",
              background: "rgba(255,255,255,0.64)",
            }}
          >
            <p style={{ margin: 0, fontSize: "0.86rem", fontWeight: 600 }}>{hit.target}</p>
            <p style={{ margin: "0.2rem 0 0", fontSize: "0.76rem", color: "var(--text-muted)" }}>
              {hit.relation} • {hit.title}
            </p>
          </article>
        ))}
      </div>

      <div
        style={{
          borderTop: "1px dashed rgba(31,47,31,0.14)",
          paddingTop: "0.75rem",
          display: "grid",
          gap: "0.4rem",
        }}
      >
        <p style={{ margin: 0, fontWeight: 600 }}>Recent Sessions</p>
        {sessions.slice(0, 5).map((session) => (
          <div
            key={session.id}
            style={{
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.8rem",
              color: "var(--text-muted)",
            }}
          >
            <span>{session.title}</span>
            <span>{session.query_count} queries</span>
          </div>
        ))}
      </div>

      {error ? <p style={{ margin: 0, color: "#b9452f" }}>{error}</p> : null}
    </section>
  );
}
