import React, { useState } from "react";
import { submitFeedback } from "../api";

const FEEDBACK_OPTIONS = [
  { label: "Helpful", value: "helpful" },
  { label: "Not helpful", value: "not_helpful" },
  { label: "Wrong source", value: "wrong_source" },
];

export default function FeedbackButtons({ queryId, chunkId }) {
  const [status, setStatus] = useState("");
  const [statusType, setStatusType] = useState("");
  const [savedType, setSavedType] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleFeedback(feedbackType) {
    if (!queryId || !chunkId || isSubmitting || savedType === feedbackType) {
      return;
    }

    setIsSubmitting(true);
    setStatus("");
    setStatusType("");
    try {
      await submitFeedback(queryId, chunkId, feedbackType, "");
      setSavedType(feedbackType);
      setStatus("Feedback saved");
      setStatusType("success");
    } catch (err) {
      setStatus(err.message || "Could not save feedback");
      setStatusType("error");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="feedback-row">
      {FEEDBACK_OPTIONS.map((option) => (
        <button
          key={option.value}
          type="button"
          onClick={() => handleFeedback(option.value)}
          disabled={!queryId || isSubmitting || savedType === option.value}
        >
          {option.label}
        </button>
      ))}
      {status && <span className={`feedback-status ${statusType}`}>{status}</span>}
    </div>
  );
}
