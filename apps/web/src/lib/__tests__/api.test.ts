import { describe, expect, it, vi } from "vitest";

import { listSources, queryChat } from "@/lib/api";

const originalFetch = global.fetch;

describe("api client", () => {
  it("returns source items", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ items: [{ id: "1", title: "Study", source_type: "md", source_uri: "uri", chunk_count: 3, created_at: "2026-01-01" }] })
    }) as unknown as typeof fetch;

    const items = await listSources("dev-token");
    expect(items).toHaveLength(1);
    expect(items[0]?.title).toBe("Study");
  });

  it("throws on chat failure", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      text: async () => "boom"
    }) as unknown as typeof fetch;

    await expect(queryChat("dev-token", "question", "auto")).rejects.toThrow("Failed to query chat");
  });
});

afterAll(() => {
  global.fetch = originalFetch;
});
