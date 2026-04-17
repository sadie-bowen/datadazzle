export default function SessionHistory({ history, onSelect, activeIndex, currentFile }) {
  if (history.length === 0) {
    return (
      <div className="session-history">
        <h3>History</h3>
        <p className="empty-history">Ask a question to get started</p>
      </div>
    );
  }

  // Group by fileName
  const groups = {};
  history.forEach((entry, i) => {
    const file = entry.fileName || "Unknown";
    if (!groups[file]) groups[file] = [];
    groups[file].push({ ...entry, globalIndex: i });
  });

  // Show current dataset first
  const sortedKeys = Object.keys(groups).sort((a, b) => {
    if (a === currentFile) return -1;
    if (b === currentFile) return 1;
    return 0;
  });

  return (
    <div className="session-history">
      <h3>History</h3>
      {sortedKeys.map((file) => (
        <div key={file} className="history-group">
          <div className={`history-group-label ${file === currentFile ? "current" : ""}`}>
            {file} {file === currentFile && <span className="loaded-badge">Loaded</span>}
          </div>
          <ul>
            {groups[file].map((entry) => (
              <li
                key={entry.globalIndex}
                className={entry.globalIndex === activeIndex ? "active" : ""}
                onClick={() => onSelect(entry.globalIndex)}
              >
                {entry.question.length > 50
                  ? entry.question.slice(0, 50) + "..."
                  : entry.question}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
