import { describe, expect, it, vi } from "vitest";

import { generateBrief, listSources, queryChat, runBenchmark } from "@/lib/api";

const originalFetch = global.fetch;

describe("api client", () => {
  it("returns source items", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        items: [
          {
            id: "1",
            title: "Study",
            source_type: "md",
            source_uri: "uri",
            chunk_count: 3,
            created_at: "2026-01-01",
          },
        ],
      }),
    }) as unknown as typeof fetch;

    const items = await listSources("dev-token");
    expect(items).toHaveLength(1);
    expect(items[0]?.title).toBe("Study");
  });

  it("throws on chat failure", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      text: async () => "boom",
    }) as unknown as typeof fetch;

    await expect(queryChat("dev-token", "question", "auto")).rejects.toThrow(
      "Failed to query chat"
    );
  });

  it("parses generated brief payload", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        question: "q",
        executive_summary: "summary",
        key_findings: ["f1"],
        graph_insights: ["g1"],
        evidence_rows: [],
        confidence: 0.8,
        estimated_minutes_saved: 30,
        markdown: "# Brief",
        generated_at: "2026-02-10T00:00:00Z",
      }),
    }) as unknown as typeof fetch;

    const brief = await generateBrief("dev-token", "q");
    expect(brief.executive_summary).toBe("summary");
    expect(brief.estimated_minutes_saved).toBe(30);
  });

  it("parses benchmark payload", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        overall_recall: 0.82,
        pass_rate: 1,
        avg_faithfulness: 0.74,
        avg_citation_density: 0.61,
        avg_latency_ms: 132.4,
        benchmark_grade: "A",
        case_results: [],
        generated_at: "2026-02-10T00:00:00Z",
      }),
    }) as unknown as typeof fetch;

    const summary = await runBenchmark("dev-token", 0.5);
    expect(summary.benchmark_grade).toBe("A");
    expect(summary.overall_recall).toBe(0.82);
  });
});

afterAll(() => {
  global.fetch = originalFetch;
});
