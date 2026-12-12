export interface SourceInput {
  title: string;
  url: string;
  excerpt: string;
}

export interface EvidenceItem {
  source_id: string;
  source_title: string;
  source_url: string;
  excerpt: string;
  query_term_overlap: number;
}

export interface BriefResponse {
  id: string;
  question: string;
  generated_at: string;
  evidence: EvidenceItem[];
  limitations: string[];
}

export interface ClaimCheck {
  claim: string;
  status: "supported" | "partial" | "conflict" | "not_found";
  explanation: string;
  best_match: {
    source_id: string;
    source_title: string;
    source_url: string;
    sentence: string;
    term_coverage: number;
  } | null;
}

export interface ClaimCheckResponse {
  id: string;
  generated_at: string;
  checks: ClaimCheck[];
  limitations: string[];
}
