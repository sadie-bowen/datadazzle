import FileUpload from "../components/FileUpload";

export default function UploadPage({ onSchemaReady, pastSessions, onRestore }) {
  return (
    <div className="upload-page">
      <div className="upload-header">
        <h1>DataDazzle</h1>
        <p>Explore your data through natural language</p>
      </div>
      <FileUpload onUpload={onSchemaReady} />
      <div className="upload-hints">
        <p>Upload a CSV file to get started. Then ask questions like:</p>
        <ul>
          <li>"What are the top 10 products by revenue?"</li>
          <li>"Show me the trend of sales over time"</li>
          <li>"How many entries are there for each category?"</li>
        </ul>
      </div>
      {pastSessions && pastSessions.length > 0 && (
        <div className="past-sessions">
          <h3>Recent Datasets</h3>
          {pastSessions.map((s, i) => (
            <button key={i} className="past-session-btn" onClick={() => onRestore(s)}>
              {s.fileName} ({s.history.length} questions)
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
