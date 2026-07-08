import React, { useState } from "react";

export default function AskPanel({ onAsk, isLoading }) {
  const [question, setQuestion] = useState("");

  function handleSubmit(event) {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || isLoading) {
      return;
    }
    onAsk(trimmed);
  }

  return (
    <form className="ask-panel" onSubmit={handleSubmit}>
      <div className="panel-heading">
        <label htmlFor="question">Ask your notes</label>
        <span>Hybrid retrieval, top 5 sources</span>
      </div>
      <textarea
        id="question"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        placeholder="How do I detect a cycle in a linked list?"
        rows={4}
        disabled={isLoading}
      />
      <div className="ask-actions">
        <button type="submit" disabled={isLoading || !question.trim()}>
          {isLoading ? "Asking..." : "Ask"}
        </button>
        {isLoading && <span>Searching sources and composing the answer.</span>}
      </div>
    </form>
  );
}
