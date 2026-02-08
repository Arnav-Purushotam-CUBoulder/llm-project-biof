"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Gauge, LoaderCircle, RefreshCcw } from "lucide-react";

import { runBenchmark } from "@/lib/api";
import type { BenchmarkSummary } from "@/lib/types";

export function BenchmarkScoreboard({ token, refreshKey }: { token: string; refreshKey: number }) {
  const [summary, setSummary] = useState<BenchmarkSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadBenchmark = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const result = await runBenchmark(token, 0.5);
      setSummary(result);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Benchmark failed.");
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    void loadBenchmark();
  }, [refreshKey, loadBenchmark]);

  return (
    <section className="panel" style={{ padding: "1.1rem", display: "grid", gap: "0.8rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.7rem" }}>
        <h2 style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "1.15rem" }}>Benchmark Scoreboard</h2>
        <button
          type="button"
          disabled={loading}
          onClick={() => {
            void loadBenchmark();
          }}
          style={{
            borderRadius: 10,
            border: "1px solid rgba(31,47,31,0.16)",
            background: "white",
            padding: "0.45rem 0.65rem",
            display: "inline-flex",
            alignItems: "center",
            gap: "0.35rem",
            cursor: "pointer",
            fontSize: "0.8rem",
          }}
        >
          {loading ? <LoaderCircle size={14} className="animate-spin" /> : <RefreshCcw size={14} />} Refresh
        </button>
      </div>

      {summary ? (
        <>
          <article
            style={{
              borderRadius: 14,
              border: "1px solid rgba(31,47,31,0.12)",
              background:
                "linear-gradient(150deg, rgba(20,85,58,0.9), rgba(31,132,90,0.84), rgba(36,64,95,0.78))",
              color: "white",
              padding: "0.9rem",
              display: "grid",
              gap: "0.45rem",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <p style={{ margin: 0, fontSize: "0.8rem", letterSpacing: "0.08em", textTransform: "uppercase" }}>
                Benchmark Grade
              </p>
              <Gauge size={16} />
            </div>
            <p style={{ margin: 0, fontFamily: "var(--font-display)", fontSize: "2rem", lineHeight: 1 }}>
              {summary.benchmark_grade}
            </p>
            <p style={{ margin: 0, fontSize: "0.85rem", opacity: 0.92 }}>
              Recall {(summary.overall_recall * 100).toFixed(0)}% · Pass Rate {(summary.pass_rate * 100).toFixed(0)}%
            </p>
          </article>

          <MetricBar label="Overall recall" value={summary.overall_recall} />
          <MetricBar label="Faithfulness" value={summary.avg_faithfulness} />
          <MetricBar label="Citation density" value={summary.avg_citation_density} />

          <div style={{ display: "grid", gap: "0.4rem" }}>
            <p style={{ margin: 0, fontWeight: 600, fontSize: "0.84rem" }}>Case-level results</p>
            {summary.case_results.map((row) => (
              <article
                key={row.question}
                style={{
                  borderRadius: 10,
                  border: "1px solid rgba(31,47,31,0.1)",
                  padding: "0.58rem",
                  background: "rgba(255,255,255,0.66)",
                }}
              >
                <p style={{ margin: 0, fontSize: "0.8rem", fontWeight: 600 }}>{row.question}</p>
                <p style={{ margin: "0.28rem 0 0", fontSize: "0.76rem", color: "var(--text-muted)" }}>
                  Recall {(row.recall * 100).toFixed(0)}% · Retrieved: {row.retrieved_titles.join(", ") || "none"}
                </p>
              </article>
            ))}
          </div>

          <p style={{ margin: 0, fontSize: "0.76rem", color: "var(--text-muted)" }}>
            Average latency {summary.avg_latency_ms.toFixed(1)}ms
          </p>
        </>
      ) : null}

      {error ? <p style={{ margin: 0, color: "#b9452f" }}>{error}</p> : null}
    </section>
  );
}

function MetricBar({ label, value }: { label: string; value: number }) {
  const width = `${Math.max(3, Math.round(value * 100))}%`;
  return (
    <div style={{ display: "grid", gap: "0.24rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", color: "var(--text-muted)" }}>
        <span>{label}</span>
        <span>{(value * 100).toFixed(0)}%</span>
      </div>
      <div style={{ borderRadius: 999, height: 10, background: "rgba(31,47,31,0.12)", overflow: "hidden" }}>
        <div
          style={{
            width,
            height: "100%",
            background: "linear-gradient(90deg, #f18b47, #1f845a)",
            borderRadius: 999,
          }}
        />
      </div>
    </div>
  );
}
