"use client";

import { useCallback, useEffect, useState } from "react";

import { AppHeader } from "@/components/AppHeader";
import { BenchmarkScoreboard } from "@/components/BenchmarkScoreboard";
import { BriefStudio } from "@/components/BriefStudio";
import { InsightsPanel } from "@/components/InsightsPanel";
import { QueryWorkbench } from "@/components/QueryWorkbench";
import { SourceManager } from "@/components/SourceManager";
import { TokenGate } from "@/components/TokenGate";
import { healthCheck } from "@/lib/api";

export default function HomePage() {
  const [token, setToken] = useState("dev-token");
  const [online, setOnline] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  const checkApi = useCallback(async () => {
    const up = await healthCheck().catch(() => false);
    setOnline(up);
  }, []);

  useEffect(() => {
    void checkApi();
  }, [checkApi]);

  return (
    <main className="page-shell" style={{ display: "grid", gap: "1rem" }}>
      <AppHeader online={online} />
      <TokenGate onToken={setToken} />

      <section
        className="layout-grid"
        style={{
          display: "grid",
          gap: "1rem",
          gridTemplateColumns: "minmax(0, 1.4fr) minmax(0, 1fr)",
          alignItems: "start",
        }}
      >
        <div style={{ display: "grid", gap: "1rem" }}>
          <QueryWorkbench
            token={token}
            onSessionCreated={() => setRefreshKey((value) => value + 1)}
          />
          <SourceManager token={token} />
          <BriefStudio token={token} />
        </div>

        <div style={{ display: "grid", gap: "1rem" }}>
          <InsightsPanel token={token} refreshKey={refreshKey} />
          <BenchmarkScoreboard token={token} refreshKey={refreshKey} />
        </div>
      </section>

      <footer style={{ fontSize: "0.8rem", color: "var(--text-muted)", padding: "0 0.2rem" }}>
        Local-first demo mode enabled. Configure `NEXT_PUBLIC_API_BASE_URL` to target deployed backend APIs.
      </footer>
    </main>
  );
}
