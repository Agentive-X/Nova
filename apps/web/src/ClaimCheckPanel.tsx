import { useState } from "react";
import { checkClaims } from "./api";
import type { ClaimCheck, ClaimCheckResponse, SourceInput } from "./types";

const STATUS_LABEL: Record<ClaimCheck["status"], string> = {
  supported: "Supported by a source sentence",
  partial: "Partly supported",
  conflict: "Conflicts with a source",
  not_found: "No support found",
};

export function ClaimCheckPanel({ sources }: { sources: SourceInput[] }) {
  const [claimsText, setClaimsText] = useState("");
  const [result, setResult] = useState<ClaimCheckResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const claims = claimsText.split("\n").map((line) => line.trim()).filter(Boolean);

  const run = async () => {
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      setResult(await checkClaims(claims, sources));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The claims could not be checked.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section aria-labelledby="claims-title" className="claims-panel">
      <h2 id="claims-title">Check claims against these sources</h2>
      <p>One claim per line (up to 20). Nova quotes the closest source sentence and flags numbers that disagree.</p>
      <label htmlFor="claims">Claims</label>
      <textarea id="claims" rows={5} value={claimsText} onChange={(e) => setClaimsText(e.target.value)} disabled={loading} />
      <button type="button" onClick={() => void run()} disabled={loading || claims.length === 0}>
        {loading ? "Checking…" : "Check claims"}
      </button>
      {error && <p role="alert">{error}</p>}
      {result && (
        <div aria-live="polite">
          <ol>
            {result.checks.map((check, index) => (
              <li key={index} className={`claim-${check.status}`}>
                <p><strong>{STATUS_LABEL[check.status]}:</strong> {check.claim}</p>
                <p>{check.explanation}</p>
                {check.best_match && check.status !== "not_found" && (
                  <blockquote>
                    “{check.best_match.sentence}” —{" "}
                    <a href={check.best_match.source_url} target="_blank" rel="noreferrer">
                      [{check.best_match.source_id}] {check.best_match.source_title}
                    </a>
                  </blockquote>
                )}
              </li>
            ))}
          </ol>
          <ul>{result.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
        </div>
      )}
    </section>
  );
}
