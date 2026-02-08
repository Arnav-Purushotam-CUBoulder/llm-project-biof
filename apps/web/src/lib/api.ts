import type {
  AgentRoute,
  BenchmarkSummary,
  ChatResponse,
  GraphHit,
  ResearchBrief,
  SessionItem,
  SourceItem,
} from "./types";

const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

function authHeaders(token: string): Record<string, string> {
  return {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  };
}

export async function healthCheck(): Promise<boolean> {
  const response = await fetch(`${baseUrl}/health`);
  return response.ok;
}

export async function listSources(token: string): Promise<SourceItem[]> {
  const response = await fetch(`${baseUrl}/sources`, {
    headers: authHeaders(token),
  });

  if (!response.ok) {
    throw new Error("Failed to list sources");
  }

  const payload = (await response.json()) as { items: SourceItem[] };
  return payload.items;
}

export async function ingestFileSource(
  token: string,
  path: string,
  title: string,
  metadata: Record<string, string>
): Promise<SourceItem> {
  const response = await fetch(`${baseUrl}/sources/ingest/file`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ path, title, metadata }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Failed to ingest file: ${text}`);
  }

  return (await response.json()) as SourceItem;
}

export async function queryGraph(token: string, query: string): Promise<GraphHit[]> {
  const response = await fetch(`${baseUrl}/graph/query`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ query, top_k: 8 }),
  });

  if (!response.ok) {
    throw new Error("Failed to query graph");
  }

  const payload = (await response.json()) as { hits: GraphHit[] };
  return payload.hits;
}

export async function listSessions(token: string): Promise<SessionItem[]> {
  const response = await fetch(`${baseUrl}/chat/sessions`, {
    headers: authHeaders(token),
  });

  if (!response.ok) {
    throw new Error("Failed to list sessions");
  }

  const payload = (await response.json()) as { items: SessionItem[] };
  return payload.items;
}

export async function queryChat(
  token: string,
  question: string,
  mode: AgentRoute
): Promise<ChatResponse> {
  const response = await fetch(`${baseUrl}/chat/query`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ question, mode }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Failed to query chat: ${text}`);
  }

  return (await response.json()) as ChatResponse;
}

export async function generateBrief(token: string, question: string): Promise<ResearchBrief> {
  const response = await fetch(`${baseUrl}/brief/generate`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ question, top_k: 6, include_graph: true }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Failed to generate brief: ${text}`);
  }

  return (await response.json()) as ResearchBrief;
}

export async function runBenchmark(
  token: string,
  passThreshold: number = 0.5
): Promise<BenchmarkSummary> {
  const response = await fetch(`${baseUrl}/evals/benchmark`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ pass_threshold: passThreshold, recent_query_window: 50 }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Failed to run benchmark: ${text}`);
  }

  return (await response.json()) as BenchmarkSummary;
}

export async function streamChat(
  token: string,
  question: string,
  mode: AgentRoute,
  onToken: (token: string) => void,
  onFinal: (payload: {
    answer: string;
    route: AgentRoute;
    confidence: number;
    latency_ms: number;
    citations: Array<{ title: string; source_uri: string; snippet: string }>;
    session_id: string;
  }) => void
): Promise<void> {
  const response = await fetch(`${baseUrl}/chat/stream`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ question, mode }),
  });

  if (!response.ok || !response.body) {
    throw new Error("Failed to stream chat response");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";

    for (const part of parts) {
      if (!part.startsWith("data: ")) continue;
      const json = part.slice(6);
      const payload = JSON.parse(json) as
        | { type: "token"; value: string }
        | {
            type: "final";
            answer: string;
            route: AgentRoute;
            confidence: number;
            latency_ms: number;
            citations: Array<{ title: string; source_uri: string; snippet: string }>;
            session_id: string;
          };

      if (payload.type === "token") {
        onToken(payload.value);
      } else {
        onFinal(payload);
      }
    }
  }
}
