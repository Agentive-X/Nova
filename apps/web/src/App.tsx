import { useState, type FormEvent } from "react";
import { createBrief } from "./api";
import { ClaimCheckPanel } from "./ClaimCheckPanel";
import type { BriefResponse, SourceInput } from "./types";

interface SourceDraft extends SourceInput {
  key: string;
}

function newSource(): SourceDraft {
  return { key: crypto.randomUUID(), title: "", url: "", excerpt: "" };
}

export default function App() {
  const [question, setQuestion] = useState("");
  const [sources, setSources] = useState<SourceDraft[]>([newSource()]);
  const [brief, setBrief] = useState<BriefResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  function updateSource(
    key: string,
    field: keyof SourceInput,
    value: string,
  ) {
    setSources((current) =>
      current.map((source) =>
        source.key === key ? { ...source, [field]: value } : source,
      ),
    );
  }

  function addSource() {
    setSources((current) =>
      current.length < 20 ? [...current, newSource()] : current,
    );
  }

  function removeSource(key: string) {
    setSources((current) =>
      current.length > 1 ? current.filter((source) => source.key !== key) : current,
    );
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setBrief(null);
    setIsLoading(true);
    try {
      const result = await createBrief(
        question,
        sources.map(({ title, url, excerpt }) => ({ title, url, excerpt })),
      );
      setBrief(result);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "The brief could not be created. Please try again.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="hero">
        <p className="eyebrow">AGENTIVEX · RESEARCH</p>
        <h1>Make evidence easier to review.</h1>
        <p className="hero-copy">
          Add a research question and source excerpts. Nova will order the
          citation-linked evidence without inventing a conclusion.
        </p>
      </header>

      <aside className="notice" role="note">
        Local MVP only: no web search, AI model, login, or storage is connected.
        Do not enter confidential or personal information. Source URLs are
        citations only and are not fetched or verified.
      </aside>

      <form className="research-form" onSubmit={handleSubmit}>
        <label className="field-label" htmlFor="question">
          Research question
        </label>
        <textarea
          id="question"
          name="question"
          required
          minLength={8}
          maxLength={500}
          rows={3}
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="What changed in the market this year?"
        />
        <div className="field-meta">
          <span>Use 8–500 characters.</span>
          <span>{question.length}/500</span>
        </div>

        <div className="section-heading">
          <div>
            <h2>Sources</h2>
            <p>Add public sources and the excerpts you want to compare.</p>
          </div>
          <button
            className="button button-secondary"
            type="button"
            onClick={addSource}
            disabled={sources.length >= 20}
          >
            Add source
          </button>
        </div>

        {sources.map((source, index) => (
          <fieldset className="source-card" key={source.key}>
            <legend>Source {index + 1}</legend>
            <label className="field-label" htmlFor={`title-${source.key}`}>
              Source title
            </label>
            <input
              id={`title-${source.key}`}
              required
              maxLength={200}
              value={source.title}
              onChange={(event) =>
                updateSource(source.key, "title", event.target.value)
              }
              placeholder="Report or article title"
            />
            <label className="field-label" htmlFor={`url-${source.key}`}>
              HTTPS source URL
            </label>
            <input
              id={`url-${source.key}`}
              type="url"
              required
              maxLength={2048}
              pattern="https://.+"
              value={source.url}
              onChange={(event) =>
                updateSource(source.key, "url", event.target.value)
              }
              placeholder="https://example.com/research"
            />
            <label className="field-label" htmlFor={`excerpt-${source.key}`}>
              Excerpt
            </label>
            <textarea
              id={`excerpt-${source.key}`}
              required
              minLength={1}
              maxLength={16000}
              rows={5}
              value={source.excerpt}
              onChange={(event) =>
                updateSource(source.key, "excerpt", event.target.value)
              }
              placeholder="Paste the source text you want Nova to consider."
            />
            <div className="source-footer">
              <span>{source.excerpt.length}/16000</span>
              {sources.length > 1 && (
                <button
                  className="text-button"
                  type="button"
                  onClick={() => removeSource(source.key)}
                  aria-label={`Remove source ${index + 1}`}
                >
                  Remove source
                </button>
              )}
            </div>
          </fieldset>
        ))}

        <button className="button button-primary submit-button" disabled={isLoading}>
          {isLoading ? "Preparing evidence…" : "Build evidence brief"}
        </button>
      </form>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      {brief && (
        <section className="results" aria-labelledby="results-title">
          <div className="results-heading">
            <div>
              <p className="eyebrow">EVIDENCE PREVIEW</p>
              <h2 id="results-title">{brief.question}</h2>
            </div>
            <time dateTime={brief.generated_at}>
              {new Date(brief.generated_at).toLocaleString()}
            </time>
          </div>
          <p className="method-note">
            All excerpts below are copied exactly from the text you supplied
            and ordered by distinct question-term overlap. This is a simple
            ordering aid, not a relevance or confidence score.
          </p>
          {brief.evidence.length === 0 ? (
            <p>No evidence excerpts were selected.</p>
          ) : (
            <ol className="evidence-list">
              {brief.evidence.map((item) => (
                <li className="evidence-card" key={`${item.source_id}-${item.excerpt}`}>
                  <blockquote>{item.excerpt}</blockquote>
                  <p>
                    <span className="citation-label">{item.source_id}</span>{" "}
                    <span className="overlap-label">
                      Matching query terms: {item.query_term_overlap}
                    </span>
                    {" · "}
                    <a href={item.source_url} target="_blank" rel="noopener noreferrer">
                      {item.source_title}
                    </a>
                  </p>
                </li>
              ))}
            </ol>
          )}
          <h3>Limitations</h3>
          <ul>
            {brief.limitations.map((limitation) => (
              <li key={limitation}>{limitation}</li>
            ))}
          </ul>
        </section>
      )}
      <ClaimCheckPanel sources={sources.map(({ title, url, excerpt }) => ({ title, url, excerpt }))} />
    </main>
  );
}
