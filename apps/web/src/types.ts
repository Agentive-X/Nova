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
