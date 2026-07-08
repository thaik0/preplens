import React from "react";
import FeedbackButtons from "./FeedbackButtons";

function formatScore(score) {
  if (typeof score !== "number") {
    return null;
  }
  return score.toFixed(3);
}

function getScore(source) {
  return source.hybrid_score ?? source.score ?? source.semantic_score ?? null;
}

export default function SourcesList({ sources, queryId }) {
  if (!sources.length) {
    return <p className="muted">No sources were returned.</p>;
  }

  return (
    <section className="sources-section">
      <h3>Retrieved Sources</h3>
      <div className="source-list">
        {sources.map((source, index) => {
          const sourceNumber = source.rank ?? index + 1;
          const score = formatScore(getScore(source));
          return (
            <article
              className="source-card"
              key={`${source.chunk_id}-${sourceNumber}`}
            >
              <div className="source-card-header">
                <span className="source-number">#{sourceNumber}</span>
                <div className="source-title">
                  <strong>{source.document_name || "Unknown document"}</strong>
                  <span>
                    Chunk index {source.chunk_index ?? "n/a"}
                    {source.chunk_id ? ` · Chunk ID ${source.chunk_id}` : ""}
                  </span>
                </div>
              </div>

              <p className="source-preview">
                {source.preview || source.text || "No preview available."}
              </p>

              <div className="source-footer">
                {score && <span>Score {score}</span>}
                {source.was_cited && <span>Cited</span>}
                {source.feedback && <span>Feedback: {source.feedback}</span>}
              </div>

              <FeedbackButtons queryId={queryId} chunkId={source.chunk_id} />
            </article>
          );
        })}
      </div>
    </section>
  );
}
