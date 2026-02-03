import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { QueryWorkbench } from "@/components/QueryWorkbench";

vi.mock("@/lib/api", () => ({
  queryChat: vi.fn().mockResolvedValue({
    answer: "Mock answer",
    route: "auto",
    confidence: 0.8,
    latency_ms: 120,
    citations: [{ title: "Source", source_uri: "mock://source", snippet: "snippet" }]
  }),
  streamChat: vi.fn().mockImplementation(async (_token, _question, _mode, _onToken, onFinal) => {
    onFinal({
      answer: "Streamed answer",
      route: "auto",
      confidence: 0.75,
      latency_ms: 99,
      citations: [{ title: "S", source_uri: "mock://s", snippet: "n" }],
      session_id: "abc"
    });
  })
}));

describe("QueryWorkbench", () => {
  it("renders and runs query", async () => {
    const onSessionCreated = vi.fn();
    render(<QueryWorkbench token="dev-token" onSessionCreated={onSessionCreated} />);

    fireEvent.click(screen.getByRole("button", { name: /analyze question/i }));

    await waitFor(() => {
      expect(screen.getByText(/streamed answer/i)).toBeInTheDocument();
    });
    expect(onSessionCreated).toHaveBeenCalled();
  });
});
