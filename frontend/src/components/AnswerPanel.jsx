import React from "react";
import SourcesList from "./SourcesList";

function hasInsufficientSourceSignal(answer) {
  return /not enough|insufficient|do not have enough|don't have enough/i.test(
    answer || "",
  );
}

export default function AnswerPanel({ result }) {
  if (!result) {
    return (
      <section className="empty-state">
        Ask a question to see a grounded answer and the source chunks PrepLens
        retrieved.
      </section>
    );
  }

  const answer = result.answer || "";
  const isInsufficient = hasInsufficientSourceSignal(answer);

  return (
    <section className="answer-panel">
      <div className="answer-header">
        <div>
          <h2>Answer</h2>
          <p>{result.question}</p>
        </div>
        <span className="query-id">Query #{result.query_id ?? "unsaved"}</span>
      </div>

      <div className={isInsufficient ? "answer-text answer-note" : "answer-text"}>
        {answer || "No answer was generated for this question."}
      </div>

      <SourcesList sources={result.sources || []} queryId={result.query_id} />
    </section>
  );
}
