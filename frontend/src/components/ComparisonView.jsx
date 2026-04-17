import ResultPanel from "./ResultPanel";
import FeedbackBar from "./FeedbackBar";

export default function ComparisonView({ sessionId, questionIndex, results, compareMode }) {
  if (results.length === 2) {
    return (
      <div className="comparison-view">
        <div className="comparison-grid">
          <ResultPanel result={results[0]} />
          <ResultPanel result={results[1]} />
        </div>
        <FeedbackBar
          sessionId={sessionId}
          questionIndex={questionIndex}
          compareMode={true}
          results={results}
        />
      </div>
    );
  }

  return (
    <div className="single-view">
      <ResultPanel result={results[0]} />
      <FeedbackBar
        sessionId={sessionId}
        questionIndex={questionIndex}
        compareMode={false}
        results={results}
      />
    </div>
  );
}
