import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { BriefStudio } from "@/components/BriefStudio";

vi.mock("@/lib/api", () => ({
  generateBrief: vi.fn().mockResolvedValue({
    question: "q",
    executive_summary: "Mock executive summary",
    key_findings: ["Finding"],
    graph_insights: ["Graph signal"],
    evidence_rows: [],
    confidence: 0.91,
    estimated_minutes_saved: 36,
    markdown: "# Research Brief",
    generated_at: "2026-02-10T00:00:00Z",
  }),
}));

describe("BriefStudio", () => {
  it("renders generated summary", async () => {
    render(<BriefStudio token="dev-token" />);

    fireEvent.click(screen.getByRole("button", { name: /generate brief/i }));

    await waitFor(() => {
      expect(screen.getByText(/mock executive summary/i)).toBeInTheDocument();
      expect(screen.getByText(/time saved ~36 min/i)).toBeInTheDocument();
    });
  });
});
