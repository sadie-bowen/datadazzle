import TableRenderer from "./TableRenderer";
import ChartRenderer from "./ChartRenderer";
import NLExplanation from "./NLExplanation";
import CodeViewer from "./CodeViewer";

export default function ResultPanel({ result }) {
  if (result.error) {
    return (
      <div className="result-panel error">
        <p className="error-message">Error: {result.error}</p>
        {result.generated_code && <CodeViewer code={result.generated_code} />}
      </div>
    );
  }

  return (
    <div className="result-panel">
      <div className="model-badge">
        {result.provider === "anthropic" ? "Claude" : "Gemini"}: {result.model_name}
      </div>
      <NLExplanation text={result.explanation} />
      {result.chart_image && <ChartRenderer imageBase64={result.chart_image} />}
      {result.table_data && <TableRenderer data={result.table_data} />}
      <CodeViewer code={result.generated_code} />
    </div>
  );
}
