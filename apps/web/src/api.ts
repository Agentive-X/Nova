import type { BriefResponse, ClaimCheckResponse, SourceInput } from "./types";

const API_BASE_URL = "http://127.0.0.1:8000";

function isBriefResponse(value: unknown): value is BriefResponse {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const candidate = value as Record<string, unknown>;
  return (
    typeof candidate.id === "string" &&
    typeof candidate.question === "string" &&
    typeof candidate.generated_at === "string" &&
    Array.isArray(candidate.evidence) &&
    Array.isArray(candidate.limitations) &&
    candidate.evidence.every(
      (item: unknown) =>
        typeof item === "object" &&
        item !== null &&
        typeof (item as Record<string, unknown>).source_id === "string" &&
        typeof (item as Record<string, unknown>).source_title === "string" &&
        typeof (item as Record<string, unknown>).source_url === "string" &&
        typeof (item as Record<string, unknown>).excerpt === "string" &&
        typeof (item as Record<string, unknown>).query_term_overlap ===
          "number",
    ) &&
    candidate.limitations.every((item: unknown) => typeof item === "string")
  );
}

function getErrorMessage(payload: unknown): string {
  if (
    typeof payload === "object" &&
    payload !== null &&
    "detail" in payload &&
    typeof payload.detail === "string"
  ) {
    return payload.detail;
  }
  return "The request was rejected. Check the question and source fields.";
}

export async function createBrief(
  question: string,
  sources: SourceInput[],
): Promise<BriefResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/briefs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, sources }),
  });

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("The API returned an invalid response.");
  }

  if (!response.ok) {
    throw new Error(getErrorMessage(payload));
  }
  if (!isBriefResponse(payload)) {
    throw new Error("The API response did not match the expected brief format.");
  }

  return payload;
}

export async function checkClaims(claims: string[], sources: SourceInput[]): Promise<ClaimCheckResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/claim-checks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ claims, sources }),
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(getErrorMessage(payload));
  }
  return payload as ClaimCheckResponse;
}
