import { useState } from "react";
import QueryInput from "../components/QueryInput";
import ComparisonView from "../components/ComparisonView";
import SessionHistory from "../components/SessionHistory";
import { runQuery } from "../api/client";

const MODEL_OPTIONS = [
  { provider: "anthropic", model_name: "claude-haiku-4-5-20251001", label: "Claude Haiku" },
  { provider: "google", model_name: "gemini-2.5-flash", label: "Gemini 2.5 Flash" },
  { provider: "anthropic", model_name: "claude-sonnet-4-20250514", label: "Claude Sonnet" },
  { provider: "google", model_name: "gemini-2.5-pro", label: "Gemini 2.5 Pro" },
];

export default function ExplorePage({ sessionId, schema, onReset, globalHistory, onAddHistory }) {
  const [activeIndex, setActiveIndex] = useState(-1);
  const [loading, setLoading] = useState(false);
  const [compareMode, setCompareMode] = useState(false);
  const [modelAIdx, setModelAIdx] = useState(0);
  const [modelBIdx, setModelBIdx] = useState(1);

  const handleQuery = async (question) => {
    setLoading(true);
    try {
      const modelA = MODEL_OPTIONS[modelAIdx];
      const modelB = MODEL_OPTIONS[modelBIdx];
      const response = await runQuery(
        sessionId,
        question,
        compareMode,
        { provider: modelA.provider, model_name: modelA.model_name },
        compareMode ? { provider: modelB.provider, model_name: modelB.model_name } : undefined
      );
      const newEntry = { question, results: response.results, fileName: schema.file_name };
      onAddHistory(newEntry);
      setActiveIndex(globalHistory.length);
    } catch (err) {
      const newEntry = {
        question,
        fileName: schema.file_name,
        results: [{
          model_name: "error",
          provider: "error",
          generated_code: "",
          explanation: "",
          presentation_type: "textual",
          error: err.response?.data?.detail || err.message,
        }],
      };
      onAddHistory(newEntry);
      setActiveIndex(globalHistory.length);
    } finally {
      setLoading(false);
    }
  };

  const current = activeIndex >= 0 && activeIndex < globalHistory.length ? globalHistory[activeIndex] : null;

  return (
    <div className="explore-page">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>DataDazzle</h2>
          <button className="reset-btn" onClick={onReset}>New Dataset</button>
        </div>
        <SessionHistory
          history={globalHistory}
          onSelect={setActiveIndex}
          activeIndex={activeIndex}
          currentFile={schema.file_name}
        />
      </aside>

      <main className="explore-main">
        <div className="controls-bar">
          <label className="compare-toggle">
            <input
              type="checkbox"
              checked={compareMode}
              onChange={(e) => setCompareMode(e.target.checked)}
            />
            Compare Models
          </label>

          <div className="model-selectors">
            <select value={modelAIdx} onChange={(e) => setModelAIdx(Number(e.target.value))}>
              {MODEL_OPTIONS.map((m, i) => (
                <option key={i} value={i}>{m.label}</option>
              ))}
            </select>
            {compareMode && (
              <>
                <span>vs</span>
                <select value={modelBIdx} onChange={(e) => setModelBIdx(Number(e.target.value))}>
                  {MODEL_OPTIONS.map((m, i) => (
                    <option key={i} value={i}>{m.label}</option>
                  ))}
                </select>
              </>
            )}
          </div>
        </div>

        <QueryInput onSubmit={handleQuery} loading={loading} schema={schema} />

        {loading && (
          <div className="loading-indicator">
            <div className="spinner"></div>
            <p>Analyzing your data...</p>
          </div>
        )}

        {current && !loading && (
          <ComparisonView
            sessionId={sessionId}
            questionIndex={activeIndex}
            results={current.results}
            compareMode={compareMode && current.results.length === 2}
          />
        )}
      </main>
    </div>
  );
}
