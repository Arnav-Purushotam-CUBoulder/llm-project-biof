import React from "react";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { BenchmarkScoreboard } from "@/components/BenchmarkScoreboard";

vi.mock("@/lib/api", () => ({
  runBenchmark: vi.fn().mockResolvedValue({
    overall_recall: 0.84,
    pass_rate: 1,
    avg_faithfulness: 0.77,
    avg_citation_density: 0.66,
    avg_latency_ms: 125.4,
    benchmark_grade: "A",
    case_results: [
      {
        question: "What does the evidence say about interferon signaling?",
        expected_titles: ["Mock Biomedical Study"],
        retrieved_titles: ["Mock Biomedical Study"],
        recall: 1,
      },
    ],
    generated_at: "2026-02-10T00:00:00Z",
  }),
}));

describe("BenchmarkScoreboard", () => {
  it("shows benchmark grade and recall", async () => {
    render(<BenchmarkScoreboard token="dev-token" refreshKey={0} />);

    await waitFor(() => {
      expect(screen.getByText("A")).toBeInTheDocument();
      expect(screen.getByText(/recall 84%/i)).toBeInTheDocument();
    });
  });
});
