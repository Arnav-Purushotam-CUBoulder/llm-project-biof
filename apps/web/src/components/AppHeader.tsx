"use client";

import { Activity, Database, Sparkles } from "lucide-react";

export function AppHeader({ online }: { online: boolean }) {
  return (
    <header
      className="panel rise-in"
      style={{
        padding: "1.6rem",
        display: "grid",
        gap: "1rem"
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "1rem" }}>
        <div>
          <p style={{ margin: 0, fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.16em", color: "var(--accent)" }}>
            BioF Research OS
          </p>
          <h1
            style={{
              margin: "0.4rem 0 0",
              fontFamily: "var(--font-display)",
              fontSize: "clamp(1.3rem, 3.4vw, 2.6rem)",
              lineHeight: 1.1
            }}
          >
            Multi-source biomedical AI analyst
          </h1>
        </div>
        <div
          style={{
            alignSelf: "flex-start",
            padding: "0.4rem 0.8rem",
            borderRadius: 999,
            border: `1px solid ${online ? "rgba(31, 132, 90, 0.32)" : "rgba(200, 65, 52, 0.3)"}`,
            background: online ? "rgba(31, 132, 90, 0.14)" : "rgba(200, 65, 52, 0.12)",
            fontSize: "0.78rem"
          }}
        >
          {online ? "API Online" : "API Unreachable"}
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "0.8rem"
        }}
      >
        <StatChip icon={<Sparkles size={16} />} label="Routed Modes" value="Auto / Retrieval / Graph / Blended" />
        <StatChip icon={<Database size={16} />} label="Data Fabric" value="Postgres + Qdrant + Neo4j" />
        <StatChip icon={<Activity size={16} />} label="Latency Goal" value="< 2.5s median answer" />
      </div>
    </header>
  );
}

function StatChip({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <article
      style={{
        border: "1px solid rgba(31, 47, 31, 0.08)",
        borderRadius: 16,
        padding: "0.75rem 0.8rem",
        background: "rgba(255, 255, 255, 0.5)"
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: "0.45rem", color: "var(--accent-strong)" }}>{icon}<span style={{ fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>{label}</span></div>
      <p style={{ margin: "0.4rem 0 0", fontWeight: 600, fontSize: "0.89rem" }}>{value}</p>
    </article>
  );
}
