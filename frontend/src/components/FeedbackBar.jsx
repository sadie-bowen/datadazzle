import { useState } from "react";
import { submitFeedback } from "../api/client";

export default function FeedbackBar({ sessionId, questionIndex, compareMode, results }) {
  const [submitted, setSubmitted] = useState(false);

  const handleFeedback = async (preferredModel, thumbs) => {
    await submitFeedback(sessionId, questionIndex, preferredModel, thumbs);
    setSubmitted(true);
  };

  if (submitted) {
    return <div className="feedback-bar submitted">Thanks for your feedback!</div>;
  }

  if (compareMode && results.length === 2) {
    return (
      <div className="feedback-bar">
        <span>Which result do you prefer?</span>
        <button onClick={() => handleFeedback(results[0].model_name, null)}>
          {results[0].model_name}
        </button>
        <button onClick={() => handleFeedback(results[1].model_name, null)}>
          {results[1].model_name}
        </button>
        <button className="neutral" onClick={() => handleFeedback(null, null)}>
          Neither
        </button>
      </div>
    );
  }

  return (
    <div className="feedback-bar">
      <span>Was this helpful?</span>
      <button onClick={() => handleFeedback(null, "up")}>Yes</button>
      <button onClick={() => handleFeedback(null, "down")}>No</button>
    </div>
  );
}
