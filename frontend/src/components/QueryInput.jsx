import { useState, useRef, useCallback } from "react";

export default function QueryInput({ onSubmit, loading, schema }) {
  const [question, setQuestion] = useState("");
  const formRef = useRef();

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!question.trim() || loading) return;
    onSubmit(question.trim());
    setQuestion("");
  };

  const handleMouseMove = useCallback((e) => {
    const rect = formRef.current.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    formRef.current.style.setProperty("--mouse-x", `${x}px`);
    formRef.current.style.setProperty("--mouse-y", `${y}px`);
  }, []);

  return (
    <div className="query-input-container">
      <div className="dataset-info">
        {schema.file_name} &middot; {schema.row_count} rows &middot; {schema.columns.length} columns
      </div>
      <form
        className="query-form"
        onSubmit={handleSubmit}
        ref={formRef}
        onMouseMove={handleMouseMove}
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your data..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? "Analyzing..." : "Ask"}
        </button>
      </form>
    </div>
  );
}
