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

export type BriefEvidenceRow = {
  claim: string;
  source_title: string;
  source_uri: string;
  snippet: string;
  score: number;
};

export type ResearchBrief = {
  question: string;
  executive_summary: string;
  key_findings: string[];
  graph_insights: string[];
  evidence_rows: BriefEvidenceRow[];
  confidence: number;
  estimated_minutes_saved: number;
  markdown: string;
  generated_at: string;
};

export type BenchmarkCaseResult = {
  question: string;
  expected_titles: string[];
  retrieved_titles: string[];
  recall: number;
};

export type BenchmarkSummary = {
  overall_recall: number;
  pass_rate: number;
  avg_faithfulness: number;
  avg_citation_density: number;
  avg_latency_ms: number;
  benchmark_grade: string;
  case_results: BenchmarkCaseResult[];
  generated_at: string;
};
