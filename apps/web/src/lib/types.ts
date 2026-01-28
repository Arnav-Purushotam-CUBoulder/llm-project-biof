export type AgentRoute = "auto" | "retrieval" | "graph" | "analytics" | "blended";

export type Citation = {
  title: string;
  source_uri: string;
  snippet: string;
};

export type ChatResponse = {
  session_id: string;
  answer: string;
  route: AgentRoute;
  confidence: number;
  citations: Citation[];
  latency_ms: number;
};

export type SourceItem = {
  id: string;
  title: string;
  source_type: string;
  source_uri: string;
  chunk_count: number;
  created_at: string;
};

export type SessionItem = {
  id: string;
  title: string;
  query_count: number;
};

export type GraphHit = {
  document_id: string;
  title: string;
  relation: string;
  target: string;
  score: number;
};
